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

Verified constraints in the current source:

1. Shipwright queues incoming Anchor JSON for game-thread processing. Outgoing JSON is queued and drained by the network worker. The underlying TCP send return value is ignored; a successful enqueue/send attempt is not an application-level durable acknowledgement.
2. The current UPDATE_TEAM_STATE packet serializes the whole legacy gSaveContext and current-scene flags. The relay's Team.state is therefore a legacy whole-save cache, not a canonical WorldState replica.
3. The relay replaces Team.state and clears its team queue on UPDATE_TEAM_STATE. Team.queue is in memory, capped at 512 packets, and drops oldest entries on overflow. The client TCP write queue is also bounded (256 queued packets) and disconnects a client when full. The relay's maximum inbound packet is 8 MiB.
4. Rooms, teams, cached state, and queues are in memory. A relay restart loses them; inactive rooms are cleaned up after five minutes.
5. The current relay has no sessionEpoch/sessionSequence/coordinatorTerm enforcement or durable-backup acknowledgement protocol. Current generic team packet handling is not a canonical single-writer authorization boundary. New control handlers must derive sender identity from the authenticated server-side Client connection and team membership, not trust a JSON clientId field supplied by the packet.
6. The existing relay queue is not a recovery log and must not be treated as one.

Conclusion: implement a small relay control plane for identity, ordering, sender fencing, backup acknowledgements, and bounded live catch-up. Keep all campaign state and durable checkpoints on participant devices. Do not repurpose Team.state as the D-070 replica.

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

The semantic digest should be computed over a deterministic canonical encoding of WorldState plus active occupied-area clock values and semantic provenance that affects the campaign result. It must exclude coordinator ID, coordinatorTerm, backup ID, TCP connection data, wall-clock timestamps, packet ordering metadata, and other publication-only fields. It must not include PlayerState or local U/T.

Proposed digest algorithm: SHA-256 over a versioned canonical byte encoding. The exact byte encoding and cross-platform test vectors remain to be specified. Digest equality detects content mismatch/corruption; it is not a substitute for relay sender authorization or cryptographic identity.

Every event carries the previous accepted sequence/digest and resulting sequence/digest. The coordinator, backup, and relay reject a wrong epoch, wrong base sequence, non-contiguous sequence, or digest mismatch rather than applying around a gap.

### 3.2 Event identity and outcomes

Every critical event has a stable eventId created once by its origin and retained unchanged across retries and reconnects. A suitable representation is participant identity plus a random 128-bit nonce; do not use a TCP connection ID or timestamp as the event identity.

The durable outcome record contains only eventId, origin participant ID, sessionEpoch, sessionSequence, outcome, and resulting semanticDigest. It does not contain personal inventory or PlayerState values.

- A duplicate eventId with the same identity and digest returns its stored outcome without applying the event twice.
- Reuse of an eventId with different content is a protocol error and fails closed.
- An old sessionEpoch, stale connectionGeneration, or sequence at/below the accepted watermark cannot mutate the current session.
- Keep exact outcome records for unresolved event IDs until the origin has received/resolved the outcome through normal processing or resync. After resolution, compact old records; the epoch/sequence watermark rejects stale replays without retaining an unbounded full event history.

## 4. Role selection and eligibility

### 4.1 Primary coordinator

The primary is the D-034 runtime event coordinator. Do not equate it with the Anchor room admin. If the D-034 startup flow does not explicitly designate that role, the proposed default is the participant that successfully completes the D-039 session-start merge. This is a technical default to verify against the existing startup flow, not a new owner decision.

The coordinator is the only writer that assigns the session-wide sequence and publishes canonical shared changes. All proposals, mutations, snapshot cuts, and handoff barriers are serialized on its game thread. Network workers only move immutable messages; they never read live PlayState or SaveContext.

### 4.2 Backup eligibility

A participant is eligible to become or remain the designated backup only when all of the following hold:

1. It is a member of the same campaign and live session epoch, and its build, protocol, save schema, mask, quest/seed, and campaign-rule identities match.
2. It has a loaded compatible save and has completed initial session synchronization.
3. Its in-memory canonical replica has applied a contiguous stream through the current relay watermark with the same semantic digest, or it can complete a fenced snapshot/tail catch-up.
4. It has successfully completed the platform-appropriate durable snapshot write, file flush, directory/metadata flush where required, read-back parse, and digest verification. A claimed capability bit alone is not sufficient; the storage implementation must be tested on that platform.
5. It is connected and able to participate in replication acknowledgements. A suspended/backgrounded app that cannot process/acknowledge replication is temporarily unavailable as a backup. This does not release its logical-area occupancy under D-068.
6. It is not currently in a resync, recovery, or incompatible-state flow.

