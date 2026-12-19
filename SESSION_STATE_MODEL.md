# Session World-State Merge Model

> **Authority:** Non-authoritative conceptual model. This narrative explains the intended session/world-state model but does not independently approve requirements or implementation. Owner-approved policy is authoritative in DECISIONS.md; technical proposals and their status are tracked in FEATURE_RFCS.md and the linked RFCs.

This document captures the owner's session-start workflow and the required separation of persisted shared-world and individual-player data. It is a design model, not an implementation specification.

## Persistent save model

Each participant has two distinct, independently serializable save components:

    Player A save:
      WorldState A       <- campaign/shared progression
      PlayerState A      <- A's own inventory and personal progression

    Player B save:
      WorldState B       <- campaign/shared progression
      PlayerState B      <- B's own inventory and personal progression

    Player C save:
      WorldState C
      PlayerState C

    Player D save:
      WorldState D
      PlayerState D

These must be separate data components with independent load/save/replace behaviour. TASK-001 recommends one save container with separate versioned `world` and `player` sections; RFC-001 formalizes that proposal, which remains subject to owner review and implementation testing.

### WorldState — shared campaign data

The working WorldState categories are:

- Area-specific shared clocks: participants in the same gameplay area share time; different areas may have different local time states and retain normal SoH time behavior (D-012, D-053).
- Shared current age (child/adult) and time-travel progression.
- Shared campaign/story milestones, dungeon completion, world gates, switches, mechanisms, doors, and boss defeat state.
- Shared room/floor exploration discoveries. This shares discovery information, not ownership of a map or compass item.
- Globally consumed pickup locations and shared pickup-claim records.
- Shared Epona availability/unlock.
- Shared boss encounter state, including identity, health, phase, and defeat.
- Campaign configuration, including the selected Gold Skulltula collection mode.
- Campaign identity, schema/version metadata, and ordered world revision/checkpoint information.

### PlayerState — individual participant data

The working PlayerState categories are:

- The participant's own inventory, rupees, ammunition, equipment, health, and other personal progression.
- Personally owned dungeon maps, compasses, boss keys, and small keys.
- Personal scarecrow-song recordings.
- Personal Gold Skulltula token count and per-location claim record, regardless of the campaign's chosen collection mode.
- Individually claimable story rewards, including each participant's own Spiritual Stone copy.
- The participant's own Epona riding instance/state, separate from other players' horse instances.
- Other personal reward and claim data identified by the field-by-field save audit.

These are approved ownership directions, not a complete mapping of existing SoH fields. The source audit must still identify exact structs, bitfields, flags, serialization, and migration behaviour. Do not infer ownership of an entire existing struct from these examples.

## Campaign identity and deliberate cross-campaign import

Each campaign has a stable identity and a human-readable display name. Ordinary session reconciliation only combines participants who selected the same campaign identity and pass the quest/schema/mask/rule/protocol compatibility checks.

A different campaign identity is never blended automatically. A player may deliberately start a separate cross-campaign merge/import flow that names the source and destination campaigns, warns that shared progress may change in the other campaign, and requires explicit confirmation. Before applying it, preserve an untouched, separately selectable backup of the original source campaign/save. The destination campaign retains its identity (D-062).

A lower revision from the same compatible campaign is not an identity or compatibility mismatch and must not be discarded solely for being older.

## Session start/resume: merge participating WorldStates

