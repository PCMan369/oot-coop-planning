# RFC-004 — Canonical Shared-World Events, Replica Durability, Checkpoints, and Recovery

**Status:** Draft — technical proposal for owner review  
**Date:** 2026-12-14  
**Scope:** Define the D-070 primary/backup coordinator mechanics and the verified-checkpoint fallback. This RFC is separate from RFC-002's scene/area catalogue.  
**Authority:** D-034, D-039, D-059, D-060, D-069, and D-070 remain binding owner-approved constraints. This draft changes none of them and does not authorize implementation.

## 1. Goal and hard constraints

Keep one canonical shared campaign state available while a session is live, without making Anchor the campaign database and without copying one participant's personal save into another participant's save.

The primary coordinator serializes accepted shared-world changes. A designated backup participant durably mirrors the canonical WorldState and the metadata needed to prove its position. If the primary fails, the backup can take over without a new D-039 merge when it proves the live accepted state. If no safe replica can take over, recovery uses verified checkpoints and D-039.

Non-negotiable constraints:

- D-001/D-010: WorldState and each participant's PlayerState remain separate. A backup stores only canonical WorldState, active occupied-area clocks, and replication/recovery metadata. It never stores another participant's PlayerState or local U/T data.
- D-034: critical local transactions are durably written before broadcast; if one event changes both WorldState and the initiating participant's PlayerState, both changes are committed together in that participant's local save. Noncritical WorldState changes retain the maximum 30-second batch and existing flush triggers. Version 1 uses full atomic snapshots plus a verified .prev copy, not a journal.
- D-039: session creation/recovery merges every eligible compatible participant WorldState using field-specific rules. A checkpoint is not permission to choose one participant's whole save.
- D-059: provenance identifies the publisher/coordinator, not the sole contributor. The semantic digest covers canonical campaign content, not publication metadata.
- D-060: the Anchor admin may break ties only for unresolved mutable WorldState fields. Admin status does not confer coordinator or backup authority.
- D-069: one monotonically increasing session-wide sequence orders accepted canonical shared-state changes inside a sessionEpoch. Do not replace it with per-stream/per-area counters.
- D-070: critical shared events require durable writes on the primary and designated backup before official commit/broadcast; other participants remain asynchronous mirrors. If no backup is eligible, primary-only degraded mode is allowed. A safe replica is required for same-epoch promotion; otherwise use checkpoint/D-039 recovery and begin a new epoch.

## 2. Source audit and current Anchor limitations

The following source identities were rechecked against live branch heads on 2026-12-14:

- Shipwright HarkinianPad source: PCMan369/Shipwright, branch anchor-ios-networking, commit ad4168a4e46be9419e51965c6b9ad7ad891310030.
- Owner-tested desktop source: PCMan369/Shipwright, branch task-004-split-save, commit 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- Anchor relay: garrettjoecox/anchor, branch main, commit 55971905898c5716d9e14896034b02d676eeda36.

Relevant source files:

- [Shipwright Anchor.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp)
- [Shipwright Network.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp)
- [Shipwright UpdateTeamState.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp)
- [Shipwright RequestTeamState.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/RequestTeamState.cpp)
- [Anchor client.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go)
- [Anchor team.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/team.go)
- [Anchor room.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/room.go)
- [Anchor server.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/server.go)

### Application liveness and acknowledgement evidence

The current Anchor transport does not provide the failure detector required by D-070:

- Shipwright `Network::SendDataToRemote()` calls `SDLNet_TCP_Send()` but ignores its return value. `Network::ReceiveFromServer()` polls `SDLNet_CheckSockets()` with a zero timeout and treats a failed/closed `SDLNet_TCP_Recv()` as disconnect; there is no application-level PING/PONG or request/response timeout in this base path.
- Anchor's `OnIncomingJson()` queues received packets for game-thread processing. Its packet dispatch has no `HEARTBEAT` or PING/PONG response handler, so the relay's existing HEARTBEAT does not establish that the game thread processed a challenge.
- The current relay sends `{"type":"HEARTBEAT"}` to idle clients at a 30-second cadence. This is server-to-client traffic, not a challenge requiring an application response. The relay's per-connection writer has a 10-second write deadline and a 256-entry send queue; successful write completion updates relay-side activity, but does not prove that Shipwright received or processed the packet.
- Relay room inactivity cleanup is five minutes. That is room garbage collection, not coordinator failure detection, and must never be reused for role-election timing.

Source references at the audited pins:
- [Shipwright Network.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp)
- [Shipwright Anchor.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be9419e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp)
- [Anchor server.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/server.go)
- [Anchor client.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go)

These facts mean the existing heartbeat cannot be treated as a durable-event acknowledgement, a game-thread liveness response, or proof that the coordinator is still able to sequence events. The proposed mechanism below is new protocol work, not a description of current behavior.

Verified constraints in the current source:

1. Shipwright queues incoming Anchor JSON for game-thread processing. Outgoing JSON is queued and drained by the network worker. The underlying TCP send return value is ignored; a successful enqueue/send attempt is not an application-level durable acknowledgement.
2. The current UPDATE_TEAM_STATE packet serializes the whole legacy gSaveContext and current-scene flags. The relay's Team.state is therefore a legacy whole-save cache, not a canonical WorldState replica.
3. The relay replaces Team.state and clears its team queue on UPDATE_TEAM_STATE. Team.queue is in memory, capped at 512 packets, and drops oldest entries on overflow. The client TCP write queue is also bounded (256 queued packets) and disconnects a client when full. The relay's maximum inbound packet is 8 MiB.
4. Rooms, teams, cached state, and queues are in memory. A relay restart loses them; inactive rooms are cleaned up after five minutes.
5. The current relay has no sessionEpoch/sessionSequence/coordinatorTerm enforcement or durable-backup acknowledgement protocol. Current generic team packet handling is not a canonical single-writer authorization boundary. New control handlers must derive sender identity from the authenticated server-side Client connection and team membership, not trust a JSON clientId field supplied by the packet.
6. The existing relay queue is not a recovery log and must not be treated as one.

Conclusion: implement a small relay control plane for identity, ordering, sender fencing, backup acknowledgements, and bounded live catch-up. Keep all campaign state and durable checkpoints on participant devices. Do not repurpose Team.state as the D-070 replica.
 
### Stable participant identity evidence

The existing split-save schema already provides the appropriate stable identity: player.playerId is a random 128-bit (32 lowercase hexadecimal) ID, one per save file, stable for that file, and regenerated by the supported save-copy operation (RFC-001 §2.3; D-036/A4). It is in the personal save section, so it is never merged into another player's PlayerState. The multiplayer protocol may expose this opaque identifier as participantId metadata without exposing PlayerState contents. Scope roster membership by campaignId + participantId, with sessionEpoch identifying the live incarnation.

Current Anchor identity is different and must not be reused as participant identity:

- Anchor::Enable() loads LastClientId from a console variable. SendJsonToRemote() attaches that value as clientId; ALL_CLIENT_STATE writes the server's returned ID back to the console variable.
- SendPacket_Handshake() sends PrepClientState(), which includes display name, color, build version, team ID, connection/game status and scene information, but not player.playerId. The existing AnchorClient.clientId is a 32-bit transport identifier.
- The relay's findOrCreateClient() attempts to reattach a supplied clientId to an existing Client in the same room. If the ID collides with a live client in another room, it allocates another ID. The relay's Client/Room/Team maps are in-memory. This is useful transport reconnection behavior, not a durable per-save identity or authenticated participant account.

Therefore, future co-op membership/role messages should bind the claimed participantId from the loaded save to the server-side connection. Use clientId only to route the current transport connection. A participant ID is an opaque stable label, not cryptographic authentication; the current project has no account-authentication system, so the protocol assumes trusted session participants and must reject duplicate live identity claims rather than treat them as different players.


## 3. Replica identity and persisted record

Each canonical replica carries a common identity tuple:

- campaignId
- sessionEpoch
- saveSchemaVersion and ownership-mask version
- protocolVersion and game-build compatibility identity
- quest/seed/rules compatibility fingerprint
- sessionSequence
- semanticDigest
- D-059 provenance needed to explain accepted contributions
- active occupied-area clock state only
- unresolved critical event outcome records needed for idempotent retry/resync

The replica excludes PlayerState, local U/T, local settings, device-only metadata, and transient player positions.

### 3.1 Checkpoint identity and digest

Proposed checkpoint identity:

**checkpointId = (campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)**

#### Digest algorithm

