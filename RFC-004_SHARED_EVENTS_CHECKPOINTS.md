# RFC-004 — Canonical Shared-World Events, Replica Durability, Checkpoints, and Recovery

**Status:** Draft — D-071 reconciliation applied; technical proposal awaiting owner review  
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

- Shipwright HarkinianPad source: PCMan369/Shipwright, branch anchor-ios-networking, commit ad4168a4e46be941e51965c6b9ad7ad891310030.
- Owner-tested desktop source: PCMan369/Shipwright, branch task-004-split-save, commit 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- Anchor relay: garrettjoecox/anchor, branch main, commit 55971905898c5716d9e14896034b02d676eeda36.

Relevant source files:

- [Shipwright Anchor.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp)
- [Shipwright Network.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp)
- [Shipwright UpdateTeamState.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp)
- [Shipwright RequestTeamState.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/RequestTeamState.cpp)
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
- [Shipwright Network.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp)
- [Shipwright Anchor.cpp](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp)
- [Anchor server.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/server.go)
- [Anchor client.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go)

These facts mean the existing heartbeat cannot be treated as a durable-event acknowledgement, a game-thread liveness response, or proof that the coordinator is still able to sequence events. The proposed mechanism below is new protocol work, not a description of current behavior.

Verified constraints in the current source:

1. Shipwright queues incoming Anchor JSON for game-thread processing. Outgoing JSON is queued and drained by the network worker. The underlying TCP send return value is ignored; a successful enqueue/send attempt is not an application-level durable acknowledgement.
2. The current UPDATE_TEAM_STATE packet serializes the whole legacy gSaveContext and current-scene flags. The relay's Team.state is therefore a legacy whole-save cache, not a canonical WorldState replica.
3. The relay replaces Team.state and clears its team queue on UPDATE_TEAM_STATE. Team.queue is in memory, capped at 512 packets, and drops oldest entries on overflow. The client TCP write queue is also bounded (256 queued packets) and disconnects a client when full. The relay's maximum inbound packet is 8 MiB.
4. Rooms, teams, cached state, and queues are in memory. A relay restart loses them; inactive rooms are cleaned up after five minutes.
5. The current relay has no sessionEpoch/sessionSequence/coordinatorTerm enforcement or durable-backup acknowledgement protocol. Current generic team packet handling is not a canonical single-writer authorization boundary. New control handlers must derive sender identity from the authenticated server-side Client connection and team membership, not trust a JSON clientId field supplied by the packet.
6. The existing relay queue is not a recovery log and must not be treated as one. The proposed latest-snapshot cache is also volatile; after relay restart, D-039 recovery is required.

Conclusion: implement a small relay control plane for identity, ordering, sender fencing, and backup acknowledgements. Replace event-tail retention and chunked catch-up with one bounded, volatile latest-canonical-WorldState snapshot per team. Participant devices remain the durable source; the relay cache is not a database. Do not repurpose the legacy whole-SaveContext Team.state as the D-070 replica.
 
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
- The permanent `world.claims` set, including each distinct `(claimId, claimantParticipantId, eventId)` identity and explicit `legacy-import` provenance. Validate and sort this set by its canonical tuple representation; deduplicate only exact identities.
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
- Changing one included W bit, shared age, campaign rule, consumed-location bit, permanent claim claimant/event identity, milestone, map field, or active area-clock value changes the digest.
- Reordering an unordered milestone set does not change the digest; duplicate IDs are rejected. Reordering a semantically ordered fixed array does change it.
- All supported desktop and iOS targets produce byte-identical canonical UTF-8 and the same digest for each golden fixture.

At implementation time, select a SHA-256 provider only after auditing the common cross-platform dependencies. The provider must pass the same published primitive vectors on every target; do not substitute std::hash, platform-native ad hoc hashes, or a new dependency without review.

The digest is an equality/integrity fingerprint, not sender authentication, a signature, or protection against a malicious participant. Relay authorization and term/connection fencing remain separate requirements.

Every event carries the previous accepted sequence/digest and resulting sequence/digest. The coordinator, backup, and relay reject a wrong epoch, wrong base sequence, non-contiguous sequence, or digest mismatch rather than applying around a gap.


### 3.2 Event identity, claim ownership, and bounded outcome retention

Every critical shared event has a stable `eventId` created once by its origin and retained unchanged across retries/reconnects. Use origin participant ID plus a random 128-bit nonce, never a TCP connection ID or timestamp. The primary assigns the D-069 `sessionSequence`. Retries keep the same eventId and immutable event descriptor.

**Every new co-op globally consumed location must have permanent claimant/event evidence.** New co-op WorldState must not represent a category-B consumed location as only a bare boolean/bit. A location's permanent `world.claims` set may contain multiple distinct records, each identified by stable `claimId`, `claimantParticipantId`, and `eventId`. D-039 unions the set and deduplicates exact identities only; distinct claimants/events for one location are preserved and do not block D-039. An explicit `legacy-import` seed may coexist with co-op records and must retain its provenance. Source `sessionEpoch`/`sessionSequence`, resulting digest, and commit/publication identity remain in the separate operational outcome ledger; they are not duplicated into permanent claim records. Claim records contain no inventory, reward amount, or private PlayerState delta.

**Pending critical-event ledger.** Every complete canonical snapshot carries bounded operational outcome records for every unresolved critical shared event, including WorldState-only and mixed-critical events. Each record contains eventId, origin participant ID, source epoch/sequence, event descriptor digest, applicable origin PREPARED digest, primary/backup commit identity, resulting semanticDigest, and terminal state. It contains no private PlayerState value/delta or U/T data. The ledger is excluded from D-059 semanticDigest but included in the exact snapshot-payload integrity digest. `pendingMixedOutcomes` may remain as a subset/view for mixed events, but it is not the only ledger.

The primary and backup retain each unresolved record until its applicable terminal/finalization acknowledgement; mixed P+W records remain until the origin durably applies its private P delta and W mirror atomically, then acknowledges `ORIGIN_FINALIZED`. Complete snapshots delivered to mirrors carry the still-pending generic ledger, allowing any participant that later durably saves a snapshot to help resolve an origin that missed the broadcast. Mirrors remain asynchronous; their acknowledgements do not join the protected commit quorum.

#### Retention and idempotency

- Keep the exact state/ack record until commit/abort and publication status are definite.
- Keep a mixed outcome in the replicated ledger until the origin durably applies its own P delta and canonical W mirror in one local atomic save, then acknowledges `ORIGIN_FINALIZED`.
- A participant may have at most one unresolved mixed/critical shared outcome at a time. A different participant's event is not blocked by that per-origin limit, although the canonical sequencer still serializes commit order.
- Preserve unresolved outcome records across handoff, snapshots, and D-070 recovery. A private PREPARED record is never merged as progress and never proves that the shared event committed.
- A duplicate exact eventId returns its original outcome. Reusing it with another origin, epoch, or descriptor digest fails closed. Stale sequence/term/generation records cannot be replayed as new events.
- Keep a bounded recent-outcome cache for diagnostics/retries (initial proposal: 256 outcomes or 120 seconds, whichever expires first, subject to a byte cap). It is not permanent campaign history.

### 3.3 Relay latest-snapshot cache and replacement semantics

The proposed relay holds **one complete current canonical WorldState snapshot per team** in volatile memory, alongside session identity, accepted sequence, semanticDigest, and snapshot-payload digest. It stores no event tail, replay log, per-recipient tail buffer, or permanent campaign data. The snapshot contains canonical WorldState, active occupied-area clocks, D-059 provenance, permanent claimant/event identities, and the pending critical-event outcome ledger. It never contains any participant's PlayerState or local U/T.

The primary publishes a complete replacement snapshot for each accepted canonical update. The relay accepts it only when the sender is the current primary, session/compatibility and term are valid, baseSequence/baseDigest match the relay's latest accepted watermark, the new sessionSequence is exactly H+1, and the entire payload/schema/semantic digest validates. The relay atomically replaces its latest snapshot and watermark under the per-team control lock, then fans out that complete snapshot.

A client may miss intermediate snapshots: a newer complete snapshot is a full replacement and can be applied directly after validation. Clients discard older snapshots, reject same-sequence/different-digest data, and never merge partial snapshots. The relay coalesces obsolete queued snapshots for a slow recipient in favor of the newest complete state.

A backup behind the relay can receive the latest full snapshot and become ready only after durable write, read-back, and exact sequence/digest verification. On primary loss, a candidate may receive that same relay snapshot and durably flush it before promotion. If the cache is absent/corrupt/unverifiable, same-epoch promotion is refused and D-070 checkpoint/D-039 recovery begins. Relay restart/room loss clears the cache; the relay is not durable storage.

This replaces the previous 512-event/4-MiB/120-second tail proposal and removes tail floors, prefix eviction, tail-gap recovery, and tail-overflow logic.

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
3. Its in-memory canonical replica matches the relay's current accepted watermark and semantic digest, or it can receive and validate the relay's complete latest snapshot.
4. It has successfully completed the platform-appropriate durable snapshot write, required file and directory/metadata flushes, read-back parse, and digest verification. A client-reported capability flag alone is insufficient; the actual platform storage implementation must have passed durability testing.
5. It is connected and able to process and return replication acknowledgements. A suspended/backgrounded app that cannot process/acknowledge replication is temporarily unavailable as a backup. This does not release its logical-area occupancy under D-068.
6. It is not currently in a resync, recovery, incompatible-state flow, or unresolved local PREPARED critical transaction that prevents it from safely applying/finalizing its replica.
7. It is not the primary coordinator and is not already bound to another live connection in the same campaign/session.