1. Participants identify the campaign they intend to resume or join.
2. Collect the saved WorldState from every participating player's save. Include each participant's locally persisted progress, even when their snapshot is older or differs from the others.
3. Verify that the inputs belong to the same campaign and have compatible quest, schema, and mask identities. Do not silently merge unrelated campaigns or incompatible formats.
4. Merge all compatible inputs with field-specific rules. No participant—including the host or session starter—is chosen as the authoritative whole-world source. A higher timestamp or revision does not prove that a snapshot contains all progress.
5. Preserve the greatest valid shared progress represented in the inputs. For example, if one participant completed dungeons A and C and another completed A and B, the merged campaign must contain A, B, and C.
6. Use a documented merge operation for each field. Do not assume numeric maximum or bitwise OR is correct globally. Non-monotonic and mutable fields need explicit conflict rules; unresolved conflicts must be surfaced rather than silently settled by selecting one participant's entire snapshot.
7. Build a provisional merged result and show each participant the meaningful changes and any conflicts. The summary should cover combined partial dungeon/story milestones, area-specific time where relevant, campaign age, and important unlocks.
8. If a participant declines, exclude that participant and their snapshot from the final session. Recalculate using only the remaining participants and obtain fresh acceptance from everyone still joining. The declining participant's save remains untouched.
9. Resolve required mutable-state conflicts by group agreement where possible. If the remaining participants cannot agree, the current Anchor session admin makes the final choice for that specific field. Startup remains blocked while a conflict awaits the admin's decision. This does not make the admin's saved snapshot authoritative.
10. Once the final roster, conflict decisions, and merged result are accepted by all remaining participants, preserve a recoverable backup and apply only merged WorldState to each accepting participant. Their PlayerState and local U/T data remain unchanged.
11. The accepted merged result becomes the canonical WorldState for the session. Accepted shared-world changes then update that state and are checkpointed to participant WorldState copies.

The participant list and contribution summary should identify which snapshots were included, their campaign identity and display name, compatibility, checkpoint time, revision, and content identity. These details are provenance only, never a way to select a winning snapshot. D-059 defines the revision and sourcePlayerId meanings. A lower revision from the same compatible campaign remains eligible because it may contain unique progress. The exact persisted provenance format, field-level milestone map, gameplay-area identities, and conflict UI remain technical design work.

D-034's runtime critical-event commit rule still applies: the current event coordinator durably writes a critical event before broadcasting it. That runtime coordination role does not make that participant's pre-session save the authoritative input to session reconciliation.

RFC-004 §4.1 proposes that the participant initiating and successfully completing the final D-039 merge becomes the initial primary coordinator for the resulting live session epoch. This is only a runtime sequencing/durability role, not a preferred WorldState source or D-060 conflict authority. If that initiator leaves before session establishment, the incomplete startup is aborted and a remaining participant starts a fresh D-039 merge. This technical default awaits owner review.

## During the session

    Player A saved WorldState ----\
    Player B saved WorldState -----+--> field-specific merge
    Player C saved WorldState -----+          |
    Player D saved WorldState ----/           v
                                    Merged canonical
                                      WorldState
                                      /  |  |  \
                                     v   v  v   v
                                    A   B  C   D
                                 world mirrors

      Player A events -> PlayerState A only
      Player B events -> PlayerState B only
      Player C events -> PlayerState C only
      Player D events -> PlayerState D only

Shared events update the canonical merged WorldState and are replicated/checkpointed to participant world components. Examples include area-local clock/day/night changes, campaign-wide age changes, dungeon switches, consumed unique pickup locations, unlocked doors, shared boss damage/defeat, and individual story/dungeon milestones.

Personal events update only the affected participant's PlayerState. Examples include earning rupees, using ammunition, receiving a personal item, taking damage, learning a scarecrow song, owning/spending a key, or claiming an individual reward. A personal event may cause a separate shared world effect: for example, spending a personal small key changes that player's key count, while the resulting unlocked door is shared.

The system must ensure that a WorldState update cannot accidentally copy a teammate's personal inventory or overwrite the local player's profile.

### Returning clients and foreground resynchronization (RFC-002 Step 3 proposal)