**Proposed default:** SHA-256 over a versioned JSON Canonicalization Scheme (JCS) representation, following [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html). SHA-256 is specified by [RFC 6234](https://www.rfc-editor.org/rfc/rfc6234.html). This uses established formats rather than inventing a custom binary serializer.

The digest input is exactly:

    ASCII("OOTCOOP-WORLDSTATE-DIGEST") || 0x00 || ASCII("v1") || 0x00 || JCS(semanticProjectionV1)

There is no byte-order mark, length prefix, whitespace, or trailing newline between the fixed domain/version prefix and the canonical JSON bytes. The resulting SHA-256 digest is represented as 64 lowercase hexadecimal characters. The prefix separates this digest's purpose from any other SHA-256 use; "v1" versions the projection and encoding contract.

JCS requirements for this projection:

1. Validate the typed WorldState and construct an explicit semantic projection. Do not hash the full save file, raw JSON text, or an object whose field inclusion depends on incidental serialization.
2. Recursively sort object property names exactly as RFC 8785 specifies, serialize JSON primitives as JCS requires, preserve array order, and encode the final canonical JSON as UTF-8. Do not assume that an ordinary nlohmann::json::dump() or Python json.dumps() call is automatically JCS-compliant.
3. Require all numeric values in the projection to be exact integers within the conservative safe range −(2^53−1) through +(2^53−1). No floating-point values, NaN, or Infinity are permitted. If a future semantic field needs a wider integer or a non-integer numeric representation, its encoding must be explicitly specified and the digest format version reviewed; do not allow platform-dependent numeric formatting.
4. Reject duplicate object property names and invalid Unicode input before creating the projection. Preserve valid string code points exactly; do not apply locale-sensitive transformations or Unicode normalization. JCS property ordering is by UTF-16 code units, not locale or platform-native string collation.
5. Arrays whose order is semantic retain their fixed/index order. The milestone collection is a mathematical set: validate unique stable IDs, then sort them by their canonical UTF-8 byte representation before placing them in the projection. Duplicate milestone IDs are invalid input, not entries to silently deduplicate.
6. Missing required fields, unsupported semantic fields, or a schema whose digest projection is unknown must fail closed. Never silently omit a newly added semantic field. Adding/removing/changing semantic projection fields requires a reviewed digest-format version change and new golden vectors.

#### Semantic projection v1

The projection is an explicit object built from the canonical shared WorldState, never from a participant's whole save. Its intended field set is:

- Campaign semantics: campaign ID, quest, Skulltula mode, and whether that mode is locked. Represent the lock as a boolean derived from whether skulltulaModeLockedAtRevision is null; do not hash the numeric revision at which it was locked, because revision metadata is not a different lock state.
- Shared age.
- WorldState's already-classified W-only flags and scene masks, preserving their fixed indices and words.
- worldMapAreaData.
- gsConsumed, preserving its fixed location indices.
- The unique stable semantic completion milestone IDs, sorted as described above.
- The active occupied-area clock map and its semantic clock values, keyed by stable logical areaId.

The exact required shape of areaClocks, the final stable milestone catalogue, and complete validation shape for every projected field remain linked to RFC-002/RFC-001 schema review. This list defines the intended semantic coverage, but does not pretend those still-open schemas are final. Full WorldState golden fixtures must be produced only after those schemas and the projection field list are locked.

Exclude publication, save-container, or participant-private metadata:

- world.revision, world.sourcePlayerId, and world.updatedAt.
- campaign.createdAt (campaign identity is carried by campaign ID).
- The stored numeric skulltulaModeLockedAtRevision value (only its locked/unlocked meaning is semantic).
- world.schemaVersion and world.maskVersion, because compatibility is checked separately in compatibilityFingerprint.
- Coordinator ID/term, backup ID/assignment generation, relay client/connection IDs and generations, packet order, sessionSequence, eventId, wall-clock times, checkpoint-write metadata, and other publication/transport bookkeeping.
- Every participant's PlayerState, inventory, personal reward claims, and local U/T data.

The compatibility fingerprint must separately include the WorldState schema/mask identity, relevant quest/rule and merge-policy versions, and digestFormatVersion. A schema or policy mismatch is not made compatible merely because two projections happen to hash equally. Provenance remains separately recorded per D-059; the semantic digest does not claim that the same participants contributed to two equal campaign states.

totalDays remains outside this projection for now: D-067 says it is not a clock input, and RFC-001 has not finalized its long-term schema/mask placement. Its treatment must be explicitly reviewed if that schema changes.

#### Conformance vectors and tests

The following small vector checks the canonicalization and digest primitive. It is **not** a substitute for the full WorldState fixture set, which remains gated on the RFC-001/RFC-002 field schema.

Input JSON (property order intentionally noncanonical):

    {"text":"Zelda \u2713 \n","items":[3,1,2],"nested":{"y":null,"x":true},"b":2,"a":1}

Expected JCS UTF-8 bytes, shown as one line (the final \n is the two-byte JSON escape, not a literal line break):

    {"a":1,"b":2,"items":[3,1,2],"nested":{"x":true,"y":null},"text":"Zelda ✓ \n"}

Expected SHA-256 of those canonical JSON bytes alone:

    0d35b547365506519c44b762c419e8fca9aa84fe3ea1c3addf3330e4ab294734

Expected semanticDigest after prepending the exact domain/version prefix above:

    eee81451279cc1aed07462a0a3f35ebf032c09b5b0e655b4657ea1ba86f654c0

Also require the standard SHA-256 primitive vectors: empty input → e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855; ASCII abc → ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad.

The complete cross-platform golden suite must additionally prove:

- Reordered source object properties yield identical JCS bytes and digest.
- Changing only revision, sourcePlayerId, updatedAt, campaign.createdAt, coordinator/backup IDs, connection metadata, or other excluded metadata leaves the semantic digest unchanged.
- Changing one included W bit, shared age, campaign rule, consumed-location bit, milestone, map field, or active area-clock value changes the digest.
- Reordering an unordered milestone set does not change the digest; duplicate IDs are rejected. Reordering a semantically ordered fixed array does change it.
- All supported desktop and iOS targets produce byte-identical canonical UTF-8 and the same digest for each golden fixture.

At implementation time, select a SHA-256 provider only after auditing the common cross-platform dependencies. The provider must pass the same published primitive vectors on every target; do not substitute std::hash, platform-native ad hoc hashes, or a new dependency without review.

The digest is an equality/integrity fingerprint, not sender authentication, a signature, or protection against a malicious participant. Relay authorization and term/connection fencing remain separate requirements.

Every event carries the previous accepted sequence/digest and resulting sequence/digest. The coordinator, backup, and relay reject a wrong epoch, wrong base sequence, non-contiguous sequence, or digest mismatch rather than applying around a gap.


### 3.2 Event identity and bounded outcome retention

Every critical shared event has a stable eventId created once by its origin and retained unchanged across retries and reconnects. The proposed representation remains participant identity plus a random 128-bit nonce; do not use a TCP connection ID or timestamp as event identity. The primary assigns the sessionSequence. The origin retries the same eventId and request descriptor; the primary/backup outcome records bind that ID to the assigned epoch, sequence, digest, and terminal result.

The durable outcome record contains only eventId, origin participant ID, sessionEpoch, sessionSequence (when allocated), terminal outcome, resulting semanticDigest, and the minimal descriptor digest/ack metadata needed for idempotency and recovery. It never contains personal inventory, a PlayerState delta, or local U/T data.

#### Exact records that must remain pinned

- Keep an unresolved in-flight critical event's exact outcome/ack state until its commit/abort and relay-publication status is definite.
- Keep a terminal outcome for an origin until that origin explicitly acknowledges receipt/finalization. For a mixed event, its existing local-finalization acknowledgement serves this purpose. For a W-only critical event, introduce an `EVENT_OUTCOME_RECEIVED` acknowledgement after the origin has durably or safely recorded the result needed to stop retrying. A late or disconnected origin can query by the same eventId after reconnect.
- A participant may have at most **one unresolved critical shared event outcome** at a time. Do not accept a second critical shared request from that same origin until its previous terminal outcome is acknowledged. Other participants are not blocked by this per-origin retention gate. This keeps old offline origins from generating an unlimited list of unresolved result records.
- Preserve pinned outcomes across coordinator handoff and recovery. The primary and backup both keep the compact unresolved record; after a safe epoch recovery, retain any participant's still-pending local transaction resolution until that origin receives a definite outcome. If the exact outcome cannot be proved under the D-070 recovery rules, do not invent a commit; keep the local prepared transaction unresolved and use the established D-039 recovery semantics.

#### Compaction after origin receipt

Once the origin acknowledges a terminal outcome, the primary and backup may remove the full record from the pinned set. Keep a bounded recent-outcome cache of the **latest 256 terminal critical outcomes or the most recent 120 seconds, whichever expires first**, subject to a separate byte cap chosen during implementation measurement. This cache supports duplicate responses and diagnostics; it is not the durable campaign history.

After an outcome leaves the recent cache:

- The relay/primary still enforce sessionEpoch, coordinatorTerm, connectionGeneration, backupAssignmentGeneration, and the monotonic accepted sessionSequence watermark.
- A request carrying an already-accepted old sequence is rejected as stale and can never be applied again. A caller that no longer has an exact outcome must resync/query the current canonical watermark rather than retrying an old operation as a new event.
- The primary never trusts a client-supplied sessionSequence; only the primary allocates it. The origin's retry keeps the same eventId and immutable descriptor. A duplicate still present in the pinned/recent table returns its stored outcome; a duplicate outside that table cannot bypass sequence/watermark validation.
- Reusing a retained eventId with different origin, epoch, or descriptor digest is a protocol error and fails closed.

This policy retains potentially unresolved per-origin records, but caps them at one per accepted participant. Thus unresolved-outcome storage is O(session roster size), rather than O(all historical events). The maximum participant/roster size is not yet decided, so the implementation's hard global memory cap must be paired with an explicit session participant limit before implementation.

### 3.3 Relay event-tail retention and overflow

The relay's event tail is a volatile, bounded catch-up aid only. It stores accepted canonical shared-state events and the sequence/digest metadata needed to prove contiguity. It is not durable storage, a checkpoint, or a substitute for participant replicas.

**Proposed initial per-team retention limits for measurement:**

- At most **512 accepted canonical events**.
- At most **4 MiB total encoded event payload bytes**.
- At most **120 seconds of age**, measured by the relay's monotonic clock.
- Each incoming packet remains subject to the relay's existing **8 MiB** maximum packet size. If an accepted event is larger than the tail's aggregate 4 MiB budget, it may still be relayed if it passes the normal event/packet contract, but it cannot be retained in the tail; the retained tail floor advances beyond it, so any replica that needs that event must use a fresh full snapshot while a primary is available.

These are conservative starting caps, not values proven by traffic measurements. The 512 count references the existing legacy team queue's count (which currently drops oldest events and is **not safe** for this protocol); 4 MiB is below the existing 8 MiB single-packet limit; 120 seconds gives several D-034 30-second flush intervals and the proposed D-070 role-failure window. Measure real event-size/rate distributions, roster maximum, and memory on the relay before freezing them. Track both event count and encoded bytes; either bound or age can expire the oldest prefix.

#### Contiguity and eviction rules

1. Keep a per-team `tailFloorSequence` and `tailFloorDigest` identifying the state immediately before the first retained event, plus `tailLastSequence`/`tailLastDigest`. Every retained event must form one contiguous, verified digest chain from floor+1 through last. Do not infer continuity from array length or timestamps.
2. When a limit is reached, evict only a complete oldest prefix and advance the floor sequence/digest atomically with that eviction. Never silently drop a middle event or retain an apparent contiguous suffix without publishing the new floor.
3. If the oldest event is pinned by an active resync, first abort that resync explicitly with `RESYNC_GAP/RESTART_REQUIRED`, release its pin, and then evict as required. No client may apply a partial snapshot/tail and resume shared gameplay.
4. A resync begins its recipient buffer before the primary is asked for a snapshot. Let the immutable snapshot have watermark W. Completion is valid only if every event W+1 through K is present, contiguous, digest-linked, and followed by an explicit completion marker K. If the transfer buffer overflows or ages out, discard/abort that transfer and request a **fresh snapshot at a newer watermark**; never skip missing events or claim completion.
5. A candidate seeking same-epoch promotion after primary loss may use the tail only if its applied/durable baseline through S plus every event S+1..H is available and validates exactly against the relay's last accepted H/digest. If any required event is older than the floor, absent, oversized/not retained, or separated by a gap, refuse same-epoch promotion and follow D-070's verified-checkpoint/D-039 recovery fallback.
6. A participant reconnecting while a primary is healthy can always request a new full snapshot; it need not fit within the historical tail. If the primary is unavailable and no replica plus complete tail proves the accepted watermark, do not attempt same-epoch recovery.
7. Relay restart/room loss clears the in-memory tail and its watermarks; do not reconstruct them from a client-supplied value. The next session must follow D-039 recovery. A live session cannot treat tail existence as evidence that any data was durably saved.

Tail limits must also be enforced across concurrent recipient resync buffers. Prefer shared references to retained event entries rather than copying each payload for each recipient. If a per-team aggregate memory budget or an active transfer limit is reached, abort/restart the affected resync with explicit gap status; do not allow memory growth to depend on the number of reconnecting clients. The hard global cap depends on the maximum session roster, which remains unresolved.

## 4. Role selection and eligibility

### 4.1 Initial primary coordinator and session-start boundary

D-034 defines the runtime event coordinator but does not explicitly choose the first coordinator when a session is created. D-039 defines the safe boundary: there is no canonical live session until the complete eligible-participant merge, required mutable conflict handling, and remaining participants' acceptance have finished.

**Proposed deterministic rule:** the participant that initiates and successfully completes the final D-039 session-start/resume merge becomes the initial primary coordinator for that live `sessionEpoch`. This is a runtime role assignment only. Their saved WorldState remains one equal input to D-039; their save, timestamp, revision, and Anchor admin status receive no special merge authority.

Apply the rule as follows:

1. The merge initiator is recorded as a provisional `sessionInitiatorId` while D-039 collects compatible inputs and obtains conflict decisions/acceptances.
2. If any participant declines, D-039 excludes that participant and recalculates as already required. The provisional initiator may remain the initiator only if they remain in the final accepted roster.
3. After the final roster accepts the same merged result, the initiator must still be connected, compatible, and able to persist the canonical WorldState. Only then is the live `sessionEpoch` established, with that participant as `sessionCoordinatorId`, initial `coordinatorTerm = 1`, and the accepted merged baseline at `sessionSequence = 0`. The first accepted live shared-state change receives sequence 1.
4. Backup selection then runs among the other eligible members of that same accepted roster using §4.3. If no backup qualifies, the session begins in D-070 degraded-durability mode; it does not choose a different primary just to fill the backup slot.
5. If the provisional initiator leaves, becomes incompatible, or cannot durably establish the accepted merged baseline before the live epoch is established, abort that incomplete session-start attempt. A remaining participant starts a fresh D-039 merge and becomes its initiator if that merge completes. Do not promote a partially initialized participant mid-merge or reuse the unaccepted partial result.
6. If a live session already exists, ordinary reconnect, foreground resync, or coordinator handoff follows the existing epoch/term rules. Do not rerun D-039 or re-elect the primary merely because a participant reconnects.

The session initiator is not automatically the Anchor room admin. The admin retains only D-060's narrow tie-break authority for unresolved mutable WorldState fields. A participant may hold either, both, or neither role.

This rule is a technical default proposed to fill the initial-role gap; it does not change D-039's merge authority, D-060's conflict authority, or D-070's replication requirements. It is not yet an owner-approved role-selection decision.

### 4.2 Stable participant identity and backup eligibility

The roster identity is the existing save-file identity:

- participantId is the network/session name for the loaded save's player.playerId; do not add a second persistent participant ID or use Anchor clientId as a substitute.
- Require the canonical 32-character lowercase hexadecimal representation of the A4 128-bit ID. A missing/malformed ID must be initialized through the supported save/migration path before joining; do not silently fall back to display name or transport ID.
- The identity is stable across reconnects, process restarts, and normal recovery of the same save file. The supported in-game save-copy operation regenerates it, making the copy a distinct participant. The .prev/recovery copies preserve the same ID; they are recovery copies, not new participants.
- The identity is scoped to a campaign roster as (campaignId, participantId). sessionEpoch distinguishes a live session incarnation; connectionGeneration distinguishes transport connections for the same participant.
- Switching to a different save file changes the participant identity. Leave the old roster membership and perform the applicable new join/session-reconciliation flow; do not carry coordinator or backup roles across a save-slot identity change.

A participant is eligible to become or remain the designated backup only when all of the following hold:

1. It is a member of the same campaign and live session epoch in the accepted session roster, and its game build, protocol, save schema, mask, quest/seed, and campaign-rule identities match.
2. Its loaded save has a valid A4 participantId and has completed initial session synchronization.
3. Its in-memory canonical replica has applied a contiguous stream through the current relay watermark with the same semantic digest, or it can complete a fenced snapshot/tail catch-up.
4. It has successfully completed the platform-appropriate durable snapshot write, required file and directory/metadata flushes, read-back parse, and digest verification. A client-reported capability flag alone is insufficient; the actual platform storage implementation must have passed durability testing.
5. It is connected and able to process and return replication acknowledgements. A suspended/backgrounded app that cannot process/acknowledge replication is temporarily unavailable as a backup. This does not release its logical-area occupancy under D-068.
6. It is not currently in a resync, recovery, incompatible-state flow, or unresolved local PREPARED critical transaction that prevents it from safely applying/finalizing its replica.
7. It is not the primary coordinator and is not already bound to another live connection in the same campaign/session.

A duplicate live participantId claim is not a second participant. Reject the second simultaneous binding. A genuine reconnect may replace the old connection only after the relay fences/closes the old binding and advances connectionGeneration; packets from the old connection are then rejected. Do not automatically resolve duplicate IDs by assigning a different transport clientId, because that would create two apparent participants backed by one personal save identity.

The ID is a stable pseudonymous save identity, not proof of a human identity or cryptographic authentication. Do not invent device fingerprinting or use names/colors as security or identity inputs.

### 4.3 Deterministic selection and replacement

Use these rules:

1. Form the candidate set from the accepted live-session roster, excluding the primary and any participant currently ineligible under §4.2.
2. Sort candidates by the raw 128-bit participantId value in ascending bytewise order (equivalent to ascending canonical lowercase hex). This is a deterministic tie-break only; the random ID has no rank, progress, trust, device-quality, or admin meaning.
3. Try candidates in that order. A candidate that is behind can receive a canonical full snapshot at watermark W and the contiguous post-W event tail through K using RFC-002's fenced resync path. It becomes backup only after it applies the state, durably saves/verifies through K, and returns a matching readiness acknowledgement.
4. The relay installs the candidate only under its per-team control lock and only if the current coordinatorTerm, backup assignment generation, relay accepted watermark K, and semantic digest still match. If the stream advanced during catch-up, extend the complete contiguous tail or restart snapshot/catch-up; never install a stale candidate. If catch-up or durable verification fails, mark that candidate temporarily ineligible for this appointment attempt and try the next candidate.
5. Keep a healthy active backup. Do not preempt it merely because a lower-ID participant reconnects, a new participant joins, or the roster changes. This prevents role churn. Reconsider candidates only when the current backup becomes unavailable/ineligible or during an explicit safe handoff.
6. If the current backup disconnects, cannot apply the stream, fails durable verification, or becomes incompatible, the relay atomically revokes its assignment and advances backupAssignmentGeneration. Acknowledgements carrying the old generation are rejected. The primary enters visibly indicated D-070 degraded-durability mode while no replacement is installed and continues under D-034's primary-only rule.
7. Select the next currently eligible candidate in the same stable ID order. The candidate must complete a fresh canonical snapshot/tail catch-up and durable readiness check. Only after the relay atomically installs that candidate with the current generation and exact high-water/digest match does protected primary+backup acknowledgement resume.
8. A returning former backup rejoins as an ordinary synchronized participant. It never reclaims its previous assignment automatically and cannot preempt a healthy replacement. It may be considered for a future assignment only after completing full resynchronization and a new durable readiness check.
9. If no candidate qualifies, remain in degraded mode. Do not pause gameplay solely to fill the backup role. If the primary fails during this interval, D-070's safe-replica promotion/checkpoint recovery rules still apply; do not promote a candidate that cannot prove the relay's exact accepted state and durably flush it before promotion.

Every backup readiness/acknowledgement includes both the current backupAssignmentGeneration and participantId. Every promotion or role change is fenced by the current coordinatorTerm and sequence/digest watermark. A delayed acknowledgement from a replaced backup cannot restore an obsolete assignment.

Selection is deterministic without relying on join timestamps, player names, Anchor client IDs, room-admin status, save revision, or platform/device preference. One active backup is retained until it becomes unavailable; all other eligible members remain asynchronous mirrors.

## 5. Replication and acknowledgement order

All canonical shared changes pass through one game-thread sequencer. A critical shared event cannot be overtaken by a later critical shared event while its durable outcome is unresolved. A PlayerState-only critical claim is committed locally under §5.4; it does not enter the shared sequencer or require coordinator/backup availability.

### 5.1 Critical shared event

A critical shared event changes canonical WorldState and may also change one participant's PlayerState. If it changes both, the player whose personal data changes is the **event origin**. The origin is a transaction participant because their own save must durably preserve the personal side; this does not make them the canonical WorldState coordinator. A WorldState-only critical event has no personal PlayerState prepare step.

Recommended flow:

1. The origin validates the local PlayerState preconditions and creates one stable eventId. If the event has a PlayerState effect, the origin durably writes a private `PREPARED` transaction record to its own full atomic save snapshot before the primary may commit the shared effect. The active PlayerState is not changed yet. The record contains the local redo delta/candidate, base PlayerState revision or field values, eventId, sessionEpoch, and a digest binding it to the shared event descriptor. It never leaves that device.
2. The origin sends the primary an idempotent `ORIGIN_PREPARED` notice containing only event identity, origin participant ID, and the prepared-record digest. It does not send its PlayerState, inventory, keys, or private delta. The primary may return a receipt acknowledgement; loss of that reply does not undo or disprove the origin's durable prepare. If there is no PlayerState effect, this origin-prepare step is omitted.
3. The primary validates the shared-world transition, reserves the next tentative D-069 sequence, and durably writes a full atomic local snapshot containing the candidate canonical WorldState and a pending event record. It does not publish or expose the candidate as committed yet.
4. The primary sends the backup only the canonical WorldState change/snapshot, eventId, origin ID, origin-prepared digest (if any), epoch, tentative sequence, base/resulting digest, and compatibility identity. The backup verifies the contiguous base, writes the complete canonical WorldState replica and matching pending event outcome atomically, and acknowledges durable preparation. It never receives the origin's PlayerState data.
5. The primary durably records its commit intent, then the backup durably records the matching committed state/outcome and returns an acknowledgement matching eventId, epoch, coordinatorTerm, sequence, base/resulting digest, backup assignment generation, and backup identity. The primary finalizes its own canonical WorldState snapshot and records the commit certificate. In normal mode, the event is committed only after the primary and designated backup both have durable matching records; the origin's durable PREPARED record is also required when PlayerState is affected.
6. Only after that commit condition is met does the primary publish the event through the relay. The relay validates authenticated sender, epoch, term, contiguous sequence, and digest chain under the team control lock, then updates its accepted watermark and fans out the event. Relay acceptance is the ordered publication point, not the durability source.
7. The commit certificate identifies the origin's prepared transaction but contains no PlayerState content. The origin applies the private PlayerState delta and updates its own WorldState mirror in one local atomic save write, then marks the transaction resolved. The finalization uses a canonical WorldState snapshot at least through the event's sequence; on reconnect it can use a later current snapshot. If the origin is offline, its durable PREPARED record remains recoverable and it finalizes on reconnect/startup after querying the authoritative outcome. The primary and backup retain the compact outcome record until the origin confirms local finalization, subject to bounded retention rules in §3.2/§11.

The designated backup's durable matching record is the D-070 replica acknowledgement. The event origin's PREPARED acknowledgement is not an all-participant mirror quorum: it is the one local durability prerequisite for the PlayerState section that only that participant owns. No other participant must acknowledge. The origin's later finalization acknowledgement is for cleanup/retention only and does not block commit or broadcast.

If the backup is unavailable and D-070 degraded mode is entered, the origin's local PREPARED record is still required for a mixed event; the primary's durable write under the original D-034 primary-only rule is then sufficient for the shared side. The event is marked as degraded-durability in its commit outcome. Pure WorldState events have no origin-PlayerState prepare.

### 5.1.1 Mixed WorldState + PlayerState events when the origin is not the primary

This resolves the D-034 ambiguity without copying personal state or changing D-034/D-070.

- **Origin is the primary:** the primary stages the local PlayerState delta and candidate WorldState in its own atomic snapshot. After the backup's matching durable commit acknowledgement, it atomically promotes both sections together in the primary's local save before publication. This is the ordinary D-034 local transaction.
- **Origin is the designated backup:** the backup stages its own PlayerState delta privately. When it commits the replicated WorldState event, it atomically promotes its own PlayerState delta together with its own WorldState replica before sending its durable acknowledgement. It never sends its PlayerState to the primary.
- **Origin is another participant:** before shared commit, that participant durably stages the PlayerState change locally and returns `ORIGIN_PREPARED`. The primary and backup commit only the canonical shared part. The resulting commit certificate allows the origin to atomically apply its PlayerState delta and a canonical WorldState snapshot in one full local save write. The origin's data never leaves its device.

The prepared record is a bounded, in-flight transaction record inside the existing full-snapshot save format, not an append-only journal. Only fields affected by the pending PlayerState delta are reserved against conflicting local writes; unrelated personal changes can continue and must be preserved when the delta is finalized. If an affected field changed unexpectedly, fail closed and resolve the transaction before applying another mutation to that field.

The primary validates the shared-world consequence and sequence. The origin validates preconditions that depend on its private PlayerState (for example, that it owns the key being spent). The origin sends only the event descriptor and a durable-prepare receipt, not the value or contents of its personal state. This is the existing trusted-client gameplay model, not a new anti-cheat or cryptographic proof system.

### 5.1.2 Crash, disconnect, and recovery behavior for mixed events

- **Origin fails before PREPARED is durable:** no origin receipt exists; the primary must not commit the shared effect. The event is rejected/aborted and its tentative sequence is not consumed.
- **Origin fails after PREPARED but before the shared commit:** the primary may still complete the event because the personal delta is already durable and recoverable. If the event is later aborted, the origin discards the pending delta when it receives/proves the abort outcome. If the origin is disconnected, no extra online acknowledgement is required.
- **Primary/backup fail before a valid commit certificate exists:** the event is not considered committed. A pending origin transaction is not merged as progress by D-039; it is discarded after recovery proves there is no committed outcome.
- **Backup has durably committed but its acknowledgement or relay publication is lost:** the backup retains the exact event outcome. After safe promotion, it publishes the same eventId and sessionSequence under the new coordinatorTerm. The origin later queries that outcome and finalizes its own PlayerState.
- **Origin misses the commit broadcast or app crashes during local finalization:** on startup/return, the client must resolve every pending local transaction before exposing the affected PlayerState fields to gameplay. A COMMITTED certificate causes an idempotent local atomic apply; an ABORTED/proven-uncommitted outcome discards the prepared delta. A duplicate certificate cannot apply a reward or key change twice.
- **Origin finalizes but its finalization acknowledgement is lost:** the origin's local resolved marker makes replay idempotent. It resends the finalization acknowledgement when it reconnects; this acknowledgement only permits outcome-record compaction.
- **Outcome cannot be proven after coordinator/replica loss:** do not infer commitment from the presence of a private prepared delta. Apply D-070 checkpoint recovery and D-039. Only a proven committed outcome or independently valid D-039 monotonic progress may be retained.

This protocol preserves D-034's rule that the personal and shared effects are one logical critical transaction: neither side is reported as committed until the required origin-local prepare and shared durability conditions have succeeded, and a durable commit certificate makes the prepared personal change redoable after a crash. The originating participant's final local write places its own PlayerState change and current WorldState mirror in one atomic snapshot. No PlayerState is copied to the coordinator or backup, and no all-participant acknowledgement quorum is added.

A primary device that is permanently lost cannot have its PlayerState reconstructed by the backup; the backup intentionally never stores another participant's personal state. D-070 protects shared campaign state, not against permanent destruction of a participant's only personal-save device.

### 5.2 Retry and ambiguous acknowledgement

- Retry the exact same eventId, epoch, term, provisional sequence, previous digest, resulting digest, backupAssignmentGeneration, and payload. Never make a fresh eventId or sequence merely because an acknowledgement was lost.
- Retry/query schedule and hard timeout are proposed in §5.5. An acknowledgement timeout is an **unknown outcome**, not proof that the remote write failed. Query or replay the same idempotent operation before changing roles or deciding an outcome.
- The backup persists the outcome before acknowledging. A duplicate exact retry returns the same durable acknowledgement; it does not apply the event again.
- Do not start a later critical shared event until the current event has a definite committed/aborted outcome or the backup has been fenced and the event has been safely resolved under D-034 degraded mode.
- A delayed acknowledgement from a revoked backup assignment or old connection generation is stale and cannot satisfy the current event. The relay rejects it under the per-team control lock.
- If the backup is declared unavailable, a replacement is seeded from the primary's current complete canonical snapshot and outcome records. A returning old backup is fenced from its former backup assignment and must resynchronize before it can become a backup again.
- If replication failed before the backup stored the event, the event is not dual-durable and must not be published as a normal protected critical event. Degraded mode may use the original D-034 primary-only rule only after the relay has revoked the old backup assignment; do not silently pretend it received a backup acknowledgement.
- If the origin does not receive a receipt for its PREPARED notice by its hard delivery timeout, its delivery outcome is unknown. It keeps the local PREPARED record and retries/queries the same eventId; it does not apply or erase the personal delta. The primary may proceed only if it actually received and validated that notice. A later reconnect resolves the exact event outcome; only a definite commit certificate or explicit abort outcome can finalize or clear the local record.

### 5.3 Noncritical WorldState changes

Noncritical WorldState-only changes retain D-034's batching and flush rules:

- The primary assigns the D-069 sequence and submits the canonical change to the relay in order.
- The backup applies the same ordered stream in memory as it arrives. It durably flushes no later than 30 seconds and on D-034's earlier flush triggers: scene exit, explicit save, app backgrounding, or clean shutdown.
- Track separate applied and durable watermarks on the backup. It may be the normal designated backup while its durable watermark follows the permitted batch policy, but it is not promotable until it has caught up through the relay's last accepted watermark and durably flushed that exact state.
- The relay's bounded in-memory tail may help a still-connected candidate catch up. If the required contiguous tail is unavailable/overflowed, that candidate is not eligible for promotion.

High-frequency player position/presence packets remain outside sessionSequence. Area-clock updates that are canonical shared state remain inside D-069 ordering, but their publication cadence/coalescing still needs a separate RFC-002 decision.

### 5.4 Proposed event criticality classification

Classify by the **actual state effects** of a logical action, not by its animation, actor type, raw flag setter, or packet name. Before processing an event, its descriptor must identify every affected field and whether each effect is PlayerState (P), verified WorldState (W), or local/transient (U/T). The event must be rejected or kept local if it attempts to synchronize an unclassified U/T field. The same action can have different classes depending on campaign mode and whether it changes a personal reward.

| Class | State effect | Examples | Required durability and ordering |
|---|---|---|---|
| **P-critical (local claim)** | A critical claim changes only the claiming participant's PlayerState. | D-031 category-A personal rewards: learned songs, heart pieces/containers, equipment/upgrades, stones/medallions, boss keys/maps/compasses, and Great Fairy rewards. A later individually claimed boss/dungeon reward is separate from the shared completion milestone. | The owner device validates and durably commits its own PlayerState before reporting the reward/claim as committed. No canonical shared event, D-069 sequence, relay broadcast, or backup acknowledgement is needed unless the same logical action also changes W. |
| **W-critical (shared milestone/claim)** | A critical campaign effect changes verified WorldState only. | D-064 semantic dungeon/story/boss completion milestones; a globally consumed one-time pickup marker when no personal reward is part of that logical event; the campaign-wide age transition under D-061 (proposed classification). | Assign one D-069 sequence. In normal mode, primary and designated backup durably commit matching canonical WorldState and outcome before relay publication. In degraded mode, use D-034 primary-only durability and mark the outcome degraded. |
| **Mixed-critical (atomic personal + shared)** | One logical action changes both a participant's PlayerState and canonical WorldState. | D-034 key spend plus shared door state; a D-031 category-B globally consumed pickup plus its personal rupee/ammo/refill/key reward; a Skulltula claim when it changes the global consumed-location set or locks the campaign mode; any one-time claim that also advances a shared milestone. | Use the §5.1 PREPARED transaction on the event origin's device, then the primary/backup shared commit. The personal delta never leaves its owner device. Shared and personal effects must not be announced as complete until the required local prepare and shared durability conditions are met. In degraded mode, origin PREPARED remains required while primary-only D-034 durability applies to W. |
| **W-batchable (noncritical shared state)** | A verified WorldState-only mutation is reversible/current-state mechanism state or a continuously changing shared value, not a one-time claim or approved progression milestone. | Coalesced occupied-area clock state; verified mutable door/switch/water-level state without a personal key spend; ordinary exploration/discovery/map state (including D-032 discovery) unless separately promoted to a critical milestone. | Assign D-069 sequence values to accepted shared updates and publish them in order. Primary and backup may batch durable writes for no more than 30 seconds, with D-034's earlier flush triggers. Backup tracks applied and durable watermarks separately and is not promotable until flushed through the relay's accepted watermark. |
| **Local/transient or unsynchronized** | No canonical W mutation exists, or the affected field is not approved for synchronization. | Personal movement/damage/ammo use with no shared effect; high-frequency player position/presence telemetry; unclassified legacy U flags and transient T flags. | Use the ordinary local gameplay/save path or transient transport path as appropriate. Do not add these to the shared durable event stream. U/T data is never promoted into W by event classification. |

#### Specific boundaries

1. **Claims and rewards are critical even when personal-only.** D-034's zero-loss rule applies to the owner's acknowledged reward. That does not turn every personal claim into a shared event or require all other participants to save it. D-031's category-A reward is local P-critical unless a separate shared access/progression effect occurs.
2. **Category-B pickups are normally mixed-critical.** The shared location-consumed marker prevents a second participant from claiming the same unique location, while the actual rupee/ammo/refill/small-key reward belongs to the collecting participant. Persist both sides before treating the pickup as complete. Small-key pickup location is shared; the key itself remains personal.
3. **Key spending is always mixed when it opens/changes a shared door.** The owner's key count decrease and the shared door state are one atomic logical event, exactly as D-034 requires. A pure door/switch action with no personal-state effect is W-only; it is W-critical only if its effect is itself a verified semantic progression milestone or one-time critical claim. Otherwise it is W-batchable. Do not infer this from a raw flag alone.
4. **Dungeon/boss completion and personal reward claims stay distinct.** The completion milestone is W-critical and recorded once. Each participant's own reward claim is a separate P-critical event, consistent with D-019/D-064. If a particular source action genuinely combines a personal reward and shared claim inseparably, use Mixed-critical rather than losing either side.
5. **Gold Skulltula handling depends on mode.** In individual mode, a later token claim is P-critical; the first claim also changes the campaign's locked/unlocked mode state under D-028, so that first claim is Mixed-critical. In shared mode, a claim changes both the global consumed-location set and the collector's personal token count, so it is Mixed-critical. The first-claim lock is part of that same shared transaction.
6. **Campaign age change is proposed W-critical.** D-061 makes age a single campaign-wide state transition. Commit that shared age change before telling participants it is complete. The optional per-participant teleport/decline choice is not a vote or quorum for the shared age transition; keep any accepted local repositioning separate from the shared age event. The exact persistence semantics of that convenience teleport remain a separate design detail.
7. **Area clocks are W-batchable, not per-frame critical writes.** Their accepted/coalesced updates remain in D-069 sessionSequence order. A single runtime clock may advance locally each frame, but only the agreed coalesced clock state is emitted as a sequenced canonical update; the exact cadence remains with RFC-002. Persist clock state within 30 seconds and on earlier D-034 triggers. When the last occupant leaves, remove the active clock under D-063 and flush on that scene-exit boundary. Before committing any later critical event, the primary and backup must include all earlier accepted-but-not-yet-durable W-batchable state through the immediately preceding sequence in the durable snapshot. This preserves one contiguous digest chain without requiring a disk write for every clock tick.
8. **Boss combat is not the same as boss completion.** D-020 requires one shared encounter with synchronized health/phases/defeat, while D-034 explicitly names boss/dungeon completion as critical. Until RFC-006 defines the persisted/runtime boundary, do not silently classify every damage/phase update as a critical durable commit. Proposed default: intermediate live health/phase updates are sequenced shared runtime updates with noncritical/batched durability; the defeat/completion milestone is W-critical. This remains subject to the RFC-006 encounter design.
9. **Raw flags do not define criticality.** Only fields already validated as W by RFC-001 and semantic milestone IDs approved under D-064 can enter the shared stream. U flags, ambiguous chest/world-mechanism coupling, and T flags remain local even if an actor currently emits a network packet for a similar action.

The classification is an RFC technical proposal applying D-034/D-070, not a new owner decision. The exact action-to-field catalogue still needs source verification. In particular, review the age-change/optional-teleport boundary, boss mid-encounter durability when RFC-006 is drafted, and pure door/switch classification against the final W mask and semantic milestone catalogue.




### 5.5 Proposed acknowledgement and failure-detection timeouts

The timers below are **initial engineering defaults for measurement and testing**, not owner-approved product guarantees. Use monotonic elapsed time, not wall-clock timestamps. Collect real write/ack latency on Windows, CachyOS/Linux, Intel/Apple Silicon macOS, and physical iOS/iPadOS before final tuning.

| Mechanism | Initial proposal | Action at expiry |
|---|---|---|
| Critical remote durability acknowledgement | 5-second soft deadline; exact retry at 5 seconds; exact retry/status query at 10 seconds; 15-second hard deadline for that acknowledgement stage | Resolve by idempotent query if possible. If a backup stage remains unknown at 15 seconds, revoke its assignment and enter degraded mode. If the origin's PREPARED notice delivery remains unknown, retain the private pending record; the primary can proceed only if the notice was actually received and validated. |
| Coordinator/backup application liveness | Relay sends one nonce-based PING every 10 seconds; require matching PONG from the game-thread packet processor; three consecutive unanswered challenges (30 seconds) marks the role unavailable | Atomically fence the coordinator term or revoke the backup assignment. Coordinator loss invokes D-070 safe promotion/checkpoint recovery; backup loss invokes replacement/degraded mode. |
| Broken transport | TCP EOF, read error, failed/expired write, or send-queue overflow | Treat the connection as unavailable immediately; do not wait for application PING expiry. Fence the relevant connection generation/role before accepting a replacement. |
| Noncritical shared-state durability | D-034 maximum 30 seconds, with earlier flush triggers | Flush dirty canonical state and update durable watermark; if the backup cannot meet this bound, mark it ineligible and enter degraded mode. |
| Area occupancy grace | No value selected here | D-068 behavior is independent. Keep the duration/race policy open in RFC-002. |

#### Critical acknowledgement procedure

1. The 5-second clock starts when the complete request is handed to the transport writer, not while it merely waits in an application queue. The transport implementation must expose send failure/queue-age; the current Shipwright send API ignores the SDLNet send return and cannot yet provide this evidence.
2. At 5 seconds, resend the exact same idempotent request. At 10 seconds, resend/query the exact event identity and outcome. Do not change eventId, sessionEpoch, coordinatorTerm, tentative sequence, digest, payload, or assignment generation.
3. At 15 seconds without a conclusive durable acknowledgement, stop treating the role as healthy for this operation:
   - **Backup commit/prepare stage:** the relay atomically revokes that backup assignment and increments backupAssignmentGeneration. If the origin's PREPARED condition (when required) and the primary's own durable write both exist, the primary may complete the same event under D-034 primary-only degraded durability, marked degraded. A late acknowledgement from the former assignment is rejected. If the primary's durable write did not succeed, the event is not committed or broadcast.
   - **Origin PREPARED delivery:** the origin retries the same notice and queries by eventId. At 15 seconds, mark delivery as unknown, keep the private PREPARED record, and do not apply the personal delta or report the reward as complete. The primary cannot commit a mixed event unless it actually received and validated the notice. If the primary did receive it, it may continue the normal shared commit while the origin is temporarily unaware; the origin later resolves the certificate on reconnect. Do not infer abort or clear the record from a missing reply alone. If a notice arrives after the epoch/term/connection is stale or the event was explicitly aborted, reject it with the matching durable outcome.
   - **Primary local durable write:** serialization, validation, atomic-write, flush, read-back, or digest failure is a direct commit failure, not a network timeout. Never bypass a failed primary write by relying on the backup alone.
4. The origin's finalization acknowledgement is cleanup/retention information only; it does not block publication after the shared event is committed. Retry/query it on reconnect under the existing eventId until the origin resolves its own private transaction.
5. A timeout never licenses duplicate application. The exact event outcome record and sequence/digest chain remain authoritative. Any role change is fenced before a late response can be accepted.

#### Application liveness procedure

- PING carries a unique nonce, campaign/session identity, sessionEpoch, role/term, connectionGeneration, and (for a backup) backupAssignmentGeneration. PONG echoes that identity and nonce; stale or duplicate responses do not reset the current timer.
- PONG must be generated only after the game's main-thread packet processor has handled the PING. An automatic socket-thread echo proves only that TCP is writable and would miss a stalled game thread. PONG may report the client's applied and durable sequence/digest watermarks for diagnostics and eligibility checks, but it never substitutes for a per-event durable acknowledgement or verified file write.
- A normal current-generation PONG resets the missed-challenge counter. After three consecutive missed 10-second challenges, the relay marks the role unavailable under the team control lock. For a failed primary, fence coordinatorTerm before promotion; for a failed backup, revoke backupAssignmentGeneration before replacement/degraded mode. Never infer promotion eligibility from liveness alone.
- A TCP failure may trigger the same role transition immediately. If the app is backgrounded/suspended and cannot process the game-thread challenge, it may lose its coordinator/backup role after the liveness threshold, but its D-068 area occupancy is not released by this timer. Reconnection uses a new connectionGeneration and the existing snapshot/resync barrier; the returning participant does not reclaim its old role automatically.
- The relay's existing 30-second outbound HEARTBEAT, 10-second socket write deadline, and five-minute room inactivity cleanup are not substitutes for this nonce/PONG protocol. The first is not an application acknowledgement, the second only bounds one relay socket write, and the third is room garbage collection.

#### Tuning and unresolved limits

The 5/10/15-second per-stage deadlines and 10/30-second liveness settings are proposed defaults, not proved platform limits. Snapshot catch-up/backup seeding has a separate progress-based transfer deadline; do not reuse the small critical-event acknowledgement deadline for a large snapshot. A client with a valid PONG but repeated storage failures is still an ineligible backup. Measure foreground, background, network-switch, weak-Wi-Fi, disk-pressure, and app-resume cases before freezing values. Retry intervals must never depend on client wall-clock time.




## 6. Backup replacement and degraded mode

### 6.1 Replacement while primary remains healthy

1. Mark the current backup unavailable when its connection is lost, it fails durable verification, or it no longer matches the required session identity. Keep area occupancy behavior independent under D-068.
2. Select the next eligible candidate in deterministic roster order.
3. Transfer a full canonical snapshot at watermark W using the RFC-002 snapshot fence, then deliver a contiguous event tail through current watermark K.
4. The candidate applies the snapshot/tail, atomically writes and verifies its own complete WorldState replica through K, and returns BACKUP_READY(K, digest).
5. The relay atomically installs the new backup participant only if the coordinator term and current relay watermark still match K/digest. Only then does the client display protected/normal durability mode and require its acknowledgement for subsequent critical shared events.

If no candidate qualifies, show all participants the **Reduced protection** state defined in §7.4. The primary continues to durably save critical shared progress before broadcast under D-034. Do not freeze ordinary gameplay solely because a backup is unavailable.

### 6.2 Returning previous backup

A former backup never resumes its old replica role automatically. It must resynchronize to the current canonical epoch, sequence, and digest, receive a full snapshot/tail if needed, durably flush, and be explicitly re-designated. Its old backup term/assignment cannot authorize acknowledgements.

## 7. Coordinator failover and fencing

Keep these identities distinct:

- sessionEpoch: live session incarnation; a fresh D-039 recovery starts a new value.
- sessionSequence: D-069 accepted canonical event order.
- coordinatorTerm: relay-issued fencing generation, incremented on every successful handoff.
- connectionGeneration: transport connection generation; increments on TCP reconnect.
- backup assignment generation: distinguishes current backup role from stale acknowledgements by a former backup.

### 7.1 Unexpected primary loss

1. A TCP failure is immediate; otherwise the relay uses §5.5's three missed 10-second game-thread PING/PONG challenges (30 seconds). Under one per-team control lock, it stops accepting messages from the old coordinatorTerm, records last accepted watermark H plus semantic digest, and marks the coordinator unavailable. This authority timeout is separate from D-068's area-occupancy reconnect grace period.
2. Only the designated backup or a fully synchronized replacement candidate may seek promotion. It proves campaign/session compatibility, contiguous event application, durable state, and the relay's H/digest.
3. If it is behind, the relay may provide a complete contiguous in-memory tail from its last known applied sequence through H. The candidate applies the tail, durably flushes, and re-verifies the final digest. If any sequence/digest is missing or the relay tail overflowed, promotion is refused.
4. If the candidate contains one dual-durable critical event at H+1 that was acknowledged by the backup but not yet published by the failed primary, the candidate may submit that exact committed event under the new term. The relay accepts it only if it chains directly from H and the stored event identity/digest match. This closes the backup-ack/relay-publication crash window.
5. The relay atomically increments coordinatorTerm, installs the candidate as primary, clears the old primary role, and only then accepts new publications. The candidate starts ordinary new events at the next contiguous sequence.
6. The former primary, if it returns, is rejected under its stale term. It rejoins as a follower, resolves any local pending event IDs against canonical outcomes, receives fresh WorldState/area-clock state, and preserves its own PlayerState and local U/T.

Do not appoint the room admin, the participant with the newest timestamp/highest save revision, or an arbitrary online player. Do not promote legacy Team.state.

### 7.2 Graceful handoff

1. The old primary stops opening new sequenced changes and resolves all in-flight critical events.
2. It establishes a final watermark H/digest and gives the candidate a full catch-up path.
3. The candidate applies through H and durably flushes/verifies the canonical WorldState replica.
4. Under the relay's per-team lock, compare the old coordinator ID/term and H/digest, increment coordinatorTerm, and install the candidate.
5. Only after the relay confirms the role switch can the new primary publish H+1. The old primary becomes a follower.

### 7.3 No eligible replica

If no candidate can prove the last accepted watermark or contiguous recovery path, do not perform same-epoch promotion. Start D-070's fallback: select the best common verified checkpoint if one exists; otherwise perform the full D-039 all-participant field-specific reconciliation. Resolve remaining mutable conflicts under D-060, preserve each participant's PlayerState/U/T, and start a new sessionEpoch.

### 7.4 Player-visible durability and recovery UX (proposal)

This section defines the player-facing behavior for the D-070 mechanics above. It is a Draft UX proposal, not a new owner decision or implementation authorization.

#### Presentation rules

- Every participant sees the same campaign durability/recovery condition. The status belongs in a small, persistent session indicator with a short text label; selecting it opens a details panel with the reason and current next step.
- Use a brief notification only when protection is lost, a coordinator changes, recovery begins, or protection is restored. Do not show a blocking popup merely because the backup disconnected, a replacement is being seeded, or protection returned.
- Do not expose technical IDs or another participant's private save data in ordinary UI. Detailed diagnostics may expose role, epoch, sequence, digest, and transfer failure information to a troubleshooting view.
- Keep transport connectivity, area occupancy, durability, session recovery, and an individual event's save outcome as distinct states. A disconnected player is not automatically proof that the campaign is degraded; D-068 occupancy grace remains separate.
- Never label the session **Protected** merely because a backup is connected, has applied a snapshot in memory, or has returned a PONG. Only the current-generation durable `BACKUP_READY` proof at the current epoch/sequence/digest qualifies.

#### Campaign durability status

| Internal condition | Player-facing label | Suggested player-facing explanation |
|---|---|---|
| Current primary and designated backup both satisfy the current protected-role requirements | **Protected** | “Critical shared progress is saved on the primary and verified backup before it is shared.” |
| No eligible, verified backup is active | **Reduced protection** | “The primary still saves critical shared progress before sharing it, but there is no verified backup right now.” |
| A replacement backup is catching up or being verified | **Restoring protection** | “Protection is still reduced while a replacement backup catches up. Gameplay can continue.” |

**Restoring protection** is a substate of reduced protection, not a protected state. It may be shown as “Reduced protection · rebuilding backup” in a compact layout. It becomes **Protected** only after the new candidate sends `BACKUP_READY` for the exact current backup assignment generation, epoch, sequence, and digest after durable write, read-back, and verification.

#### Session availability and recovery status

These statuses are separate from the durability label, so they can be combined without ambiguity:

| Situation | Player-facing label | Behavior |
|---|---|---|
| Primary loss has been fenced and the designated backup is proving the relay's accepted watermark | **Switching coordinator** | Briefly gate new shared-world mutations while the candidate proves exact sequence/digest continuity and completes durable flush. Do not accept competing writers. |
| A safe replica is promoted | **Coordinator changed** | Resume shared gameplay once the promoted primary is active. Unless another participant is already installed as a durable backup, show **Reduced protection** while a replacement backup is seeded. Promotion alone does not restore protected two-device redundancy. |
| No replica can prove the accepted watermark and D-070 checkpoint/D-039 recovery is required | **Recovering shared world** | Pause shared gameplay/progression and reject new canonical WorldState events until recovery produces and validates a new session epoch. Keep local settings/menus available; do not expose a partially restored world. |
| A recovered merge is ready for each participant to review | **Review recovered progress** | Use the existing D-023 per-participant change summary and confirmation. This is not a whole-save selection screen. |

#### Required transition behavior

1. **Backup disappears or becomes ineligible.** Immediately stop counting it as the current backup after the relevant transport failure, liveness failure, stale identity, or durable-write failure is fenced. Show **Reduced protection** to all participants. If a replacement candidate is selected and transfer begins, show **Restoring protection** as a substate. Do not freeze ordinary gameplay solely because redundancy is unavailable. Critical shared events still require the primary's successful durable write before broadcast; mixed events still require the origin's private `PREPARED` record.
2. **No replacement qualifies.** Stay in **Reduced protection** and continue under D-034 primary-only durability. Do not loop indefinitely in a blocking “waiting for backup” screen. Report that other participant mirrors are asynchronous and do not count as a verified replacement.
3. **Replacement becomes ready.** Change to **Protected** only after `BACKUP_READY` is validated against the current assignment generation and exact canonical watermark/digest. Show one brief “Backup protection restored” notification. No confirmation or admin action is required.
4. **Primary disappears.** Fence the old coordinator term first. Show **Switching coordinator** and gate new canonical shared-world events during the promotion decision. If a candidate proves the relay's exact accepted watermark and durably flushes, promote it under a new term. Resume with **Reduced protection** unless a second durable backup is already established. If no candidate proves the watermark, move to **Recovering shared world**; never continue with an unverified same-epoch writer.
5. **Recovery begins.** Keep shared gameplay/progression paused. Validate participant saves and their current/.prev chains; select a common two-device checkpoint when one exists; apply only verified mutable state through that checkpoint; and reconcile additional valid monotonic progress using D-039. If no common checkpoint exists, run the full D-039 field-specific merge over all eligible compatible participant WorldStates. Use D-060 only for remaining unresolved mutable WorldState field ties. Do not ask the room admin or any player to choose whose save wins.
6. **Recovery review and resume.** Present the existing D-023 meaningful-change summary, including any rollback of unverified mutable changes and any safe monotonic progress retained. Each participant independently accepts or declines. Acceptance updates only that participant's WorldState after preserving a recoverable previous WorldState; PlayerState and local U/T stay untouched. Declining leaves that participant's local save unchanged and they do not join the recovered session. Start a new sessionEpoch only after the recovery result and required participant confirmations are established. The new session is **Protected** only after a new durable backup is ready; otherwise it starts in **Reduced protection**.
7. **Returning old primary or backup.** Show the ordinary reconnect/resynchronization state. The former primary does not reclaim authority; a former backup does not regain its role. Apply a fresh canonical WorldState snapshot/tail before gameplay resumes, preserving that returning participant's PlayerState and U/T.

#### Per-action save feedback

- While a critical event's outcome is unresolved, show **Saving shared progress…** or **Checking save status…** to the participant who initiated it. Disable the same action's repeat trigger and retry/query the exact same event identity. Never tell the player it succeeded or failed merely because an acknowledgement timed out.
- When primary and backup commit successfully, report the action normally. When the backup is revoked but the primary's durable write succeeds under D-034, the action may complete and the campaign remains **Reduced protection**; do not imply that the action itself failed.
- If the primary's required serialization, validation, atomic write, flush, read-back, or digest check fails, the critical action is **not committed** and must not be broadcast or presented as successful. Show “Couldn't save this progress. It wasn't completed; retry after the save problem is resolved.” The session must not silently bypass the failed primary write.
- If an origin's mixed-event outcome is still unknown, keep its private `PREPARED` record, block duplicate application of that action, and resolve by eventId. A lost receipt is not an abort and is not a success notification.

#### Copy and interaction constraints

- Backup loss/restoration and safe coordinator promotion are informational status changes, not modal decisions. Do not ask the admin to pick a new backup manually or select a participant's entire save.
- The only player decision in the no-safe-replica path is the already-approved D-023 review/accept-or-decline of that participant's merged WorldState. D-060 remains limited to unresolved mutable-field tie-breaking; it never becomes whole-save authority.
- A local network reconnect indicator must remain distinct from campaign **Reduced protection**. Under D-068, temporary transport loss retains area occupancy only during the configured reconnect grace period; a reconnect must reconcile to current session state before the player resumes, with no wall-clock catch-up.

## 8. Verified checkpoint format, selection, and retention

### 8.1 A locally valid snapshot

A local WorldState snapshot is structurally valid only if:

- its complete atomic record parses under a supported save/schema/mask version;
- campaignId, epoch, game/protocol, quest/rules compatibility, and ownership metadata are internally consistent;
- its canonical content recomputes to the stored semanticDigest;
- its sequence/provenance metadata is valid and not internally contradictory;
- active area-clock entries satisfy D-063/D-068 occupancy rules (no empty-area background clocks);
- its file-write completion passed the platform-specific durability procedure, including required file and directory metadata flushes; and
- its current/.prev recovery chain is internally valid.

Re-parsing after rename alone is not power-loss durability proof. The actual storage implementation must use and test the platform-appropriate flush/sync primitives.

### 8.2 Common verified checkpoint

A common verified checkpoint is the exact same checkpointId and semanticDigest stored by at least two distinct eligible participant devices for the same compatible campaign/epoch. Normally these are the primary and designated backup. Another participant mirror can serve as the second copy if it independently persisted the exact same checkpoint.

A single internally valid save is a valid D-039 merge input, but is not by itself proof that the group shared/committed that mutable state. Never promote it to whole-session authority merely because it has the highest revision or newest timestamp.

### 8.3 Deterministic selection

1. Validate all available participant WorldState snapshots and their current/.prev chains independently.
2. Group valid records by exact checkpointId/digest and distinct participant identity.
3. Select the group with the greatest sessionSequence that has at least two independent matching copies and compatible campaign/schema/quest identities.
4. If tied at the same sequence, require the same digest; different digests are not one checkpoint and must be handled as a D-039 mutable conflict.
5. Use that checkpoint as the verified baseline for mutable shared state. From other eligible saves, salvage additional valid monotonic progress through D-039 field-specific rules. Do not accept unverified later mutable changes as authoritative. A critical event marked pending, backup-unacknowledged, or otherwise not committed under the active protected/degraded mode must not be treated as committed merely because its tentative state was written to one device. Resolve its durable outcome record first; absent proof of commitment, roll it back to the last verified state unless D-039 independently establishes valid progress through its field-specific rules.
6. If no two-device common checkpoint exists, do not choose a sole snapshot as canonical. Run D-039 across all eligible compatible WorldStates and use D-060 for unresolved mutable conflicts.

No mtime, newest-save rule, highest participant revision, room-admin preference, or whole-save winner is involved.

### 8.4 Retention and write format

- Continue D-034's full atomic snapshot + verified .prev design; this RFC does not introduce an event journal.
- Keep the current complete replica and one verified previous snapshot. The checkpoint identity/digest is stored in each snapshot. A new common checkpoint supersedes the previous one only after both copies pass verification.
- Preserve unresolved event-outcome records across snapshot replacement. Once the origin has resolved an outcome and stale packets are rejected by epoch/sequence/connection generation, old event IDs can be compacted.
- A relay event tail is volatile catch-up assistance, not a durable checkpoint. Relay restart/room deletion destroys it and requires fresh D-039 recovery.


### 8.5 Proposed bounded snapshot transfer and chunk protocol

A resync transfers only the canonical shared WorldState snapshot and the metadata needed to validate/apply it: campaign/session compatibility identity, sessionEpoch, snapshot watermark W, semanticDigest, active occupied-area clocks, and required shared provenance/event-outcome metadata. It never transfers any participant's PlayerState, inventory, personal claims, or local U/T data. The recipient must preserve its own personal/local components.

#### Initial transfer limits

The following are starting limits for measurement, not frozen requirements:

| Limit | Proposal | Reason |
|---|---:|---|
| Maximum canonical uncompressed snapshot payload | **4 MiB** | Generous starting cap for WorldState plus clocks/provenance; aligned with the relay's proposed 4 MiB tail-byte budget. Actual maximum must be measured using worst-case valid campaign fixtures. |
| Raw chunk payload | **64 KiB** | Keeps each base64 JSON chunk near 88 KiB before small metadata overhead, far below Anchor's existing 8 MiB packet limit. |
| Maximum chunks per snapshot | **64** | Derived from 4 MiB / 64 KiB. |
| Unacknowledged chunk window | **4 chunks per transfer** | Bounds in-flight raw data to 256 KiB per transfer and limits pressure on the relay's 256-entry send queue. |
| Concurrent active transfers | **2 per team**, at most **1 inbound transfer per participant** | Allows a backup replacement plus one ordinary reconnect/resync without allowing simultaneous join storms to multiply memory without bound. |
| Relay in-flight chunk payload | **512 KiB per team maximum** | 2 transfers × 4 chunks × 64 KiB; excludes small fixed metadata. The relay references shared event-tail entries rather than copying their payloads per transfer. |
| Transfer no-progress deadline | **30 seconds** | A transfer that has not advanced after retries is explicitly aborted. |
| Absolute transfer deadline | **120 seconds** | Prevents a client from holding a slot indefinitely by trickling data; a fresh transfer is required after expiry. |

No compression is proposed for v1. It complicates content hashing and cross-platform behavior while a WorldState snapshot should be relatively small. If measurements show a valid snapshot exceeds 4 MiB, stop and review the schema/limit before raising the cap; never truncate, omit fields, or split semantic meaning to fit. A snapshot over the accepted hard cap fails with an explicit **SNAPSHOT_TOO_LARGE** result and cannot become a backup.

#### Transfer envelope and chunk validation

1. The primary captures one immutable canonical snapshot at sequence W on the game-thread sequencer. Its transfer envelope includes transferId, campaignId, sessionEpoch, compatibilityFingerprint, W, semanticDigest, exact total uncompressed byte length, chunk size/count, and a versioned snapshot-payload digest. The transferId is unique and bound to the recipient participantId and current connectionGeneration.
2. The canonical uncompressed snapshotPayload is a versioned JCS byte stream containing the complete WorldState snapshot and required session/checkpoint metadata, but excluding transport-only transferId/chunk fields. **snapshotPayloadDigest** is SHA-256 over those exact payload bytes with a snapshot-transfer domain prefix. The separately recomputed semanticDigest covers only the semantic WorldState projection as specified in §3.1. Both must validate; one does not substitute for the other.
3. Each chunk identifies transferId, zero-based chunk index, byte offset, exact raw length, and a digest of the raw chunk bytes. Payload encoding is base64 in the JSON packet. The receiver rejects a wrong offset, unexpected length, out-of-range index, over-limit total size, invalid base64, or a chunk digest mismatch.
4. The receiver acknowledges a chunk only after its exact bytes have been accepted into the bounded temporary staging area. A duplicate with the same transferId/index/digest is idempotently acknowledged; the same index with different bytes aborts the transfer and fails closed.
5. Keep at most four unacknowledged chunks per transfer. Acknowledgement reports the highest contiguous received index and a selective bitmap for the rest of the four-chunk window. The sender transmits further chunks only as the window opens; it must not enqueue all 64 chunks into the existing Anchor outgoing queue or relay client send queue.
6. Retry the identical chunk (same transferId/index/offset/bytes/digest) at 5 and 10 seconds. At 15 seconds without its acknowledgement, abort that transfer. A 30-second no-progress or 120-second absolute deadline also aborts. This is a transfer failure, not proof that the player or coordinator is dead; retry with a fresh snapshot/transferId when the primary is available. It does not change the §5.5 role-failure detector.
7. The completed staging file must match total length and snapshotPayloadDigest, parse under the exact supported schema/compatibility set, and recompute to the announced semanticDigest at W. Missing/duplicate JSON fields, invalid metadata, or unsupported schema fail closed.

#### Snapshot plus live-tail atomicity

- The relay arms recipient-specific tail capture before the primary captures the immutable snapshot at W. Events after W continue to be retained and streamed in strict sequence/digest order.
- The receiver stages the snapshot and the W+1..K event tail without exposing intermediate state to gameplay. It validates the complete contiguous chain and explicit completion marker K, constructs the resulting WorldState through K, and only then performs one game-thread state swap/local atomic mirror update that preserves the recipient's PlayerState and U/T.
- A **SNAPSHOT_RECEIVED** acknowledgement means bytes are staged and snapshotPayloadDigest is valid. It does **not** mean resync is complete.
- A **RESYNC_APPLIED(K,digest)** acknowledgement means the full snapshot plus every contiguous event through K was validated and atomically applied in memory. This does not make the recipient a backup.
- A **BACKUP_READY(K,digest,backupAssignmentGeneration)** acknowledgement is sent only after the candidate additionally durably writes/flushes the local WorldState replica, reads it back, and verifies the exact checkpoint identity/digest. Only this stronger acknowledgement permits backup installation.
- If the tail needed to reach K exceeds the bounded retained tail, the recipient buffer cap, or the 120-second transfer window, abort the whole staged operation, discard the temporary snapshot, and restart with a new snapshot at a newer watermark W. Never apply snapshot W and then continue with a partial tail while presenting the client as synchronized.
- If the primary fails and no complete snapshot/tail transfer can prove the relay's accepted watermark, do not promote the candidate; use D-070 checkpoint/D-039 recovery.

#### Transfer scheduling and memory bounds

- At most two resync/snapshot transfers run per team. Each participant can have only one active inbound transfer for the current connectionGeneration.
- If all slots are occupied, return **RESYNC_BUSY** with a bounded retry-after hint; do not place a snapshot payload or unbounded pending request in a relay queue. Client retry uses bounded backoff (initial 2 seconds, then 4, then 8 seconds maximum) and revalidates the epoch/connection generation before retry.
- A backup-replacement/candidate-readiness transfer has priority over an ordinary follower resync when a slot becomes available. Do not interrupt an already-valid transfer solely for priority. Ordinary resync requests are admitted fairly in arrival order after role-critical work.
- Abort and release transfer state immediately on recipient disconnect, stale connectionGeneration, epoch/term change, recipient rejection, digest/size error, deadline, or tail-gap. A reconnect always receives a new transferId and starts a fresh fence.
- Relay keeps only the bounded in-flight chunk window and references to the already-bounded shared tail; it does not buffer a second full snapshot copy per recipient. On recipients, stage the snapshot in a temporary file/stream with a strict 4 MiB cap plus the separately bounded event-tail staging area. Delete the temporary stage on every abort path. The current local save remains untouched until the full snapshot/tail is validated.
- Keep control, critical-event, and liveness traffic ahead of snapshot chunks. Snapshot chunks are low priority and may be paused/aborted under send-queue pressure; they must never consume the queue needed for coordinator fencing, critical ACKs, PING/PONG, or resync abort messages.

#### Existing transport prerequisite

At the audited Shipwright source pin, Network::SendDataToRemote() calls SDLNet_TCP_Send() once and ignores the returned byte count. TCP may require multiple writes; packet size below the relay limit does not prove the entire JSON frame was sent. Before relying on this chunk protocol, the transport must implement and test complete-frame send semantics (loop over partial writes or an equivalent bounded send-all mechanism), surface errors/queue age, and preserve null-frame boundaries. The receive side currently reads in 512-byte pieces and assembles null-terminated JSON frames; it can accumulate a larger frame, but this does not fix partial outgoing writes. No such transport fix is made by this RFC.


## 9. Minimal relay control plane

The relay should store only volatile per-team control metadata and bounded live catch-up/transfer data described in §3.2–§3.3 and §8.5:

- campaign/session compatibility identity and sessionEpoch;
- sessionCoordinatorId, backupParticipantId, coordinatorTerm, backup assignment generation;
- last accepted sessionSequence and semantic digest;
- tail floor/last sequence and digest, encoded byte count, oldest retained age, and an explicit contiguous/overflow status;
- per-client resync state and references to the bounded contiguous event tail;
- in-flight critical event identity/ack/publication state and per-origin pinned unresolved outcome records needed to finish or replay an ambiguous publication;
- a bounded recent terminal-outcome cache;
- aggregate per-team limits for active resync/catch-up buffers.

It must not store canonical WorldState, PlayerState, inventory, reward claims, or permanent campaign history. Durable unresolved outcome records remain on the primary and backup participant devices; the relay's copies are temporary coordination aids.

Required enforcement:

- derive sender participant ID from the accepted TCP Client object and team membership; do not trust a clientId field inside a JSON packet for authority;
- accept normal canonical publications only from the current primary and exact coordinatorTerm;
- accept backup acknowledgements only from the designated backup and current backup assignment generation;
- check epoch, contiguous sequence, previous digest, resulting digest, and duplicate event IDs;
- update high-water metadata and append/fan out the accepted event atomically under the per-team lock;
- begin a resync recipient buffer before asking the coordinator for a snapshot; atomically send snapshot W, contiguous events W+1..K, completion K, then live K+1+;
- make all buffer overflow and disconnect conditions explicit. A client with a gap must receive a new full snapshot, never silent event skipping.

The wire packet names in this RFC are conceptual only. The current Anchor protocol does not implement these operations.

## 10. Required failure and recovery tests

Before implementation can be considered safe, the test plan must cover at least:

1. Normal critical event: primary and backup contain matching durable sequence/digest before relay broadcast; no other participant acknowledgement is required.
2. Lost backup acknowledgement: exact retry returns the same event outcome and never applies the event twice.
3. Primary loss before backup persistence: backup remains at H; uncommitted event is not broadcast or promoted.
4. Primary loss after backup persistence/ack but before relay publication: backup promotes and publishes the exact same eventId/sequence once under the new term.
5. Primary loss after relay acceptance but before one client receives the packet: reconnecting client resyncs to the accepted watermark without a gap.
6. Backup loss: a replacement catches up by fenced snapshot/tail, flushes, and only then becomes active; until then everyone sees degraded mode.
7. Relay tail overflow or sequence gap: candidate is refused promotion and D-070 checkpoint fallback begins.
8. Former primary reconnects after promotion: stale term is rejected; its local PlayerState/U/T remain unchanged through resync.
9. Wrong epoch, quest fingerprint, schema, event ID reuse with different digest, or corrupted snapshot: fail closed.
10. Power loss during primary or backup snapshot replacement: recover only from verified current/.prev files, with both components of any local PlayerState+WorldState transaction treated atomically.
11. Checkpoint fallback: exact two-device checkpoint selected by identity/digest, not timestamp/revision; later monotonic progress is merged via D-039.
12. No common checkpoint: full D-039 field-specific reconciliation and D-060 mutable conflict handling; no whole-save source selection.
13. Relay restart or room expiry: no attempt to reconstruct from relay cache; fresh D-039 epoch.
14. Degraded mode: primary-only D-034 durability is visible; a returning backup is fully reseeded before protected mode resumes.
15. Four-player operation: one primary, one backup, and remaining participants as asynchronous mirrors; no all-player commit quorum.
16. Recovery with a locally persisted but unacknowledged critical event: prove the event outcome or restore the prior verified local transaction; do not infer commitment from the existence of a pending save write.
17. A category-A personal reward is durably committed on its owner's device before success is reported, without waiting for a backup when it has no shared effect.
18. A category-B globally consumed pickup with a personal award and a key spend/shared-door change use the mixed-critical origin-prepare plus primary/backup commit; no reward or shared effect appears complete before the required durability conditions.
19. Clock and other W-batchable updates receive contiguous D-069 sequences, obey the 30-second/earlier-trigger flush bound, and are included through the preceding sequence in the next critical durable snapshot.
20. A verified shared milestone is dual-durable before publication; a separate participant reward claim remains local P-critical and can be claimed later.
21. U/T fields and unverified raw flags are not synchronized or promoted by the event-classification mechanism.
22. A lost backup acknowledgement is retried with the same eventId/sequence/digest; a delayed old-generation acknowledgement is rejected after assignment revocation.
23. A lost origin PREPARED receipt leaves delivery unknown: the origin keeps its private pending record, retries/queries by eventId, and only applies/clears it after an authoritative commit/abort outcome.
24. Three missed game-thread PONG challenges fence the coordinator/backup role; a socket write succeeding without a PONG does not count as liveness.
25. A disconnected/backgrounded participant retains D-068 area occupancy while coordinator/backup role liveness is handled independently.
26. A backup with healthy PONGs but failed/late durable writes becomes ineligible; liveness never substitutes for durable acknowledgement.
27. Tail count, byte, and age limits independently evict only complete prefixes and advance tailFloorSequence/tailFloorDigest atomically.
28. An event exceeding the aggregate tail byte budget is relayed only under the packet contract, marks the older tail range unavailable, and cannot be used to promote a replica missing that event.
29. A resync buffer overflow/expiry aborts with explicit RESYNC_GAP, discards staged partial state, and restarts from a fresh snapshot; no client resumes on a partial tail.
30. A primary failure with candidate baseline below tailFloorSequence refuses same-epoch promotion and enters D-070 checkpoint/D-039 fallback.
31. Concurrent resync attempts cannot exceed the two-transfer per-team/one-inbound-per-recipient limits; an affected transfer is explicitly refused/aborted/restarted rather than growing memory without bound.
32. Relay restart clears volatile tail state; no client-provided tail/watermark can reconstruct a safe promotion proof.
33. An origin with an unacknowledged terminal outcome cannot submit a second critical shared event; other origins may continue.
34. A W-only outcome remains pinned until EVENT_OUTCOME_RECEIVED; a mixed outcome remains pinned until local finalization is acknowledged, including across reconnect/handoff.
35. Once the origin acknowledges an outcome, exact record compacts; a stale replay at/below accepted sessionSequence cannot apply again.
36. Reuse of an eventId with a changed descriptor while its exact record is retained fails closed; an outcome older than the recent cache requires canonical resync and is never replayed as a new assigned sequence.
37. Snapshot chunk count/size/offset/index/digest validation rejects malformed, oversized, reordered-conflicting, or mixed-transfer chunks.
38. Four-chunk window retransmits identical chunks after lost ACKs without filling the relay's 256-entry send queue.
39. Snapshot plus W+1..K tail remains staged and unapplied until full payload digest, semantic digest, contiguous tail, and completion K all validate.
40. Primary failure or tail overflow during transfer discards the stage and refuses same-epoch promotion unless a safe replica proves the final watermark.
41. Two concurrent transfers stay within the relay's 512 KiB in-flight chunk budget; a third receives RESYNC_BUSY and bounded retry backoff.
42. Recipient disconnect, stale connectionGeneration, epoch/term change, and every timeout release transfer/window state and delete temporary staging; retries use a fresh transferId.
43. Backup candidate sends BACKUP_READY only after local durable write, read-back, and exact watermark/digest verification; SNAPSHOT_RECEIVED or RESYNC_APPLIED alone cannot install it.
44. Partial SDLNet_TCP_Send writes are detected and completed or treated as send failure; a chunk is never assumed delivered from one send call.

45. Backup loss is visibly reported to all participants as **Reduced protection**; ordinary gameplay continues, the old backup generation is fenced, and critical WorldState events still require the primary's durable write before broadcast.
46. When no replacement qualifies, the session remains in **Reduced protection** rather than freezing or waiting indefinitely; asynchronous participant mirrors are not misrepresented as a verified backup.
47. Replacement catch-up displays **Restoring protection** while protection is reduced; the UI returns to **Protected** and shows one restoration notice only after exact-current `BACKUP_READY` durable write/read-back verification.
48. On primary loss, shared-world event admission is gated during term fencing and promotion. A safely promoted former backup resumes as primary but the UI remains **Reduced protection** until a new designated backup is durably ready.
49. If no replica proves the relay watermark, all participants see **Recovering shared world**; gameplay remains gated, no stale same-epoch writer is accepted, and no whole-save/source-selection popup is offered.
50. Recovery selects a valid common checkpoint when available, salvages only valid monotonic progress through D-039, or uses full field-specific D-039 merge when no common checkpoint exists; D-060 handles only unresolved mutable W ties.
51. Recovery's D-023 review shows meaningful recovered/rolled-back WorldState changes; acceptance preserves each participant's PlayerState/U/T and previous WorldState backup, while declining leaves that participant's local save untouched and outside the session.
52. A critical action with an unknown acknowledgement shows **Checking save status…**, blocks duplicate triggering, and is resolved by the same eventId; it is never falsely reported as committed or aborted. A failed primary durable write means the action is not committed or broadcast.
53. A returning primary/backup or disconnected participant does not reclaim its former role automatically; it receives fresh canonical resynchronization before shared gameplay, and network status remains distinct from durability status and D-068 occupancy.
 
## 11. Remaining design questions

This draft resolves the main shape but intentionally leaves these details open for focused review:

1. **Proposed resolution in §4.1:** the participant that initiates and successfully completes the final D-039 merge becomes initial primary, with epoch baseline sequence 0 and coordinator term 1. This is a technical default for owner review, not a change to D-039/D-060 authority.
2. **Resolved in §4.2–§4.3:** use A4's existing per-save player.playerId as participantId; sort eligible candidates by ascending 128-bit ID. No join-order field or new persistent ID is needed. Preserve a healthy active backup; use backupAssignmentGeneration to fence replacements.
3. **Proposed in §3.1:** use RFC 8785 JCS over an explicit WorldState semantic projection, then SHA-256 with domain/version separation. The semantic field set and full WorldState golden vectors remain open until RFC-001/RFC-002 finish the area-clock/milestone/schema definitions; SHA-256 provider selection also awaits a common-dependency audit.
4. **Proposed resolution in §5.4:** five paths distinguish local P-critical claims, W-critical milestones/claims, mixed-critical transactions, W-batchable shared state, and local/transient/unsynchronized state. Exact action-to-field verification remains open; see §5.4 for age/teleport, boss mid-encounter, and door/switch review boundaries.
5. **Proposed in §5.5:** critical durable-ack soft/retry/hard deadlines of 5/10/15 seconds; application PING every 10 seconds with three missed game-thread PONGs (30 seconds) for role failure detection; TCP errors are immediate. These are initial engineering defaults requiring platform measurements, not approved guarantees. D-068 area-occupancy grace remains separate and unresolved.
6. **Proposed in §3.3:** start with 512 events / 4 MiB encoded bytes / 120 seconds per team, contiguous-prefix eviction, and explicit resync restart / promotion refusal on gaps. Measure real event traffic, relay memory, concurrent resync behavior, and the maximum roster before freezing limits.
7. **Proposed in §8.5:** 4 MiB maximum canonical snapshot, 64 KiB raw chunks, 4-chunk window, 2 active transfers/team, 30-second no-progress and 120-second absolute deadline. Measure worst-case WorldState snapshots and tune the cap/window; fix/verify SDLNet partial-write handling before relying on transfer.
8. **Proposed in §3.2:** pin exact outcomes only while in-flight or until the origin acknowledges receipt/finalization (one unresolved critical shared outcome per participant); keep a recent 256-outcome / 120-second cache. The maximum roster size and total hard memory cap must be reconciled before implementation.
9. **Proposed resolution in §7.4:** player-facing Protected / Reduced protection / Restoring protection states, coordinator-switch and no-safe-replica recovery status, per-action unknown-save feedback, and the D-023 review flow. Owner review remains open; no new decision is implied.
10. Complete D-068 grace-period duration and race-safe reconnect/expiry handling in RFC-002.
11. Complete RFC-002 area-clock update cadence/coalescing and the full scene/room/alternate-header catalogue.
12. **Resolved in §5.1.1–§5.1.2:** cross-device mixed events use an event-origin local PREPARED record plus the primary/backup shared commit certificate. The origin's personal data remains local; its prepare receipt is event-specific, not a general mirror quorum. D-034/D-070 are unchanged.

This draft is not a wire-protocol specification and does not authorize source changes, Anchor protocol changes, builds, merges, or PRs. The next review should challenge the ordering/failure cases and settle the remaining identity, timeout, and storage details before any implementation task is defined.