A duplicate live participantId claim is not a second participant. Reject the second simultaneous binding. A genuine reconnect may replace the old connection only after the relay fences/closes the old binding and advances connectionGeneration; packets from the old connection are then rejected. Do not automatically resolve duplicate IDs by assigning a different transport clientId, because that would create two apparent participants backed by one personal save identity.

The ID is a stable pseudonymous save identity, not proof of a human identity or cryptographic authentication. Do not invent device fingerprinting or use names/colors as security or identity inputs.

### 4.3 Deterministic selection and replacement

1. Form the candidate set from the accepted live-session roster, excluding the primary and participants ineligible under §4.2.
2. Sort by raw 128-bit participantId ascending; the ID has no trust, progress, device-quality, or admin meaning.
3. A candidate behind the relay watermark receives the relay's one complete latest canonical snapshot. Because it is a full replacement, no historical event tail or event replay is required.
4. The candidate validates and atomically applies only WorldState/replication metadata while preserving its own PlayerState/U/T, durably writes it, reads it back, and verifies the exact epoch/sequence/semanticDigest/payloadDigest.
5. The relay installs the candidate only under the per-team lock and only if coordinatorTerm, backupAssignmentGeneration, accepted watermark, and full snapshot identity still match. If a newer snapshot arrives during catch-up, send that newer complete snapshot and require readiness for it.
6. Keep a healthy backup; do not preempt it because a lower-ID participant reconnects or the roster changes.
7. If the current backup becomes unavailable, revoke its generation. If no critical event is in an ambiguous backup-commit state, the primary may enter D-070 Reduced protection while a replacement catches up. An unknown in-flight commit acknowledgement is IN_DOUBT and must be resolved before degraded-mode writes proceed.
8. A returning former backup receives the latest complete snapshot and passes a fresh durable readiness check; it never reclaims or preempts automatically.
9. If no candidate qualifies, remain in degraded mode. Do not pause ordinary gameplay solely to fill the backup role. Primary failure still requires D-070 safe promotion or checkpoint/D-039 recovery.

## 5. Replication and acknowledgement order

All canonical shared changes pass through one game-thread sequencer. A critical shared event cannot be overtaken by a later critical shared event while its durable outcome is unresolved. A PlayerState-only critical claim is committed locally under §5.4; it does not enter the shared sequencer or require coordinator/backup availability.

### 5.1 Critical shared event

A critical shared event changes canonical WorldState and may also change one participant's PlayerState. If both change, the participant whose P changes is the **event origin**. The origin's private data never leaves its device.

#### Normal protected-mode transaction

1. **Origin PREPARED (mixed events only).** The origin validates private preconditions, creates a stable eventId, and durably writes a private redo record in its full atomic save before the primary can commit the shared effect. The affected P amount/item/resource remains unapplied and reserved until finalization. Do not lock an entire numeric field when only one amount/item is implicated. The record binds eventId, origin participant ID, sessionEpoch, descriptor digest, base values/revision, and the private redo delta. A W-only event omits this step.
2. **Primary PREPARED.** The primary validates the shared transition, confirms the origin's PREPARED receipt when required, allocates the next D-069 sequence, and durably writes the complete immutable candidate into its primary-local `replication.pendingPrimaryCandidate` record, including event/base/result/term/backup-assignment identity and the candidate snapshot or exact bounded durable staging representation. It does not expose or publish the candidate yet.
3. **Backup COMMITTED.** The backup verifies the primary's exact prepared event, base sequence/digest, epoch/term, origin/prepare digest, and backup assignment generation. It durably writes the complete candidate WorldState and matching COMMITTED outcome, then reads back and verifies it. If the backup is also the origin, its own P redo is applied atomically with its W replica in that same write. It returns `BACKUP_COMMITTED` only after durable verification. This is the durable backup commit record.
4. **Primary finalization.** In protected mode, after receiving a valid `BACKUP_COMMITTED`, the primary atomically promotes the prepared candidate to its active WorldState and stores the matching outcome. If the primary is also the origin, its P redo and canonical W update occur in the same local atomic save. If this write fails, the primary does not publish; the already-committed backup can take over through D-070. **D-072 in-flight degraded exception:** if the backup becomes unavailable after the event began, the primary may instead revoke/fence that exact backup-assignment generation and durably finalize/publish only the identical candidate already in `pendingPrimaryCandidate`. This finalization must write the terminal primary-only degraded outcome before publication; if the primary's finalization write fails, do not publish.
5. **Relay publication.** Only after the primary has durably finalized its matching WorldState does it submit the complete snapshot. The relay validates sender/term/sequence/base digest and payload integrity, updates its volatile latest-snapshot cache, and fans out the complete replacement. Relay acceptance is the publication point, not the source of durability.
6. **Other-origin finalization.** If the origin is neither primary nor backup, it atomically applies its private P redo and canonical W snapshot in one local save after receiving/proving the committed outcome. Only then may the action be reported complete to that origin. It sends `ORIGIN_FINALIZED`; if offline/missed, its PREPARED record remains local and the outcome remains in later full snapshots.
7. **Idempotency.** Exact eventId always resolves to the same outcome. A duplicate certificate cannot apply a reward/key delta twice. Only the origin may finalize its private redo.

The commit decision is recoverable from the backup's durable COMMITTED record; publication waits for the primary's matching durable finalization. If the primary fails after backup COMMITTED but before publication, the backup may promote and publish that exact H+1 snapshot under the new term. If the backup acknowledgement is lost, query/retry the same eventId; timeout is not abort. If the backup becomes unavailable after the event began, D-072 permits roll-forward only of the exact already-durable primary candidate after revoking/fencing the old backup-assignment generation. The order is intentionally **fence first, finalize second**; do not reverse it. A crash after fencing but before the primary's finalization write leaves the primary candidate uncommitted by itself. A matching durable backup COMMITTED record for that exact event can still prove the same event even if the assignment has since been revoked; otherwise the event remains IN_DOUBT and follows D-072 evidence recovery/explicit-abandonment rules.

#### Degraded-mode transaction

When no eligible backup was installed **before** the event began, D-070 permits primary-only D-034 durability. The origin still PREPAREs a mixed event. The primary durably writes the full candidate WorldState/outcome (and its own P redo in the same atomic save if the primary is the origin) before publication. Mark the result degraded; do not claim two-device protection.

If the backup becomes unavailable during an in-flight protected transaction, fence/revoke its assignment generation. If the primary has a durable verified `pendingPrimaryCandidate`, it may roll forward that exact immutable event under primary-only degraded durability and publish the same candidate identity. If no such durable candidate exists, or its identity/integrity cannot be proved, the event remains IN_DOUBT and must be resolved through D-070 recovery; never invent a replacement event or candidate.

#### Origin-role cases

- **Origin is primary:** after the backup's durable commit acknowledgement, primary finalization atomically applies the private P delta and canonical W candidate.
- **Origin is backup:** the backup's commit write atomically applies its own P delta and W replica; it never sends P to the primary.
- **Origin is another participant:** only that participant stores the private PREPARED redo; primary/backup persist the canonical W effect and non-private event identity; the origin later applies its P delta after matching commit proof.

#### Crash, disconnect, and recovery behavior

- Crash before origin PREPARED: no mixed shared effect may proceed.
- Crash after origin PREPARED but before primary PREPARED: no shared commit exists; retain the local record until explicit abort/recovery resolution.
- Crash after primary PREPARED but before backup COMMITTED: no publication is allowed from a torn/missing candidate. An explicit durable NOT_COMMITTED result permits abort. If the backup becomes unavailable, a surviving primary may roll forward only when its complete exact candidate is durably verified and the old backup assignment is fenced under D-072; otherwise the event remains IN_DOUBT and goes through D-070 recovery.
- Backup COMMITTED succeeds but ACK is lost: retry/query the same eventId. If the primary fails, backup can publish the exact committed snapshot after safe promotion. If the backup itself becomes unavailable, the primary may use the D-072 exact-candidate roll-forward only after assignment fencing; a late ACK from the revoked generation is not a current backup ACK.
- Primary fails after backup COMMITTED but before primary finalization/publication: backup promotes only after fencing and proving relay H. It must inspect its own durable record first; if it has the exact committed H+1 candidate chained from H, preserve and publish H+1 under the new term rather than overwriting it with H.
- Primary finalization or relay publication retries use the same event/snapshot identity. Exact duplicate is idempotent; conflicting payload at that sequence fails closed.
- Origin misses broadcast or crashes during local finalization: startup/reconnect queries by eventId and searches the generic pending critical-event ledger in current snapshots and available participant saves. Matching COMMITTED proof causes an idempotent local P+W atomic apply; explicit ABORTED proof discards the redo. Only the implicated P amount/item/resource is reserved while unresolved.
- D-070 recovery and ordinary D-039 recovery search all available eligible participant saves and valid current/.prev chains for matching critical-event outcome records. Merge permanent claims as a set: new co-op claims require claimantParticipantId/eventId, while approved legacy-import records retain provenance and no fabricated owner. Distinct valid claimant/event records for one claimId coexist. PREPARED alone is never proof. If no proof is available, do not apply the private redo or infer a committed W claim; carry the unresolved evidence into the new epoch and permit abandonment only through D-072's fenced, user-confirmed ABANDONED_UNPROVEN tombstone procedure.
- If every durable copy of a commit is destroyed/unavailable and no mirror saved it, the relay cannot reconstruct it. D-070 depends on at least one valid durable record surviving; do not promise protection against simultaneous destruction of every durable copy.

The private redo is a bounded in-flight record inside the full-snapshot save format, not an append-only journal. Reserve only the exact affected amount/item/resource, not an entire rupee/key/ammo field; unrelated personal changes may continue and must be preserved during finalization. If an affected field changes unexpectedly, fail closed and resolve the pending transaction before applying another mutation to that field.

### 5.2 Retry and ambiguous acknowledgement