- When the same live session still exists, a returning participant receives the current canonical live WorldState formed from every eligible participant under D-039, plus only the currently occupied area clocks. The snapshot publisher's own local SaveContext is never selected as the source.
- If the live session no longer exists, the group starts/reconstructs it using D-039 again, collecting every eligible participant's compatible saved WorldState and running the field-specific merge, conflict, and acceptance flow. Do not fall back to the newest save, highest revision, one participant, or the relay's cached legacy team state.
- Under D-069, resync ordering uses one monotonically increasing session-wide sequence for accepted canonical shared-state changes within a session epoch, together with a transport connection generation and resync ID. A snapshot is captured at watermark W while post-W events are fenced/buffered; the returning client applies those events contiguously through a completion watermark before resuming shared gameplay.
- The resync snapshot updates only shared WorldState and applicable active-area clock state. Each participant's PlayerState and local U/T data remain untouched. Unacknowledged critical event submissions require ID-based outcome resolution; transient player-position packets from an old connection are discarded.
- The current D-034 event coordinator is proposed as canonical snapshot publisher and single writer, distinct from Anchor room admin; it publishes the accepted live WorldState, not its whole SaveContext. The client-side snapshot cut is serialized on the game thread, while the relay starts buffering before forwarding a resync request and atomically queues snapshot W, contiguous events through K, a completion marker, and then live events >K.
- Coordinator handoff uses a separate coordinatorTerm. A successor must match the relay's last accepted sequence and semantic digest, catch up without gaps, and durably flush the canonical WorldState mirror before promotion. The relay only enforces epoch/term/sequence and packet ordering; it does not store campaign state or choose gameplay outcomes.
- If no safe coordinator replica exists, fail closed rather than accepting competing shared-state writers or using an arbitrary stale save. The exact player-facing behavior during that interval remains an owner question. See RFC-002_SCENE_AREA_CATALOG.md for the full proposed handoff protocol and current-source gaps.
- If the current canonical live state cannot be produced, the client stays gated until the coordinator is recovered or a fresh D-039 reconciliation occurs. The relay is transport/cache, not durable or semantic authority.
- D-069's sequence choice remains accepted. The two D-071 feasibility reviews have now been considered and the paper reconciliation is recorded in D-072. RFC-004 reflects that owner-approved design direction, but its publisher/fence/handoff protocol remains a draft and no protocol or source implementation is authorized. See RFC-004 and RFC-002 for the current requirements and technical gaps.

### Live coordinator redundancy and failure recovery (D-070)

A live session normally has one primary coordinator and one designated backup participant holding a durable replica of the canonical merged WorldState, active occupied-area clocks, and the metadata needed to verify sequence, digest, provenance, and pending event outcomes. The backup does not receive or replace another participant's PlayerState or local U/T data.

Critical shared events require durable persistence on both the primary and designated backup before they are officially committed and broadcast. This amends D-034 only by adding one required backup acknowledgement; every participant is not required to acknowledge. Noncritical WorldState updates retain D-034's batching and flush policy. The backup must consume canonical changes in sessionSequence order and must be durably flushed through the relay's last accepted sequence/digest before promotion.

RFC-004 §5.4 proposes distinguishing local P-critical claims (owner-device durability only), W-critical milestones/claims (primary + backup durability), mixed-critical W+P transactions (origin PREPARED plus primary/backup), and W-batchable updates such as area clocks and mutable mechanism state. D-069 sequence ordering applies to all accepted canonical W updates, while only critical W events require immediate dual durability. This matrix remains a technical proposal; exact action-to-field mapping and the D-020 boss encounter boundary remain to be checked.

If the backup becomes unavailable, the primary attempts to appoint another fully caught-up participant. If no candidate qualifies, the session may continue in visibly indicated degraded-durability mode using D-034's original primary-only durable-write-before-broadcast rule. If the primary fails, the relay fences its former coordinator term and promotes only a candidate that proves the accepted sequence/digest, has no gap, and durably flushes before taking over.

If no safe replica can be promoted, use the fallback: restore the best verifiable durable checkpoint, roll mutable shared state back to that checkpoint where later changes cannot be verified, and merge additional valid monotonic progress from every eligible compatible participant save using D-039. If no common checkpoint can be established, perform D-039's full field-specific all-participant reconciliation rather than choosing the newest or highest-revision whole save. Apply D-060 to remaining mutable conflicts, preserve every PlayerState and local U/T component, and create a new sessionEpoch. This reuses existing reconciliation/conflict handling; it does not add a separate whole-save recovery popup.