No platform or device brand is preferred by rule. Real-time eligibility and proven durable-write behavior matter more than platform labels.

### 4.3 Deterministic selection

- Keep one designated backup; all other participants remain asynchronous mirrors.
- Select the first eligible non-primary participant in stable session roster order (join ordinal, then stable participant ID as tie-breaker). Do not choose the Anchor admin automatically.
- A participant that is behind may be offered a full canonical snapshot plus contiguous event tail. It becomes backup only after it applies and durably flushes through the current relay watermark and returns a matching readiness acknowledgement.
- If only one eligible participant exists, no backup is active and the session enters degraded-durability mode.
- Selection order is a proposal; it should not evolve into a participant vote or a whole-save authority choice.

## 5. Replication and acknowledgement order

All canonical shared changes pass through one game-thread sequencer. A critical event cannot be overtaken by a later critical event while its durable outcome is unresolved.

### 5.1 Critical shared event

Recommended order:

1. The coordinator validates the proposed event and computes the canonical next WorldState. It creates one stable eventId and reserves the next contiguous sequence under the single-writer rule.
2. Before any broadcast or gameplay-visible completion, the coordinator atomically writes its local full save snapshot. If the same event changes its own PlayerState, both that PlayerState change and the WorldState change are included in the same atomic local transaction, per D-034. The local save records the event as awaiting replica confirmation; it must not expose an uncertain half-transaction to gameplay.
3. The coordinator sends the backup only the canonical shared payload plus event identity, previous/resulting sequence, previous/resulting digest, and compatibility identity. Never include the initiating participant's PlayerState or local U/T.
4. The backup verifies the expected base watermark and compatibility, applies the event exactly once, writes a complete atomic WorldState replica snapshot (not a journal), records the durable event outcome, flushes/verifies the file and required directory metadata, then sends a BACKUP_DURABLE_ACK.
5. The acknowledgement must exactly match eventId, sessionEpoch, coordinatorTerm, sequence, previous digest, resulting digest, and backup identity. The coordinator records the matching acknowledgement and resolves its local pending marker. Only then is the event dual-durable and eligible for official publication.
6. The coordinator submits the event to the relay. The relay validates authenticated sender, epoch, term, contiguous sequence, and digest chain under the team control lock, updates its accepted watermark atomically with fanout/replay-buffer insertion, and broadcasts to participants. It does not inspect or decide gameplay semantics.
7. The backup retains a committed-but-not-yet-relay-accepted outcome until it can prove the relay has accepted that sequence. If the primary disappears after the backup's durable write/ack but before relay publication, a promoted backup can re-submit that same eventId and sequence as the first recovery publication under the new coordinatorTerm. It must not allocate a replacement event or sequence.

The durable write on the primary plus the backup's matching durable record/ack is the D-070 commit condition. Relay acceptance is the ordered publication point. This split permits safe replay if the primary dies in the narrow interval between backup acknowledgement and relay acceptance.

If the primary process restarts with an unresolved local pending critical event, it must query the backup/relay outcome before exposing the pending state. If the backup confirms the event, finalize it. If no backup commit exists and the session is being recovered from an earlier watermark, restore the previous verified full snapshot before gameplay. If the backup is definitively unavailable, the primary may complete the event under D-070's explicit degraded primary-only D-034 rule, after persisting its own complete transaction and visibly entering degraded mode.

A primary device that is permanently lost cannot have its PlayerState reconstructed from the backup; the backup intentionally never stores another participant's personal state. D-070 protects shared campaign state, not against permanent destruction of a participant's only personal-save device.

### 5.2 Retry and ambiguous acknowledgement

- Retry the exact same eventId, epoch, term, provisional sequence, previous digest, resulting digest, and payload. Never make a fresh eventId/sequence merely because an acknowledgement was lost.
- The backup persists the outcome before acknowledging. A duplicate exact retry returns the same durable acknowledgement; it does not apply the event again.
- If the primary cannot tell whether the backup committed, it queries/retries that event identity. Do not start a later critical event until the first outcome is known or the system has explicitly moved into degraded mode and synchronized/replaced the backup.
- If the backup is declared unavailable, a replacement is seeded from the primary's current complete canonical snapshot and outcome records. A returning old backup is fenced from its former backup assignment and must resynchronize before it can become a backup again.
- If replication failed before the backup stored the event, the event is not dual-durable and must not be published as a normal protected critical event. Degraded mode may use the original D-034 primary-only rule; do not silently pretend it received a backup acknowledgement.

### 5.3 Noncritical WorldState changes

Noncritical WorldState-only changes retain D-034's batching and flush rules:

- The primary assigns the D-069 sequence and submits the canonical change to the relay in order.
- The backup applies the same ordered stream in memory as it arrives. It durably flushes no later than 30 seconds and on D-034's earlier flush triggers: scene exit, explicit save, app backgrounding, or clean shutdown.
- Track separate applied and durable watermarks on the backup. It may be the normal designated backup while its durable watermark follows the permitted batch policy, but it is not promotable until it has caught up through the relay's last accepted watermark and durably flushed that exact state.
- The relay's bounded in-memory tail may help a still-connected candidate catch up. If the required contiguous tail is unavailable/overflowed, that candidate is not eligible for promotion.

High-frequency player position/presence packets remain outside sessionSequence. Area-clock updates that are canonical shared state remain inside D-069 ordering, but their publication cadence/coalescing still needs a separate RFC-002 decision.

## 6. Backup replacement and degraded mode

### 6.1 Replacement while primary remains healthy

1. Mark the current backup unavailable when its connection is lost, it fails durable verification, or it no longer matches the required session identity. Keep area occupancy behavior independent under D-068.
2. Select the next eligible candidate in deterministic roster order.
3. Transfer a full canonical snapshot at watermark W using the RFC-002 snapshot fence, then deliver a contiguous event tail through current watermark K.
4. The candidate applies the snapshot/tail, atomically writes and verifies its own complete WorldState replica through K, and returns BACKUP_READY(K, digest).
5. The relay atomically installs the new backup participant only if the coordinator term and current relay watermark still match K/digest. Only then does the client display protected/normal durability mode and require its acknowledgement for subsequent critical shared events.

If no candidate qualifies, show all participants a clear degraded-durability status. The exact wording/icon remains UI work; the message must communicate that critical shared progress is currently protected only by the primary device. Do not freeze ordinary gameplay solely because a backup is unavailable.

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

1. The relay detects that the coordinator connection is gone and, under one per-team control lock, stops accepting messages from its old coordinatorTerm. Record last accepted watermark H plus semantic digest, and mark coordinator unavailable. This authority timeout is separate from D-068's area-occupancy reconnect grace period.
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

## 9. Minimal relay control plane

The relay should store only volatile per-team control metadata and bounded live catch-up data:

- campaign/session compatibility identity and sessionEpoch;
- sessionCoordinatorId, backupParticipantId, coordinatorTerm, backup assignment generation;
- last accepted sessionSequence and semantic digest;
- per-client resync state and bounded contiguous event tail;
- in-flight critical event identity/ack state needed to finish or replay an ambiguous publication;
- recipient-specific catch-up buffers.

It must not store canonical WorldState, PlayerState, inventory, reward claims, or permanent campaign history.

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

## 11. Remaining design questions

This draft resolves the main shape but intentionally leaves these details open for focused review:

1. Verify whether the D-034 startup flow already designates the initial event coordinator. If not, review the proposed session-initiator default.
2. Confirm stable participant roster identity/join-order semantics for deterministic backup selection.
3. Specify the canonical byte encoding and exact digest implementation, including cross-platform golden vectors. SHA-256 is a proposal, not an accepted requirement.
4. Define the exact event classification table: which shared mutations are critical versus noncritical, including area-clock updates and mixed WorldState/PlayerState events.
5. Define acknowledgement/retry timeouts, relay coordinator-loss detection, and the point at which an unresponsive backup is declared unavailable. These are separate from D-068 area-occupancy grace time.
6. Set relay catch-up-tail capacity/retention and explicit overflow rules based on realistic traffic and maximum participant count.
7. Measure realistic snapshot size and choose safe chunk size, total size, retry, and memory bounds under the current 8 MiB relay packet cap and 256-entry client send queue.
8. Define compact event-outcome retention for reconnecting origins and pending resync requests without unbounded storage.
9. Define degraded-mode UI wording and status recovery.
10. Complete D-068 grace-period duration and race-safe reconnect/expiry handling in RFC-002.
11. Complete RFC-002 area-clock update cadence/coalescing and the full scene/room/alternate-header catalogue.
12. Clarify the D-034 atomic transaction boundary when a critical shared event also changes the initiating participant's PlayerState but that participant is not the primary coordinator. The initiating participant's PlayerState must remain local and must be committed atomically with its corresponding local transaction; it must never be sent to the primary or backup. Define the required coordination/confirmation ordering without silently adding an all-participant commit quorum.

This draft is not a wire-protocol specification and does not authorize source changes, Anchor protocol changes, builds, merges, or PRs. The next review should challenge the ordering/failure cases and settle the remaining identity, timeout, and storage details before any implementation task is defined.