- Retry the exact eventId, epoch, coordinatorTerm, tentative sequence, base/result digest, backupAssignmentGeneration, and descriptor. Never allocate a new identity because an acknowledgement was lost.
- The backup persists COMMITTED before acknowledging. An exact duplicate returns the same durable receipt and cannot apply the W effect twice.
- A missing `BACKUP_COMMITTED` ACK is **IN_DOUBT**, not abort. Query/retry the same eventId. Do not start a later critical event until the outcome is proven, the exact primary-durable candidate is rolled forward after D-072 fencing, or D-070 recovery fences the old epoch and resolves available evidence.
- An explicit durable `NOT_COMMITTED` result permits abort. A timeout, socket loss, or missing response is not an explicit abort.
- Stale acknowledgements from revoked assignment/connection generations cannot satisfy the current event.
- If no event is in an ambiguous commit state and the backup is unavailable, revoke it and continue under D-070 degraded mode while a replacement receives the latest snapshot.
- If origin PREPARED notice delivery is unknown, the origin retains its private record and retries/queries the same eventId. The primary may proceed only if it actually received and validated the prepare receipt.

### 5.3 Noncritical WorldState changes

Noncritical WorldState-only changes retain D-034's batching/flush rules:

- The primary coalesces eligible changes, assigns D-069 sequence values to accepted canonical snapshots, and publishes complete replacement snapshots in order.
- The backup applies snapshots in memory and durably flushes no later than 30 seconds and on D-034's earlier triggers: scene exit, explicit save, app backgrounding, or clean shutdown.
- Track applied and durable watermarks separately. A backup is not promotable until it has durably written/read-back verified the exact latest relay snapshot identity.
- When behind, the backup receives one latest complete snapshot; no event replay/tail is needed. Before a later critical event commits, primary and backup durable snapshots include prior accepted W-batchable state through the preceding D-069 sequence.

High-frequency player position/presence remains outside sessionSequence. Canonical area-clock updates remain in D-069 order, with coalescing cadence specified by RFC-002.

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
| Critical remote durability acknowledgement | 5-second soft deadline; exact retry at 5 seconds; exact retry/status query at 10 seconds; 15-second hard deadline for that acknowledgement stage | If backup commit status remains unknown at 15 seconds, mark the event IN_DOUBT and stop later critical commits. Do not abort or silently substitute a candidate. Under D-072, if the backup is unavailable and the primary already holds the exact durable prepared candidate, fence the old assignment and roll that same event forward in degraded mode; otherwise use exact outcome query or D-070 recovery. A confirmed NOT_COMMITTED result may be aborted explicitly. Unknown origin PREPARED delivery retains the private pending record; the primary may proceed only if it actually received and validated the notice. |
| Coordinator/backup application liveness | Relay sends one nonce-based PING every 10 seconds; require matching PONG from the game-thread packet processor; three consecutive unanswered challenges (30 seconds) marks the role unavailable | Fence the coordinator term or revoke the backup assignment. Coordinator loss invokes D-070 safe promotion/checkpoint recovery. Backup loss normally starts replacement/Reduced protection; an in-flight event may roll forward only from the exact durable primary candidate after D-072 assignment fencing, otherwise remain IN_DOUBT and recover before later critical commits. |
| Broken transport | TCP EOF, read error, failed/expired write, or send-queue overflow | Treat the connection as unavailable immediately; do not wait for application PING expiry. Fence the relevant connection generation/role before accepting a replacement. |
| Noncritical shared-state durability | D-034 maximum 30 seconds, with earlier flush triggers | Flush dirty canonical state and update durable watermark; if the backup cannot meet this bound, mark it ineligible and enter degraded mode. |
| Area occupancy grace | No value selected here | D-068 behavior is independent. Keep the duration/race policy open in RFC-002. |

#### Critical acknowledgement procedure

1. The 5-second clock starts when the complete request is handed to the transport writer, not while it merely waits in an application queue. The transport implementation must expose send failure/queue-age; the current Shipwright send API ignores the SDLNet send return and cannot yet provide this evidence.
2. At 5 seconds, resend the exact same idempotent request. At 10 seconds, resend/query the exact event identity and outcome. Do not change eventId, sessionEpoch, coordinatorTerm, tentative sequence, digest, payload, or assignment generation.
3. At 15 seconds without a conclusive durable acknowledgement, stop treating the role as healthy for this operation:
    - **Backup commit stage:** mark the event IN_DOUBT and pin its eventId, base/result identity, and old backup-assignment identity. Continue exact query/retry. If the backup returns a verified durable COMMITTED outcome, complete that same event. If it returns an explicit durable NOT_COMMITTED outcome, the primary durably records ABORTED and restores the prior canonical state. If the backup is unavailable but the primary's exact candidate is already durably prepared, D-072 permits fencing/revoking the backup assignment and rolling forward that same candidate in primary-only degraded mode. If neither a backup result nor the exact durable primary candidate proves a safe path, fence the old session epoch and invoke D-070 checkpoint/D-039 recovery. A late message from the revoked assignment is not a live ACK, though its independently verified durable record may be considered as evidence.
   - **Origin PREPARED delivery:** the origin retries the same notice and queries by eventId. At 15 seconds, mark delivery as unknown, keep the private PREPARED record, and do not apply the personal delta or report the reward as complete. The primary cannot commit a mixed event unless it actually received and validated the notice. If the primary did receive it, it may continue the normal shared commit while the origin is temporarily unaware; the origin later resolves the certificate on reconnect. Do not infer abort or clear the record from a missing reply alone. If a notice arrives after the epoch/term/connection is stale or the event was explicitly aborted, reject it with the matching durable outcome.
   - **Primary local durable write:** serialization, validation, atomic-write, flush, read-back, or digest failure is a direct commit failure, not a network timeout. Never bypass a failed primary write by relying on the backup alone.
4. The origin's finalization acknowledgement is cleanup/retention information only; it does not block publication after the shared event is committed. Retry/query it on reconnect under the existing eventId until the origin resolves its own private transaction.
5. A timeout never licenses duplicate application. The exact event outcome record and sequence/digest chain remain authoritative. Any role change is fenced before a late response can be accepted.

#### Application liveness procedure

- PING carries a unique nonce, campaign/session identity, sessionEpoch, role/term, connectionGeneration, and (for a backup) backupAssignmentGeneration. PONG echoes that identity and nonce; stale or duplicate responses do not reset the current timer.
- PONG must be generated only after the game's main-thread packet processor has handled the PING. An automatic socket-thread echo proves only that TCP is writable and would miss a stalled game thread. PONG may report the client's applied and durable sequence/digest watermarks for diagnostics and eligibility checks, but it never substitutes for a per-event durable acknowledgement or verified file write.
- A normal current-generation PONG resets the missed-challenge counter. After three consecutive missed 10-second challenges, the relay marks the role unavailable under the team control lock. For a failed primary, fence coordinatorTerm before promotion; for a failed backup, revoke backupAssignmentGeneration before replacement/degraded mode. Never infer promotion eligibility from liveness alone.
- A TCP failure may trigger the same role transition immediately. If the app is backgrounded/suspended and cannot process the game-thread challenge, it may lose its coordinator/backup role after the liveness threshold, but its D-068 area occupancy is not released by this timer. Reconnection uses a new connectionGeneration and the latest-full-snapshot resync barrier; the returning participant does not reclaim its old role automatically.
- The relay's existing 30-second outbound HEARTBEAT, 10-second socket write deadline, and five-minute room inactivity cleanup are not substitutes for this nonce/PONG protocol. The first is not an application acknowledgement, the second only bounds one relay socket write, and the third is room garbage collection.

#### Tuning and unresolved limits

The 5/10/15-second per-stage deadlines and 10/30-second liveness settings are proposed defaults, not proved platform limits. Snapshot catch-up/backup seeding has a separate progress-based transfer deadline; do not reuse the small critical-event acknowledgement deadline for a large snapshot. A client with a valid PONG but repeated storage failures is still an ineligible backup. Measure foreground, background, network-switch, weak-Wi-Fi, disk-pressure, and app-resume cases before freezing values. Retry intervals must never depend on client wall-clock time.




## 6. Backup replacement and degraded mode

### 6.1 Replacement while primary remains healthy

1. Revoke an unavailable backup and advance backupAssignmentGeneration. Keep D-068 area occupancy separate.
2. If a critical event has an ambiguous backup commit outcome, resolve it by exact query/retry, the D-072 exact-primary-candidate roll-forward after fencing, or D-070 recovery before starting a different critical event.
3. Select the next eligible candidate in deterministic order.
4. Send the candidate one complete current WorldState snapshot at the relay's latest watermark. The candidate validates, atomically applies only W/replication metadata, durably writes, reads back, and verifies the exact identity.
5. Install the candidate only if the current term, assignment generation, watermark, semanticDigest, and payload digest still match under the relay lock.
6. Only then resume protected primary+backup acknowledgement. If no candidate qualifies, remain in Reduced protection and continue D-034 primary-only durability without freezing ordinary gameplay.

### 6.2 Returning previous backup

A former backup receives the relay's latest complete canonical snapshot, preserves its own P/U/T, durably writes and verifies the exact state, and may be explicitly re-designated under a new backup assignment generation. It never reclaims its old role automatically. No event-tail replay is used.

## 7. Coordinator failover and fencing

Keep these identities distinct:

- sessionEpoch: live session incarnation; a fresh D-039 recovery starts a new value.
- sessionSequence: D-069 accepted canonical event order.
- coordinatorTerm: relay-issued fencing generation, incremented on every successful handoff.
- connectionGeneration: transport connection generation; increments on TCP reconnect.
- backup assignment generation: distinguishes current backup role from stale acknowledgements by a former backup.

### 7.1 Unexpected primary loss