RFC-004 §3.1 proposes RFC 8785 JCS over an explicit semantic WorldState projection followed by SHA-256 with a versioned domain prefix. It excludes publication metadata and all PlayerState/U/T. The final field list and full cross-platform vectors remain open until the area-clock/milestone schema is finalized.

RFC-004 §3.2–§3.3 now specifies one generic `pendingCriticalEvents` ledger for unresolved critical shared events (W-only and mixed), with at most one unresolved critical outcome per origin, plus a bounded recent-outcome cache. The relay retains one volatile latest complete canonical WorldState snapshot per team rather than an event tail; lagging participants and replacement backups receive that full snapshot. The snapshot is not durable and relay restart still invokes D-039 recovery. Permanent `world.claims` identity is a set of distinct claimant/event records; duplicate claimants are preserved, and explicit legacy-import provenance coexists with co-op records. Unresolved operational outcomes carry through ordinary D-039; explicit abandonment uses durable `ABANDONED_UNPROVEN` tombstones. D-072 approves A9's schema direction, including the primary-local prepared-candidate slot and generic ledger, but exact record encoding/schema versions/migration remain technical work in [RFC-001 A9](RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md).

The technical proposal for role selection/eligibility, replica acknowledgement and retry, replacement backup, coordinatorTerm failover, event-outcome retention, and common-checkpoint verification is in [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md). RFC-004 remains a Draft. D-072 explicitly approves the narrow in-flight primary roll-forward and exact H+1 backup-promotion rules; all other D-070 requirements remain. The RFC does not authorize implementation.

RFC-004 §4.2–§4.3 proposes using the existing per-save player.playerId (A4, D-036) as the opaque stable participantId, with eligible backup candidates sorted by its 128-bit value. Anchor's clientId remains transport-only. A healthy backup is not preempted on reconnect; replacement revokes the prior backupAssignmentGeneration and installs a new backup only after exact-watermark catch-up and durable verification. This is a technical proposal, not a new owner decision.

For a critical event that also changes the origin's PlayerState, RFC-004 §5.1 uses a durable private PREPARED redo on the origin's device, a primary-local durable `pendingPrimaryCandidate`, and the generic critical-event outcome ledger. The origin's PlayerState is never sent to another participant; it is finalized atomically with its local canonical WorldState mirror after matching commit proof. If the designated backup disappears mid-event, the same already-durable primary candidate may be rolled forward only after fencing that backup assignment under D-072; a late stale ACK cannot change the outcome. An unprovable pending event can be abandoned only by explicit participant choice after evidence review, with a durable tombstone and resource-scoped reservation.

## Specific campaign rules

### Shared area clocks and campaign age

- Participants in the same gameplay area share that area's time and day/night state. Different areas may have different local time states and retain their normal SoH time behavior, including frozen-time areas and different time rates (D-012, D-053).
- The Sun's Song changes day/night for everyone in the current area; participants elsewhere are unaffected (D-054).
- Do not add a custom background clock or special clock pausing/ticking for empty areas, nor special per-area persistence solely for empty areas or session boundaries. Use normal SoH behavior in those cases.
- Source review at pinned Shipwright revision 477696e33992be6fd1ae50c1c72e47cd55c8d488 shows one active SaveContext.dayTime per game instance, scene-level time settings/rates, and shared time context across rooms in the loaded scene.
- The five currently identified multi-scene aliases are market entrance (day/night/ruins), market back alley (day/night), market square (day/night/ruins), Temple of Time exterior (day/night/ruins), and Castle Courtyard Guards (day/night). These are not a complete catalogue of gameplay areas. Every playable scene must map to a logical area; scenes default to their own `scene:<sceneId>` area unless evidence shows they are another representation of an existing area.
- Scene-to-area identity and clock behavior are separate. Kokiri Forest (`SCENE_KOKIRI_FOREST`) and Hyrule Field (`SCENE_HYRULE_FIELD`) are distinct-area examples: time is frozen in Kokiri Forest during normal play and advances in Hyrule Field. Each area's own scene time settings control whether and how its clock advances. Any multi-scene area must have compatible time behavior across all mapped scenes.
- The accepted lifecycle is one active shared clock per occupied area: the first entrant follows normal SoH scene setup, later entrants adopt the active area's time after scene load, and the clock is removed when the last participant leaves. No empty-area clock is ticked or retained (D-063). Under D-068, app backgrounding/suspension does not release the participant's occupancy; unexpected transport loss retains it during a reconnect grace period, while explicit area/session leave releases it immediately. On return/reconnect, the participant reconciles to current area state with no wall-clock catch-up. Grace-period duration and expiry/reconnect race handling remain open technical details. A new catalogue inventories 101 retail scene-table entries and 93 provisional scene-level buckets, but the final logical-area map remains open: reused multi-room scenes may contain separate instances (notably Grottos), and every room header plus every reachable scene/room alternate header (including adult, night, and cutscene configurations) must be audited. The audit records raw commands and calculates effective fixed/inherited `dayTime`, resulting `envCtx.timeIncrement`, active `gTimeSpeed`, and frozen/advancing behavior using actual SoH execution order and handler semantics. It accounts for the handler's `sunsSongState` condition and normal nighttime advancement rule; tick suppression is kept separate from the configured rate. Rooms are grouped by connected gameplay-space instance, not automatically by scene ID or by room number.
- nightFlag is derived from dayTime. `bgsDayCount` is personal PlayerState data under D-067 because Biggoron-forging logic increments and clears it per save. `totalDays` is not used to drive or reconcile area clocks; its long-term schema/mask placement remains open (D-067).
- The persisted active-area clock map and its schema-version transition remain technical design work described in RFC-002. The exact map must cover every scene and must not treat the five known multi-scene aliases as the entire area inventory (D-065).
- Child/adult age is campaign-wide. When a participant initiates the age-change flow at the Temple of Time, currently connected participants elsewhere are prompted to magically teleport there. Accepting bypasses normal travel/entrance requirements; declining or not responding leaves the participant where they are and does not block the shared age transition (D-061).

### Exploration, dungeon items, and keys

- Dungeon room/floor exploration discoveries are shared. Current source review supports these as safe existing discovery fields, alongside approved world-map arrivals and explicit D-031 claim-list entries.
- Most scene switch flags, all room-clear flags, and unclassified chest/collect flags remain local until individually proven safe. Blue-warp completion flags are coupled to personal reward gates; Spirit/Shadow done bits are in all-U randomizerInf. Partial puzzle progress beyond discovery therefore needs explicit source-verified shared milestone records rather than raw flag unions (D-030, D-057, D-064). Shared semantic completion milestones and personal reward claims remain separate; the full milestone ID list is still open.
- Map and compass item ownership is personal, and each participant may claim the same map/compass reward location once for their own copy (D-026).
- Dungeon maps, compasses, and boss keys are personal PlayerState data.
- Small keys follow D-004: the first claimant receives the key personally, the pickup location becomes globally consumed, and the unlocked door is shared.
- Shared discovery must not accidentally award a map/compass item or copy a teammate's keys.

### Gold Skulltulas

The campaign stores one selected collection mode, shared consistently across all clients:

1. **Shared pickup mode:** First collector receives one token in their own personal count; the location is then globally consumed for everyone.
2. **Individual pickup mode:** Each participant may collect the same location once and receive a token in their own personal count.

In both modes, token counts are personal. The mode is a group/campaign choice, not an independent per-player option. New campaigns default to individual mode; the group may change it only before the first claim, which locks the choice (D-027–D-028). When a legacy save founds a shared-mode campaign, its existing `gsFlags` seed the shared consumed-location set while the founder's token count remains personal (D-029).

### Partial dungeon progression, story rewards, and bosses