1. A TCP failure is immediate; otherwise use §5.5's game-thread PING/PONG failure detector. Under one per-team lock, fence the old coordinatorTerm and stop accepting its publications.
2. Record relay latest accepted watermark H, semanticDigest, snapshot-payload digest, and complete latest canonical snapshot. The cache is volatile, not a durable checkpoint.
3. **Inspect the backup's durable event record before writing over its state.**
   - If the backup has a durable COMMITTED H+1 candidate that proves an exact chain from relay H in the same epoch (eventId, base digest, sequence, result/candidate digest, coordinator term, and backup-assignment identity all match), preserve that H+1 candidate. Do not overwrite it with relay H.
   - Otherwise, the designated backup or an eligible replacement receives the exact relay snapshot H, validates compatibility/schema/digests, preserves its own P/U/T, durably flushes it, reads it back, and verifies H/digest.
4. Only after the relevant exact proof is complete may the relay increment coordinatorTerm and install the candidate. A candidate proven at H republishes H under the new term before accepting H+1. A candidate proven at committed H+1 republishes that same H+1 event/snapshot under the new term before accepting H+2. Never regress a committed H+1 to H.
5. If the cached snapshot is absent/corrupt/incompatible, the accepted watermark is lost: do not promote or refill the old epoch from a primary/client save. Fence/close it, invoke D-070 checkpoint/D-039 recovery, and start a new epoch.
6. A former primary rejoining later is a follower, resolves local pending event IDs against the latest snapshot/outcome ledger, and preserves P/U/T. If its old pendingPrimaryCandidate survives restart, retain it as evidence only: it cannot resume under the fenced term, finalize, publish, or replay the candidate. A late old-primary/backup ACK cannot satisfy a revoked role generation; independently verified durable records may still be recovery evidence.

Do not appoint the room admin, newest timestamp/save revision, or arbitrary player. Do not promote legacy Team.state. The relay cache is a volatile handoff aid, not a database.

### 7.2 Graceful handoff

1. The old primary stops opening new sequenced changes and resolves in-flight critical events.
2. It establishes final watermark H and complete snapshot identity.
3. The candidate receives the relay's latest full snapshot, validates it, atomically applies W/replication metadata, and durably flushes/read-back verifies the exact H/digest.
4. Under the relay lock, compare old coordinator ID/term and H/digest, increment coordinatorTerm, and install the candidate.
5. Only after relay confirmation may the new primary publish H+1. The old primary becomes a follower.

### 7.3 No eligible replica

If no candidate can prove either (a) the relay's exact last-accepted H or (b) the narrowly permitted durable COMMITTED H+1 event whose full chain from H is verified under D-072 §13.6, do not perform same-epoch promotion. Do not overwrite a verified H+1 candidate with H. Start D-070's fallback: select the best common verified checkpoint if one exists; otherwise perform the full D-039 all-participant field-specific reconciliation. Resolve remaining mutable conflicts under D-060, preserve each participant's PlayerState/U/T, and start a new sessionEpoch.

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
4. **Primary disappears.** Fence the old coordinator term first. Show **Switching coordinator** and gate new canonical shared-world events during the promotion decision. If a candidate proves the relay's exact accepted watermark H and durably flushes it, promote it under a new term. A backup with an exact durable COMMITTED H+1 chain from H may instead be promoted at H+1 under D-072 §13.6; never overwrite that committed candidate with H. Resume with **Reduced protection** unless a second durable backup is already established. If neither proof is available, move to **Recovering shared world**; never continue with an unverified same-epoch writer.
5. **Recovery begins.** Keep shared gameplay/progression paused. Validate participant saves and their current/.prev chains; select a common two-device checkpoint when one exists; apply only verified mutable state through that checkpoint; and reconcile additional valid monotonic progress using D-039. If no common checkpoint exists, run the full D-039 field-specific merge over all eligible compatible participant WorldStates. Use D-060 only for remaining unresolved mutable WorldState field ties. Do not ask the room admin or any player to choose whose save wins.
6. **Recovery review and resume.** Present the existing D-023 meaningful-change summary, including any rollback of unverified mutable changes and any safe monotonic progress retained. Each participant independently accepts or declines. Acceptance updates only that participant's WorldState after preserving a recoverable previous WorldState; PlayerState and local U/T stay untouched. Declining leaves that participant's local save unchanged and they do not join the recovered session. Start a new sessionEpoch only after the recovery result and required participant confirmations are established. The new session is **Protected** only after a new durable backup is ready; otherwise it starts in **Reduced protection**.
7. **Returning old primary or backup.** Show the ordinary reconnect/resynchronization state. The former primary does not reclaim authority; a former backup does not regain its role. Apply the relay's latest complete canonical WorldState snapshot before gameplay resumes, preserving that returning participant's PlayerState and U/T.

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

A common verified checkpoint has the same semantic checkpoint identity `(campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)` stored by at least two distinct eligible participant devices for the same compatible campaign/epoch. Normally these are the primary and designated backup. Another participant mirror can serve as the second copy if it independently persisted that same semantic checkpoint identity. Each device separately validates its own exact snapshot-payload digest; those payload digests do not need to be byte-identical across devices and are not part of cross-device checkpoint equality.

A single internally valid save is a valid D-039 merge input, but is not by itself proof that the group shared/committed that mutable state. Never promote it to whole-session authority merely because it has the highest revision or newest timestamp.

### 8.3 Deterministic selection

1. Validate all available participant WorldState snapshots, current/.prev chains, and generic pending critical-event outcome records independently.
2. Group valid checkpoints by `(campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)` and distinct participant identity, with compatible campaign/schema/quest identities. Validate each local payload digest independently; do not require cross-device payload-digest equality.
3. Compare `sessionSequence` only within the same exact `sessionEpoch`. Select the greatest common sequence only within one epoch when a recovery procedure has established that epoch as the relevant lineage.
4. Sequences from different epochs are incomparable. Do not choose a global highest sequence/checkpoint across epochs; run D-039 field-specific reconciliation over all eligible compatible saves from those histories.
5. Before merging shared claim/progression fields, reconcile generic pending critical-event outcomes across all available saves. A category-B consumed-location claim must retain claimantParticipantId and eventId; never merge an anonymous consumed bit. Match each origin's local PREPARED record to a verified committed outcome where one exists. PREPARED alone is not proof.
6. Use the common checkpoint as the verified baseline for mutable W. Salvage additional valid monotonic progress only through D-039 field-specific rules, including only claims whose ownership/outcome identity validates.
7. If no two-device checkpoint exists, do not select one whole save. Run D-039 across all eligible compatible WorldStates and use D-060 only for unresolved mutable field ties. Collect unresolved critical-event evidence separately from every eligible current/.prev save and carry it across the new epoch. A PREPARED record without proof remains unresolved and may be explicitly abandoned only under D-072's fenced, user-confirmed tombstone procedure.

No mtime, newest-save rule, highest participant revision, room-admin preference, or whole-save winner is involved.

### 8.4 Retention and write format

- Continue D-034's full atomic snapshot plus verified .prev design; this RFC does not introduce an append-only event journal.
- Keep the current complete replica and one verified previous snapshot. Each carries checkpoint identity, semanticDigest, a local snapshot-payload digest, and the pending critical-event outcome ledger.
- Preserve pending outcome records across snapshot replacement until their terminal/finalization conditions are met. Permanent claimant/event identity remains in canonical W for the life of the claim.
- Relay latest snapshot is volatile catch-up assistance, not a durable checkpoint. Relay restart/room loss destroys it and requires D-039 recovery.

### 8.5 Proposed single-message full-snapshot replication and resynchronization

A resync carries one complete canonical WorldState snapshot, never PlayerState or local U/T. It includes campaign/session compatibility, sessionEpoch, sessionSequence, semanticDigest, D-059 provenance, active occupied-area clocks, permanent claim identities, and the pending critical-event outcome ledger. The recipient preserves its own PlayerState and U/T.

#### Snapshot envelope and validation

1. The primary captures an immutable complete snapshot on the game-thread sequencer at one D-069 sequence. The envelope binds campaignId, sessionEpoch, compatibility fingerprint, coordinatorTerm, sequence, base sequence/digest, semanticDigest, snapshot-payload digest, schema/mask versions, and applicable backup assignment generation.
2. The canonical payload is a versioned canonical UTF-8 representation. snapshotPayloadDigest covers exact payload bytes, including replication metadata and pending outcome receipts. The separate semanticDigest covers only the D-059 semantic WorldState projection.
3. Reject unsupported schema/mask/build/quest identity, malformed or duplicate fields, over-limit payloads, invalid claimant/event records, invalid pending-outcome records, and any payload/semantic digest mismatch.
4. Stage and validate the complete snapshot before visible mutation. Then atomically replace only WorldState/replication metadata on the game thread, preserving the recipient's PlayerState/U/T.
5. A snapshot older than the current applied sequence is stale. A same-sequence/different-digest snapshot fails closed. A newer complete snapshot may replace the current W even if intermediate snapshots were missed; it is a full replacement, not a delta.
6. Primary publications must chain from relay's exact current base sequence/digest and advance by one. Recipient mirrors do not need every intermediate snapshot if a newer complete snapshot arrives.

#### Provisional size and framing

Current world fixtures are approximately 3.5–5.8 KiB before final area clocks, semantic milestones, permanent claim identities, and pending-outcome metadata. This makes chunking premature, but is not the final maximum.