- Merge shared dungeon progression at the smallest meaningful, source-verified milestone granularity. Do not treat every dungeon as one completed/not-completed boolean where separately shareable progress exists (D-057).
- Record newly verified shared completion/puzzle events as stable semantic IDs in `world.completion`, separate from each player's personal reward claims (D-064).
- Ambiguous legacy completion/reward flags remain local; the first safe version need not infer or recover every historical partial dungeon mechanism. Any later recovery requires a reviewed, versioned per-dungeon converter that separates shared completion from personal claims (D-066).
- Shared dungeon/story completion is recorded once in WorldState.
- Rewards intended for each player are represented by individual claim records and stored in that player's PlayerState.
- Example: player A completes a dungeon and defeats its boss. The dungeon completion and boss defeat become shared. Players B/C/D can later visit the completed dungeon and each claim their own Spiritual Stone copy without repeating the boss fight. Each player can claim their own copy once.
- A boss is one shared encounter with synchronized health, phases, and defeat state. Each eligible player receives their own personal reward.

### Epona and scarecrow songs

- Epona's availability/unlock is shared campaign progression.
- Each participant has their own riding instance/state; the design does not require one shared horse position controlled by all players.
- Scarecrow-song recordings remain personal to the player who learned/recorded them.

## Reconnecting after missing a session

A returning player contributes their saved WorldState to the next compatible session reconciliation. A lower revision or older checkpoint from the same compatible campaign is not automatically rejected; it may contain unique progress. The merged result includes the greatest valid shared progress across the participating inputs, subject to field-specific merge and conflict rules, and is applied only after the joining confirmation and backup flow.

The returning player retains their own saved PlayerState and local U/T data. They do not receive another participant's inventory, currency, ammunition, keys, equipment, health, scarecrow songs, or personal reward ownership.

## Example: divergent progress across participants

- Player A's saved WorldState records dungeons A and C complete.
- Player B's saved WorldState records dungeons A and B complete.
- On session resume, both compatible snapshots contribute to the merge. The merged result records A, B, and C complete; neither player's whole snapshot wins.
- Each participant reviews the merged result and confirms before their own WorldState is updated. Each keeps their own PlayerState and local U/T data.
- If a participant declines, that participant's local save remains untouched.

## Durability and recovery constraints

**Anchor room/server lifetime is not campaign lifetime.** The durable source of truth is persisted save data on participant devices: the shared WorldState component and each participant's own PlayerState component. Anchor's room, team cache, and packet queue are temporary coordination/transport facilities. The campaign must remain recoverable after everyone disconnects, a room is closed, the relay restarts, or the relay removes an inactive room.

The intended recovery path is:

1. During a session, each accepted shared-world change is assigned an ordered campaign revision/event identity.
2. The canonical world and participant world mirrors are checkpointed to durable local storage according to a defined commit/acknowledgment policy.
3. On a later session, collect the compatible saved WorldState from every participating player's save.
4. Merge all inputs with the approved field-specific rules, then distribute the merged WorldState to participants who accept. Each local PlayerState and local U/T data remain unchanged.
5. A missing or stale participant can catch up through a later compatible all-participant reconciliation, without querying a historical room on the relay or selecting one participant's whole snapshot.

A server-side database is not required for this design. Avoid making a paid or always-on host a requirement. A campaign export/import file can be an additional recovery/backup tool, but it should not be the only normal persistence mechanism if every participant already has local durable save storage.

The implementation still needs to define and test:

- What constitutes a committed world change, and when it is considered safely saved.
- Exact durable record and ordering for the D-070 designated-backup acknowledgement on critical events, including idempotent retries and recovery after ambiguous acknowledgements.
- How frequently the full snapshot is written versus journaling/replaying individual world events.
- Atomic writes and recovery if the app or machine crashes during a checkpoint.
- Backups before applying merged world progress and rollback after a mistaken merge or application.
- Campaign identity, coordinator/publisher identity, monotonically ordered revision/generation metadata, contributor provenance, result digest, and visible stale-snapshot detection.
- Idempotent event application and snapshot catch-up when an event is missed.
- Exact backup candidate selection, catch-up, relay fencing, and coordinator-term handoff mechanics under D-070.

Anchor's current queue is not durable and is bounded. New session recovery must use the local persisted snapshots, not depend on that queue surviving.

## Important scope boundary

Do not implement a generic "copy the host's whole save" or "copy the newest participant's whole world" operation. The required operation is conceptually:

    mergedWorld = Merge(participantA.WorldState,
                       participantB.WorldState,
                       ...all participating WorldStates)

    target.WorldState = mergedWorld
    target.PlayerState = target.PlayerState

The merge must use field-specific progression semantics. It must not select one input as the winner, and it must not modify any participant's PlayerState or local U/T data. This is a conceptual contract, not a final code/API name.



RFC-004 §5.5 proposes separate initial timers for critical durable acknowledgements (5/10/15-second soft/retry/hard stages) and game-thread role liveness (10-second nonce PING, three missed PONGs/30 seconds). TCP errors are immediate. These role timers do not release D-068 area occupancy, and they do not replace D-034's 30-second maximum noncritical durability window. Values await platform measurements and remain draft technical details.

RFC-004 §3.2–§3.3 proposes bounded recovery metadata: unresolved mixed outcomes are pinned until the origin acknowledges local finalization (at most one unresolved event per participant); a 256-outcome/120-second recent cache supports short retries. The relay stores one volatile latest full WorldState snapshot per team and no replay tail. The payload cap and aggregate control/send-queue limits remain provisional pending schema measurements and a final maximum-session-roster policy.

RFC-004 §8.5 now proposes a single-message full-snapshot resync with a provisional 1 MiB canonical payload cap, no chunking or event tail, and three distinct acknowledgements: SNAPSHOT_RECEIVED, RESYNC_APPLIED, and durable BACKUP_READY. The cap must be measured against finalized worst-case schemas. The transport still needs bounded queues, send-error handling, frame integrity, and stale-generation fencing; the exact SDL_net send behavior must be checked for each platform dependency before prescribing an application-level send-all loop.

RFC-004 §7.4 proposes a consistent player-facing durability/recovery model: **Protected** only after the designated backup proves the exact current checkpoint durably; **Reduced protection** when the primary is the only verified coordinator copy; and **Restoring protection** while a replacement backup catches up. Backup loss alone does not stop ordinary gameplay; primary loss gates new shared progression during fenced promotion, and absence of any safe replica gates shared gameplay during checkpoint/D-039 recovery. The UI separates connection state, campaign durability, recovery state, and an individual critical action's pending outcome. Recovery uses the existing D-023 per-player WorldState review, D-060 only for unresolved mutable-field ties, and never asks anyone to choose a whole save. This UX is a draft proposal, not an owner decision.

## D-072 feasibility-review reconciliation (2026-12-15)

The owner has considered both D-071 feasibility reviews and recorded the R2 disposition in DECISIONS.md. For the session model, globally consumed locations retain a set of distinct claimant/event identities; D-039 unions those identities without blocking on separate claimants, and legacy-import evidence is preserved. A9's approved design direction adds a primary-local durable prepared candidate plus a generic replicated ledger for unresolved critical events, including W-only events. Unresolved outcomes and `ABANDONED_UNPROVEN` tombstones survive ordinary D-039 recovery without copying private PlayerState deltas.

Compare sequence numbers only inside one `sessionEpoch`; different epochs are incomparable and must be reconciled by D-039. Common checkpoint identity uses campaign, epoch, compatibility fingerprint, sequence, and semantic digest; serialized payload digests validate each local payload but do not establish cross-device semantic identity. Permanent `world.claims` identity belongs in the semantic digest. If the relay loses an active epoch's latest-snapshot cache, close/fence that epoch and recover through D-039 in a new epoch; do not refill the cache from a healthy primary.

The next candidate is a host-only crash-state simulator with safety and conditional-liveness tests. It has not been implemented or run and still requires separate authorization. See D-072 and RFC-004 §§13.1–13.10 for exact policy.