- **V1 proposal:** one application-level framed snapshot message with a provisional 1 MiB canonical-payload ceiling. Final JSON/framing overhead must remain comfortably below Anchor's audited 8 MiB inbound packet limit and bounded send queues.
- No chunk count, sliding window, per-chunk ACK, transfer tail, per-recipient tail buffer, or compression is proposed for v1.
- Before implementation, measure maximum payload using finalized schemas, all supported claims, maximum roster-sized pending outcomes, and worst-case provenance. If a valid snapshot exceeds the provisional cap, stop and review; do not truncate or add chunking without a new design review.
- Keep at most one in-flight latest-snapshot send per participant. Coalesce obsolete queued snapshots in favor of the newest complete state. Control, critical ACK, and liveness traffic have priority.
- A failed/oversized transfer leaves the recipient unsynchronized and ineligible for backup/promotion; never fall back to partial application.

#### Acknowledgement meanings

- **SNAPSHOT_RECEIVED(sequence, digest):** complete bytes received; payload digest/schema validation passed. Not proof of application or durability.
- **RESYNC_APPLIED(sequence, digest):** complete snapshot atomically applied in memory, preserving local P/U/T. Not proof of durable save and does not make the recipient a backup.
- **BACKUP_READY(sequence, semanticDigest, snapshotPayloadDigest, backupAssignmentGeneration):** exact snapshot durably written, platform flushes completed, file read back/parsed, and both identities verified. Only this permits backup installation.
- **RELAY_ACCEPTED(sequence, digest):** relay accepted the primary's next complete snapshot, replaced its volatile latest cache, and began fan-out. This is publication/ordering, not durability.

#### Resync and promotion without event tails

A reconnecting participant requests the relay's latest snapshot. If an already-active epoch's relay cache is absent or corrupt, treat the accepted watermark as lost: fence/close that epoch and run D-039 recovery in a new sessionEpoch. A healthy primary, backup, or client may not refill the blank cache from local state. A new sequence-0 baseline is published only after the new D-039 session has completed and been accepted.

For backup replacement or primary loss, the relay supplies its exact latest snapshot at H. The candidate durably verifies that state and sends BACKUP_READY; the relay installs/promotes only if epoch, term, H, semanticDigest, payload digest, and assignment generation still match under the team lock. No snapshot-plus-tail barrier exists.

The relay retains one latest complete canonical snapshot per team plus bounded control metadata. It stores no PlayerState, permanent campaign history, or durable database. The snapshot is lost on relay restart; D-070 fallback remains mandatory when it cannot prove current accepted state.

#### Transport requirements after D-071 review

The previous draft overstated manual SDLNet send-all as an established prerequisite. Claude reports SDL_net 2.2.0 and 2.4.0 loop internally until requested bytes are sent or an error occurs; the Windows copy remains unchecked. Verify exact platform dependency versions before specifying a manual send-all loop.

The actual requirements remain: inspect/handle send return and errors; avoid unbounded blocking; bound queues and queue age; coalesce obsolete snapshots; preserve frame boundaries; tag queued messages with connection/epoch/term generations; and never treat a successful socket write as a durable acknowledgement.

## 9. Minimal relay control plane

The relay stores only volatile per-team control metadata and one bounded latest canonical WorldState snapshot:

- campaign/session compatibility identity and sessionEpoch;
- sessionCoordinatorId, backupParticipantId, coordinatorTerm, backup assignment generation;
- last accepted sessionSequence and semanticDigest;
- exact snapshot-payload digest and the complete latest canonical WorldState snapshot;
- in-flight critical-event identity, backup commit acknowledgement/publication state, and bounded per-origin pending-outcome metadata;
- per-client connectionGeneration, applied/durable watermarks, resync status, and bounded send-queue state.

It must not store PlayerState, inventory, personal reward values, local U/T, permanent campaign history, or a durable campaign database. Participant saves remain the durable source; the relay's latest snapshot is volatile and disappears on restart/room loss.

Required enforcement:

- derive sender participant ID from the accepted server-side TCP Client and team membership, never trust a packet's clientId for authority;
- accept canonical snapshot publications only from the current primary and exact coordinatorTerm;
- accept backup commit/readiness ACKs only from the designated backup and current assignment generation;
- verify epoch, base sequence/digest, next sequence, semanticDigest, payload digest, and duplicate event identity;
- atomically replace latest snapshot and accepted watermark under the per-team lock before fan-out;
- treat exact duplicate publication as idempotent; reject same-sequence/different-payload and stale term/generation messages;
- coalesce superseded queued snapshots and send newest full state to reconnecting/slow participants;
- on primary loss, fence old term first; promote only after a candidate durably verifies exact relay latest snapshot. If cache is absent/unverifiable, invoke D-070 fallback.

The wire packet names remain conceptual. Current Anchor does not implement these operations.

## 10. Required deterministic crash-state simulator and acceptance tests

This is a **design specification for a future host-only deterministic simulator**, not simulator code and not authorization to implement the protocol. The simulator models durable writes, message delivery, ACK loss, crashes, relay restart, and recovery independently. It enumerates every durable-write and message boundary rather than testing only happy paths.

### 10.1 Abstract actors and stores

- **Origin O:** prior PlayerState/WorldState, private PREPARED redo record, and local resolved-event marker. The private delta is never visible to Primary, Backup, Relay, or mirrors.
- **Primary P:** prior canonical WorldState, the durable primary-local `replication.pendingPrimaryCandidate` slot (including exact candidate payload/staging identity), generic pending critical-event outcomes, and committed snapshot.
- **Backup B:** canonical replica plus PREPARED/COMMITTED generic critical-event outcome state. COMMITTED exists only after durable write, flush, read-back, and digest verification; a durable H+1 candidate may be one event ahead of relay H.
- **Relay R:** volatile sessionEpoch/term, accepted H/semanticDigest/payloadDigest, and one latest complete snapshot. Relay restart clears R.
- **Mirrors M:** each participant's last durably saved full W snapshot and generic pending-critical-event ledger. Mirrors do not join the protected commit quorum and never receive another participant's private P redo.

The simulator must distinguish volatile and durable state. Crash discards volatile state but retains successfully completed durable writes. Failed/torn writes recover only from the last valid current/.prev chain. Delivery, loss, duplication, delay, and reordering must be independently injectable.

### 10.2 Safety invariants

1. A mixed event cannot commit without origin PREPARED, primary durable candidate, and backup verified durable COMMITTED (or the explicitly marked D-034 primary-only degraded path).
2. No critical shared effect is published before required durability.
3. PREPARED alone never proves commitment or grants a personal reward/key delta.
4. Every new co-op globally consumed claim carries claimantParticipantId + eventId. An approved legacy-import seed is explicitly tagged and carries neither; a bare anonymous consumed bit cannot survive co-op recovery. Distinct claimant/event records for one claimId coexist and D-039 unions them, deduplicating exact identities only.
5. Origin P delta is applied at most once and only with matching commit proof; P and that origin's W mirror update in one local atomic save.
6. An ACK timeout alone is UNKNOWN/IN_DOUBT, never ABORTED. The only in-flight backup-loss exception is D-072 roll-forward of the exact already-durable primary candidate after revoking/fencing the old backup assignment. Fencing precedes primary-only finalization; if the primary crashes in that window, only an exact durable backup COMMITTED record can prove the event. Otherwise recover using D-070 without inventing an outcome.
7. The same eventId/descriptor resolves to the same outcome/sequence. Changed descriptor, old term/generation, or stale sequence fails closed.
8. Relay accepts only the next primary sequence; recipients may apply a newer full snapshot after missing intermediate snapshots.
9. A backup is promotable only after exact durable proof: either it matches relay H, or it holds the specifically permitted committed H+1 chained from relay H. A revoked backup may still supply that exact durable COMMITTED event record if its captured event/term/assignment identity and full chain match; revocation removes old-role authority, not the value of verified durable evidence. Validate each local payload digest independently; cross-device promotion identity is semantic checkpoint/event identity, not payload-digest byte equality.
10. Loss/corruption of an active relay latest-snapshot cache loses the accepted watermark. Fence/close the old epoch and require D-039 in a new sessionEpoch; no primary, backup, or client may refill the blank active cache from local state.
11. Every unresolved critical event (W-only or mixed) remains in the generic outcome ledger and carries through ordinary D-039. Mixed P+W outcomes remain until origin finalization or explicit D-072 abandonment. Tombstones use per-origin monotonic event sequences, contiguous terminal watermarks, and a bounded out-of-order set; no tombstone is silently expired, and stale evidence below a verified watermark never auto-replays. Permanent claim identities remain after temporary outcome compaction.
12. No path copies another participant's PlayerState or U/T.
13. A former primary whose term was fenced treats a recovered pendingPrimaryCandidate as evidence only. It cannot resume the old role, finalize, publish, or replay it.
14. A mixed rupee-credit redo uses the fixed capped appliedAmount recorded at PREPARED time. Replay is idempotent and other credits cannot consume the reserved wallet headroom.

### 10.3 Crash/fault matrix

| Case | Injected boundary/fault | Required result |
|---|---|---|
| O1 | Origin crashes before PREPARED completes | No mixed shared commit; no P delta. |
| O2 | PREPARED succeeds but notice/receipt is lost | Origin keeps record and retries same eventId; primary proceeds only if it received a valid prepare. |
| P1 | Primary candidate write fails/torns | No backup commit or publication; recover prior valid primary save. |
| P2 | Primary crashes after candidate write but before backup receives it | No COMMITTED outcome; event remains uncommitted/unknown until resolved. |
| B1 | Backup rejects candidate/base digest | No commit; primary cannot publish. |
| B2 | Backup COMMITTED write fails/torns before durable verification | No BACKUP_COMMITTED ACK; no publication; exact retry is safe. |
| B3 | Backup COMMITTED succeeds, ACK is lost | Query/retry returns same outcome; no new ID/sequence or double-apply. |
| B4 | Primary crashes after backup COMMITTED but before primary finalization | Backup can prove exact H+1 event and publish after safe promotion. |
| B5 | Backup becomes unavailable after COMMITTED write but before ACK arrives | If primary has the exact durable candidate, revoke/fence backup assignment and roll forward that same event in degraded mode; otherwise remain IN_DOUBT and use exact evidence/D-070 recovery. A late old-generation ACK is not a live backup ACK. |
| P3 | Primary finalization write fails after backup COMMITTED | Primary does not publish; backup retains outcome and may promote. |
| R1 | Relay rejects publication before accepting it | Primary retries identical full snapshot; no duplicate event. |
| R2 | Relay accepts snapshot, then primary crashes before all clients receive it | Backup/relay latest snapshot allow exact resync; no partial apply. |
| R3 | Relay accepts duplicate exact snapshot | Idempotent response. |
| R4 | Same sequence/different digest or stale term arrives | Reject/fail closed. |
| O3 | Origin misses broadcast and restarts with PREPARED present | Match COMMITTED outcome in current snapshot/available saves; atomically apply P+W once. |
| O4 | Origin crashes during local finalization | Recovery yields prior+PREPARED or complete P+W, never partial P-only/W-only. |
| O5 | Origin finalizes but ACK is lost | Duplicate certificate is a no-op; ledger retained until safe compaction. |
| M1 | Mirror durably saved committed snapshot/outcome; primary+backup later unavailable | D-039 pre-pass recovers canonical claim/outcome evidence. The origin later matches its own private PREPARED record and atomically finalizes P+W; the mirror never contains the private redo. |
| M2 | No available save has matching commit proof | PREPARED alone is not progress; do not infer a personal reward or new co-op claim. Carry unresolved evidence; abandonment is permitted only through the D-072 participant-confirmed tombstone procedure. |
| M3 | Category-B pickup is in a mirror | Merge preserves claimantParticipantId/eventId; only claimant's device finalizes P reward. |
| M4 | Key spend opens shared door and origin is not primary | Shared door outcome and private key redo bind to same eventId; no key loss/duplicate spend. |
| M5 | Split groups contain distinct committed claim records for the same claimId, including legacy-import plus co-op-event evidence | Preserve all claimant/event identities and legacy provenance; D-039 unions the set and deduplicates exact identities only; personal rewards remain with their origin participants. |

| P4 | Primary crashes/torn-writes while writing `pendingPrimaryCandidate` | Recover only the last verified primary snapshot; no backup commit/publication unless the complete candidate identity and payload verify. |
| W1 | W-only critical event has no origin PREPARED record | Primary and backup persist it in `pendingCriticalEvents`; no mixed P redo is fabricated. |
| M6 | Split groups contain exact duplicate plus distinct claimant records for one location | D-039 set-unions by exact `(claimId, claimantParticipantId, eventId)`; keep distinct records and legacy-import provenance; location remains consumed. |
| M7 | Unresolved W-only or mixed event exists when ordinary D-039 starts a later session | Union/deduplicate the generic ledger from eligible current/.prev saves; preserve original source epoch/sequence; carry it into new session metadata, separate from semantic W merge. |
| M8 | PREPARED event remains unprovable after all available evidence is inspected | Fence old epoch; explicit participant abandonment writes `ABANDONED_UNPROVEN`; reserve only implicated resource and carry tombstone into later D-039 sessions; late stale evidence cannot auto-replay. |
| B6 | Backup has durable COMMITTED H+1 while relay remains at H and primary fails | Verify exact same-epoch event/base/result/sequence/term/assignment chain; fence old primary; promote and republish the identical H+1 state under new term, never overwrite it with H. |
| F5 | Active relay latest-snapshot cache is missing/corrupt while primary remains healthy | Treat accepted watermark as lost; fence/close epoch and run D-039 in a new epoch; primary may not refill cache. |
| C3 | Two valid histories have different sessionEpoch values and overlapping/high sequence numbers | Treat sequences as incomparable; D-039 reconciles all eligible compatible saves, never choose globally highest sequence. |
| C4 | Two devices store same semantic checkpoint identity with distinct local payload digests | Accept as common semantic checkpoint only after each local payload independently verifies; do not require payload-digest equality. |
| C5 | Permanent `world.claims` claimant/event identity changes while all other projected fields remain constant | Semantic digest changes; operational pending-ledger changes alone do not change semanticDigest but do change exact payload digest. |
| D1 | No backup installed before new event | Primary-only D-034 write is marked degraded; do not claim two-device protection. |
| D2 | Backup disappears during event with unknown commit ACK | If primary has a durable verified candidate, fence the old backup-assignment generation and roll forward that exact event in primary-only degraded mode; otherwise remain IN_DOUBT and recover without inventing an outcome. |
| F1 | Primary fails while backup matches relay H | Fence old term, verify exact durable H, promote, republish H under new term, then accept H+1. |
| F2 | Backup behind but relay has complete latest snapshot | Candidate persists exact cached snapshot H; promote only after BACKUP_READY for H. If it instead has valid committed H+1 proof, use B6 and do not overwrite it. |
| F3 | Primary fails and relay has no valid latest snapshot | No same-epoch promotion; D-070 checkpoint/D-039 recovery and new epoch. |
| F4 | Relay restarts while clients hold old snapshots | Fence/close old epoch; do not reconstruct/refill the watermark from primary or clients; perform D-039 recovery in a new epoch. |
| S1 | Client misses several snapshots | Apply newest valid full snapshot; no event replay required. |
| S2 | Snapshots arrive out of order | Ignore older; reject same-sequence/different-digest; preserve P/U/T. |
| S3 | Snapshot oversized or digest/schema invalid | Reject whole snapshot; recipient remains unsynchronized/ineligible. |
| S4 | Slow recipient has obsolete snapshots queued | Coalesce stale snapshots; bound queues; preserve control/critical/liveness traffic. |
| C1 | W-batchable clocks/mechanisms precede a critical event | D-069 order preserved; critical snapshot includes all prior accepted W through preceding sequence. |
| C2 | Backup applied but has not durably flushed latest noncritical snapshot | Backup is not promotable until durable watermark/digests match relay latest. |
| X1 | Old primary/backup reconnects with stale term/generation | Fence stale role; full latest-snapshot resync; preserve P/U/T. |
| X2 | Reuse eventId with changed descriptor/origin/epoch | Reject; no application or new sequence. |
| X3 | U/T or unclassified raw flags appear in a candidate snapshot | Reject unauthorized projection; U/T remain local. |
| X4 | Save-copy is requested while a local PREPARED transaction is unresolved | Refuse the copy until the outcome is finalized or explicitly abandoned. After terminal resolution, A4 may create a new participant identity without reassigning permanent claim ownership or dropping tombstone history. |

| B7 | Backup assignment is revoked, but the backup has a fully verified COMMITTED record for the exact in-flight event | After fencing the old primary, permit promotion only if eventId, source epoch/sequence, descriptor/base/result digests, captured term/assignment generation, and the complete H-to-H+1 chain match. The old assignment cannot ACK or act; install under a new term. |
| B8 | A revoked backup presents a stale H snapshot, PREPARED-only candidate, or a COMMITTED record with any identity/digest mismatch | Reject promotion; do not treat the old role as active; use D-070 recovery. |
| P5 | Primary crashes after fencing the backup but before primary-only finalization is durable | If the backup holds the exact durable COMMITTED record, use it as proof and promote under a new term. Otherwise the candidate remains IN_DOUBT; inspect all evidence and permit explicit abandonment only under D-072. |
| P6 | A fenced former primary restarts with pendingPrimaryCandidate from its old term | Retain it as evidence only. It cannot resume, finalize, publish, or replay the candidate. Current-term recovery resolves it. |
| T1 | Origin terminal events form a contiguous prefix including an ABANDONED_UNPROVEN event | Advance terminalThroughOriginEventSequence only through the fully terminal prefix; old events at/below the watermark cannot auto-replay. |
| T2 | An unresolved sequence blocks watermark advancement while the out-of-order terminal/tombstone set reaches its cap | Keep all records; block new critical-event preparation for that origin until safe compaction or resolution. Never discard a tombstone to stay under the cap. |
| O6 | Rupee credit is PREPARED near wallet capacity; spends/credits and duplicate finalization occur before replay | Use the fixed capped appliedAmount from PREPARED; reserve its headroom; result is independent of replay order and applies at most once. |
| C6 | Two epoch histories disagree on a mutable field such as Water Temple water level or age | Do not infer recency from epoch/sequence/timestamps; resolve through the existing D-039 conflict flow and D-060 admin tie-break. |

### 10.4 Required simulator output

For every run, record durable contents of O/P/B/R/M, active roles, accepted sequence/digests, event outcome, and permitted player-facing status. Emit a minimal counterexample trace for any invariant violation. Test each crash point after every durable write and before/after every protocol send/ACK, then combine critical pairs such as lost ACK + primary crash, backup crash + relay restart, and origin loss + recovery.

A successful simulator run does not prove filesystem power-loss durability, gameplay hook correctness, platform lifecycle behavior, or cross-platform networking. Those require separate tests.


## 11. Remaining technical design questions after D-072

The owner-level choices raised by Claude R2 are resolved in D-072. The remaining work is technical or evidence-dependent:

1. Finalize A9's exact serialized shapes, WorldState/PlayerState/replication schema versions, compatibility fingerprint, field bounds, and migration/copy behavior.
2. Complete the stable `claimId` catalogue and identify which legacy consumed bits can be converted to explicit `legacy-import` seeds without guessing.
3. Specify event-specific consequences for abandoning an unprovable mixed event, particularly small-key debit/refund and cases where the shared-world effect may already exist. D-072 does not approve a generic automatic debit/refund or rollback.
4. Prove the primary-local prepared candidate write/recovery path and generic `pendingCriticalEvents` lifecycle, including W-only events, all origin roles, outcome compaction, and cross-session D-039 carry-over.
5. Complete the exact JCS semantic projection/golden fixtures and select/audit a common SHA-256 provider. `world.claims` is required in the projection; operational ledgers and publication metadata remain excluded.
6. Measure finalized worst-case canonical snapshots against the provisional 1 MiB cap and enforce bounded roster, ledger, and control/send-queue sizes. The current approximately 65 KB estimate is not a measured maximum.
7. Prove file and directory flush semantics, current/.prev recovery, and cross-platform durability on supported desktop and iOS targets.
8. Resolve the remaining initial coordinator/backup-candidate technical details, exact D-070 fencing/assignment-generation state machine, and conditional liveness assumptions.
9. Complete D-068 reconnect grace-period duration/races and RFC-002 scene/room/alternate-header area-clock mapping and cadence.
10. Choose production relay hosting and maximum roster/resource limits. Self-hosting is approved for local development/testing; no paid always-on service is required.
11. Reconcile one common desktop/iOS Shipwright source line, complete physical iOS lifecycle/reconnect tests, and rewrite/test current Anchor transport, queue, and authorization behavior.
12. Keep shared-boss synchronization as a separate later design/feasibility task; this RFC does not change D-020.

The deterministic simulator in §10 and §13 is the next candidate validation task, but it requires separate explicit authorization and does not itself prove filesystem durability, gameplay-hook correctness, platform lifecycle, or real networking.

## 12. D-072 owner decision register — resolved dispositions

| Area | Owner disposition | Current RFC treatment |
|---|---|---|
| Duplicate claimants / legacy import | Preserve every distinct claimant/event record; union exact claim identities; retain legacy-import provenance. | Required by §§3.1–3.2, 8.3, 10.3 and 13.1. |
| Unprovable PREPARED outcomes | Permit participant-selected abandonment only after fencing/evidence review; persist `ABANDONED_UNPROVEN`; reserve only the implicated resource. | Required by §§13.3–13.4; no generic key debit/refund rule. |
| Backup disappears mid-event | Roll forward the identical primary-durable candidate in degraded mode only after fencing the backup assignment; a late stale ACK cannot become a live-role ACK. | Required by §§5.1–5.2 and 13.5. |
| Backup holds committed H+1 | Promote the exact durable H+1 only when its full chain from relay H is proved; do not overwrite it with H. | Required by §§7.1 and 13.6. |
| Cross-session event evidence | Carry unresolved operational event records through ordinary D-039, separate from semantic W merge and private P data. | Required by §§3.2, 5.1, 8.3–8.4 and 13.3. |
| Checkpoint/epoch identity | Sequence comparison is epoch-local; common semantic identity excludes cross-device payload-digest equality. | Required by §§3.1, 8.2–8.3 and 13.7. |
| Relay cache loss | Missing/corrupt active cache closes the epoch; no primary/client refill; new D-039 epoch. | Required by §§8.5 and 13.8 and aligned with RFC-002. |
| Category-B ordinary pickups | Rupees/ammo/refills remain critical pending gameplay spike evidence. | D-031/D-034 unchanged. |
| First development-playable milestone | Fixed primary is permitted; primary loss gates shared play for D-070 recovery. Automatic failover remains a later target. | Scope restriction, not removal of D-070 complete-design goal. |
| Relay hosting | Self-hosted fork is approved for local development/test; production remains open. | No paid always-on service requirement. |
| Zero-loss boundary | Conditional on at least one valid durable copy surviving. | Protected primary+backup; degraded primary-only; all-copy destruction is outside the guarantee. |
| Payload size | Approximately 65 KB estimate is provisional; 1 MiB remains a ceiling proposal pending measurement. | Benchmark finalized worst-case fixtures before implementation. |

D-020 shared-boss requirements remain unchanged. Deferring shared-boss implementation is sequencing, not removal of the feature.

## 13. D-072 owner-approved R2 reconciliation — 2026-12-15

This section records the owner's disposition of Claude's second independent feasibility review. It is normative for this draft and **supersedes any contradictory earlier wording** in §§3.1–3.3, 5.1–5.5, 7.1, 8.2–8.5, 10–12. It does not turn this RFC into implemented or fully implementation-ready code/protocol. D-034, D-039, D-059, D-060, D-069, and D-070 remain in force except for the narrow D-072 in-flight backup-loss rule below.

### 13.1 Claim registry is a set of claimant/event identities

The permanent `world.claims` model is not one exclusive record per `claimId`. It is a set of distinct records for a location:

- Exact identity: `(claimId, claimantParticipantId, eventId)`.
- D-039 unions claim sets and deduplicates exact identities only. Distinct claimant/event records for one location coexist and do not block reconciliation.
- The consumed-location result is monotonic: any valid co-op claimant record or approved legacy-import seed keeps the location consumed.
- A legacy-import seed remains explicit provenance with no fabricated claimant or event ID. A co-op claim may be added alongside it; preserve the legacy evidence.
- Personal rewards remain local to the PlayerState of the event's claimant. Never copy a reward or private delta to another participant, and do not use D-060 to choose a claimant.

This rule resolves the former §3.2 and §8.3 language that treated two event identities for one claim ID as a D-039 blocker.

### 13.2 Durable primary candidate and generic critical-event outcome ledger

A9's schema direction is owner-approved by D-072, with these required additions:

1. `replication.pendingPrimaryCandidate` is a primary-local durable slot for the single in-flight canonical candidate. It stores the immutable event identity, source epoch/sequence, coordinator term and backup-assignment generation, event descriptor digest, base semantic digest, result semantic digest, and either the complete candidate WorldState or an exact bounded durable staging representation from which that same candidate can be reconstructed and verified. It is not copied as a primary-only role record to mirrors.
2. `replication.pendingCriticalEvents` is the replicated operational outcome ledger for every unresolved critical shared event, including WorldState-only and mixed PlayerState/WorldState events. It includes enough stable identity and verified commit/abort status to resolve retries and recovery: event ID, origin participant, source epoch/sequence, coordinator term/assignment identity, descriptor digest, base/result semantic digests, primary/backup durable status, and terminal/pending outcome.
3. `pendingMixedOutcomes` may remain as a subset/view for mixed events, but it is not the only ledger and may not omit WorldState-only critical outcomes.
4. The origin's private PREPARED record contains its private PlayerState redo and remains local. No private PlayerState value/delta appears in WorldState, the candidate snapshot, or the replicated outcome ledger.
5. Operational outcomes are excluded from the D-059 semantic WorldState digest. Permanent claim identities are semantic and are included.

Only one unresolved critical event per origin is allowed at a time, consistent with §3.2. The canonical sequencer serializes event commit order. Exact record encoding, schema version numbers, compatibility fingerprint changes, bounded descriptor/redo allow-lists, and migrations remain to be finalized in A9 before implementation.

### 13.3 D-039 carries unresolved operational outcomes across sessions

Ordinary D-039 start/recovery, not just special D-070 failover recovery, must collect operational event evidence from every eligible compatible participant's valid current and `.prev` save.

- Union and deduplicate records by stable event identity; preserve source epoch, source sequence, event ID, descriptor/base/result digests, and status.
- Carry unresolved records forward as operational recovery evidence until the origin durably finalizes or explicitly abandons the event. Do not rewrite the source identity to the new epoch.
- This ledger union is separate from semantic WorldState merge and does not become campaign progress or coordinator authority.
- Keep the private PlayerState redo private to the origin. A proven COMMITTED receipt enables that origin to atomically apply its local PlayerState delta and WorldState mirror; a PREPARED record alone never proves commit.

### 13.4 Explicit abandonment, bounded tombstones, and conditional liveness

A PREPARED record that remains unprovable after D-070/D-039 recovery may be explicitly abandoned by the affected participant, but not silently timed out:

1. Fence the old session/term and inspect all available evidence across origin, primary, backup, mirrors, and valid current/.prev chains.
2. Present a user-visible explanation of the unresolved event and consequences. Require explicit participant choice to abandon.
3. Persist a terminal ABANDONED_UNPROVEN record keyed by the original event identity, source epoch/sequence, and the origin's monotonic originEventSequence. Carry the replay-protection state across later sessions.
4. Each origin event receives a durable originEventSequence scoped to (campaignId, originParticipantId); it is allocated atomically with the origin PREPARED record and never reset across session epochs.
5. Persist terminalThroughOriginEventSequence per origin. Advance it only over a contiguous prefix in which every allocated event sequence is terminal (committed, explicitly aborted, or explicitly abandoned). Never advance across an unresolved event or a gap.
6. Retain out-of-order terminal/abandonment records above the watermark, including event identity and terminal outcome. The provisional cap is 256 records per origin/campaign. If a hole prevents safe compaction at the cap, block that origin from preparing new critical events until the prefix advances or the unresolved event is resolved. Never silently delete or expire a tombstone.
7. D-039 unions watermarks and terminal records but must check for any pending evidence at or below a reported watermark. A conflict is surfaced for explicit reconciliation; a higher watermark must not silently hide an unresolved record. Any late event at or below a verified watermark is stale and must never auto-replay. Newly discovered contradictory evidence requires explicit reconciliation.
8. Reserve only the exact resource/amount implicated by the pending event, not the entire inventory or numeric field. Do not infer generic key debit/refund behavior or reverse a shared-world effect; event-specific policy is required.

The liveness property is conditional on eventual evidence/device/network recovery or explicit participant abandonment. If neither occurs, the system may retain a scoped unresolved reservation rather than invent an outcome. Safety takes precedence over unconditional liveness. The 256-record bound is provisional and must be included in worst-case snapshot sizing and simulator tests.

### 13.5 In-flight backup loss: exact primary roll-forward and fencing order

The existing normal rule remains: before a critical event begins, use primary plus a fully caught-up designated backup; if none is eligible, enter visibly degraded primary-only mode rather than waiting indefinitely.

For a backup that becomes unavailable **after** an event has begun, the primary may roll the same event forward in primary-only degraded mode only if its immutable candidate is already durably prepared and verified on the primary. The relay must revoke/fence the old backup-assignment generation **before** primary-only finalization. The primary then commits and publishes exactly the same event ID, sequence, descriptor, base digest, candidate snapshot, and result digest. It cannot substitute a new event or a different candidate. Do not move the fence after the finalization write.

An acknowledgement arriving later from the revoked backup assignment is not a live backup-role acknowledgement. However, revocation does not erase a durable COMMITTED record written and read-back-verified under that assignment before revocation. That exact record may be used as evidence or as a candidate for promotion under §13.6, but only if every event/epoch/sequence/descriptor/base/result/term/captured-assignment identity and chain check matches. It cannot change the selected event, authorize a different candidate, or restore the old role.

If the primary crashes after fencing the backup but before its own finalization write is durable, the primary's prepared candidate alone is not commit proof. A matching durable backup COMMITTED record for that exact event can prove the event and permit safe promotion after the old primary is fenced. If no such record or other valid commit proof exists, the event remains IN_DOUBT; perform the exhaustive evidence pass and permit explicit participant abandonment only under §13.4. Do not weaken fencing order to remove this crash window.

### 13.6 Backup committed at H+1 while relay still accepts H, including a revoked assignment

A backup may be promoted one canonical event ahead of the relay only when its durable COMMITTED record proves the exact H-to-H+1 chain in the same session epoch: event ID, source/base semantic digest, sequence, candidate/result semantic digest, coordinator term, and the backup-assignment generation captured for that event must all match.

The backup's assignment may have been revoked after that durable COMMITTED write (for example, because its acknowledgement was delayed and the primary entered the exact-candidate degraded path). In that case, the old assignment is still invalid for live ACKs or new events, but the already-verified COMMITTED record remains valid evidence for this one exact event. After fencing the former primary and old coordinator term, promote that exact H+1 state under a new term, then republish it before accepting H+2. Do not overwrite the backup's committed H+1 with relay H.

A stale H-only snapshot, PREPARED-only candidate, mismatched event/identity/digest, or missing durable read-back proof is not promotable. Any mismatch or missing proof falls back to D-070's verified-checkpoint/D-039 recovery; no best-effort merge may masquerade as exact promotion.

### 13.7 Epoch-local ordering and common checkpoint identity

- Compare `sessionSequence` only inside the same exact `sessionEpoch`. Sequences from separate epochs are incomparable, including concurrent branches that happen to have similar numeric values. D-039 merges all eligible compatible participant inputs across such histories.
- Common checkpoint identity is `(campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)`. Require independent durable copies of the same semantic checkpoint identity; do not require byte-identical snapshot-payload hashes across devices.
- A snapshot-payload digest remains a local integrity/transport check for that exact serialized payload and is not a cross-device semantic equality key.
- `semanticProjectionV1` must include permanent `world.claims` claimant/event identities. They affect shared campaign meaning and must change the semantic digest.
- Cross-epoch sequence values do not establish recency for mutable fields such as water level or age. If those fields remain unresolved after D-039's field-specific merge/agreement flow, use the existing D-060 Anchor-admin tie-break. This chooses a conflict value; it does not claim that the selected value is newer.

### 13.8 Relay cache loss is a new-epoch recovery condition

For an already active session epoch, a missing or corrupt relay latest-snapshot cache means the relay's accepted watermark is unknown. Fence/close the old epoch and run D-039 recovery in a new epoch. A healthy primary, backup, or mirror may not repopulate a blank relay cache from its own state. This aligns with RFC-002 Step 3 and overrides the earlier §8.5 permission for a healthy primary to capture a replacement snapshot after active-cache loss. A sequence-0 baseline is allowed only after a new D-039 session has been completed and accepted.

### 13.9 Required simulator additions and liveness checks

Add simulator scenarios for all of the following, in addition to the crash boundaries already in §10:

- Two split-group claimants for the same location; exact duplicate replay; legacy-import seed plus co-op claim; D-039 set union.
- PREPARED event without proof; exhaustive available-evidence pass; explicit abandonment; tombstone surviving new-epoch D-039; late/contradictory evidence; only the implicated resource is reserved.
- Backup loss after primary prepare; assignment-generation fencing; primary exact-candidate roll-forward; old backup's late acknowledgement.
- Durable backup H+1 while relay remains at H; exact proof validation; promotion and republish without regressing to H.
- W-only critical event and mixed event both represented in `pendingCriticalEvents`; primary prepared-candidate durability; all origin roles.
- Unresolved event carried through ordinary D-039; source epoch/sequence preserved; private PlayerState redo never copied.
- Incomparable cross-epoch sequence values; common checkpoint identity with different local payload digests but the same semantic identity; `world.claims` changes semantic digest; relay active-cache loss cannot be refilled from a healthy primary.
- Crash, torn-write, dropped/late/duplicated/reordered message, stale term, and stale assignment-generation injection at every new transition.
- A role-revoked backup with the exact durable COMMITTED record for the selected event remains eligible for that exact promotion after the former primary is fenced; stale ACKs cannot act as live role acknowledgements; mismatched/stale H records are rejected.
- Crash after backup-assignment fencing but before primary finalization: matching durable backup COMMITTED proof permits exact promotion; otherwise the event remains IN_DOUBT and cannot be synthesized as committed or aborted.
- Restart of a fenced former primary with pendingPrimaryCandidate: candidate is evidence only and cannot resume/finalize/publish/replay under the old term.
- Tombstone compaction: contiguous terminal prefix advances the per-origin watermark; unresolved holes prevent advancement; the 256-record out-of-order cap causes backpressure rather than deletion; stale events at/below the watermark never auto-replay; contradictory evidence requires explicit reconciliation.
- Rupee redo near wallet capacity: prepared-time appliedAmount, reserved headroom, interleaved spend/credit, duplicate replay, and full-wallet zero-credit case all produce deterministic capped results.
- Cross-epoch water-level/age conflicts remain incomparable by sequence and use the D-060 tie-break; no recency is inferred.

The simulator must check both safety invariants and conditional liveness assumptions. It may not manufacture a commit/abort, personal reward, or claim owner to make a test pass.

### 13.10 Resolved owner choices and remaining limits

D-072 resolves the owner choices formerly left open in §§11–12:

- Category-B ordinary rupee/ammo/refill outcomes remain critical; no durability weakening is approved.
- A fixed-primary first development-playable prototype may omit automatic failover; primary loss gates shared play pending D-070 recovery. Automatic failover remains a later complete-design target.
- Self-hosted Anchor is approved for local development/testing; production relay hosting remains open, with no paid always-on service requirement.
- The zero-loss promise is conditional on at least one valid durable copy surviving. Protected mode expects primary and backup; degraded mode has only primary.
- The approximate 65 KB full-snapshot estimate is below the proposed 1 MiB cap but is not measured. Benchmark finalized worst-case fixtures before protocol implementation.

The Claude R2 and R3 reports did not repeat the round-1 source audit. Their source-related findings retain the evidence and moving-branch caveats documented in the review packet; reverify live pins and obtain a common desktop/iOS source line before cross-platform implementation.

The owner-approved D-073 Round 3 dispositions are recorded below. The host-only simulator plan is owner-approved as the next task but is not started by this documentation update. TASK-004 Checkpoints 5/6, gameplay-hook spikes, protocol/relay work, builds, and platform tests remain separate stages.


### 13.11 D-073 owner-approved R3 reconciliation — 2026-12-15

This subsection records the owner's decisions after Claude's third feasibility review. It is normative for this draft and supersedes conflicting suggestions in the advisory report.

1. **Revoked backup evidence:** role revocation removes old-generation authority, not the evidentiary value of a durable COMMITTED record already written and verified for the exact event. After fencing the former primary, that backup may be promoted only if the complete event identity and same-epoch H-to-H+1 chain match. It cannot ACK or initiate new events under the revoked role.
2. **Fence-before-finalize remains mandatory:** do not postpone backup fencing until after primary finalization. A primary crash in the gap leaves its local prepared candidate uncommitted by itself. An exact durable backup COMMITTED record may prove that same event and permit promotion; otherwise the event remains IN_DOUBT and follows the full evidence/explicit-abandonment path.
3. **Former-primary restart:** a fenced former primary's durable pendingPrimaryCandidate is evidence only. It cannot resume its old term, finalize, publish, or replay the candidate.
4. **Bounded tombstones:** use per-origin monotonic originEventSequence values scoped to campaign + participant and preserved across epochs; advance terminalThroughOriginEventSequence only across a contiguous terminal prefix. Keep up to 256 out-of-order terminal/abandonment records per origin/campaign. If unresolved holes prevent compaction at the cap, backpressure that origin's new critical events rather than deleting evidence. D-039 checks for records that conflict with a reported watermark; late events at/below a verified watermark never auto-replay and contradictory evidence requires explicit reconciliation. The cap is provisional and part of payload-size measurement.
5. **Rupee redo:** PREPARED records a fixed capped appliedAmount computed from wallet value/capacity at prepare time. Reserve that headroom, make other credits respect it, defer capacity changes that could invalidate it, and apply the fixed amount at most once. Overflow is not queued.
6. **Cross-epoch mutable fields:** no campaign-generation or recency rule is added. Unresolved mutable WorldState conflicts continue through D-039 and D-060; the admin choice is not a newer-value guarantee.
7. **Simulator plan:** the owner approves the RFC-004 §§10/13 host-only deterministic simulator as the next task. This documentation update does not build or run it. Keep the simulator isolated from game/save/network/relay implementation; report safety and conditional liveness before considering later stages.

The R3 source caveat remains: Claude rechecked branch heads but did not reread source code. Source-level work must reverify moving pins before implementation.