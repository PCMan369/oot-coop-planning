# Open Questions and Proposed Safeguards

This file contains unresolved owner decisions and technical questions. Confirmed requirements are recorded in DECISIONS.md.

## Persisted world/player save layout

1. **Resolved by approved RFC-001 (D-035):** use one save container with separate versioned `world` and `player` sections, plus preserved local U/T data and unchanged sibling SaveManager sections. (TASK-003 will validate the offline split/recombine model before any SaveManager integration.)
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain the design?
3. What is the exact field-by-field ownership map, including mixed bitfields and fields whose meaning changes by context?
4. How should older vanilla/Anchor saves migrate into the separated format without losing, duplicating, or incorrectly classifying progress?
5. Which health upgrades, heart pieces/containers, bottles, equipment, trade items, songs and other quest rewards are personal or shared? *(The owner-approved A/B/C/U categories and boundaries are now in D-031 and RFC-001 §1.4. Trade-chain bottles and other U-class rewards remain unsynchronized until separately classified.)*

## D-039 paper-only merge-contract checkpoint — 2026-12-15

The field-specific merge contract is consolidated in [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md). This closes the policy-consolidation step for already-approved rules; it does **not** finish RFC-002 or authorize a merge engine.

Settled for the known v1 fields: exact set union for approved monotonic discoveries; explicit category-B/shared-mode claim semantics; exact-identity union for permanent shared claims; named semantic completion IDs only; mutually exclusive Water Temple state; campaign-wide age conflicts; occupied-area clock conflicts; personal A rewards and all PlayerState remain local; U/T and unclassified flags remain local; unresolved critical-event evidence is carried separately from semantic progress; D-058/D-060 consent and mutable-conflict rules; D-059 revision/provenance/digest rules.

Still open before a production merge engine: stable claimId catalogue and A9 encoding/migration; complete per-dungeon/per-puzzle semantic milestone IDs; full scene/room-instance area and time-behavior mapping plus `world.areaClocks` schema/resume; `totalDays` schema/mask placement; other mutable mechanism source audits; exact compatibility/canonical-digest/provenance encoding and operational-ledger bounds; and TASK-004 Checkpoints 5/6 plus platform durability/recovery evidence before merged state can be written.

## Session WorldState merge and joining

D-039 and D-053–D-065 establish the player-facing policies. RFC-002 remains **Needs review**; the owner has accepted the occupied-area clock lifecycle and semantic dungeon milestone direction. The complete scene catalogue and several evidence/schema details remain open before any implementation authorization:

1. **Complete scene/room-instance-to-area and time-behavior map:** [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md) inventories all 101 retail scene-table entries and five explicit cross-scene variant families. Those families contain 13 original scene IDs and become five logical-area buckets, giving 101 − 13 + 5 = 93 provisional scene-level buckets. This is not yet the final area map: `SCENE_GROTTOS` reuses one scene for 14 room assets and entrance spawn slots 0–13; `SCENE_LON_LON_BUILDINGS` and `SCENE_WINDMILL_AND_DAMPES_GRAVE` also have multi-room/multi-spawn layouts. Resolve entrance spawn → player entry → starting room, connected room clusters, and any separate room instances before finalizing `areaId`. Inspect all room headers and every reachable scene/room alternate header, including adult, night, and cutscene configurations; default child-day data is not sufficient. For each reachable configuration, record raw command bytes and calculate the effective result in actual SoH execution order: fixed versus inherited `dayTime`, resulting `envCtx.timeIncrement`, active `gTimeSpeed`, and frozen versus advancing behavior with normal SoH night-rate handling. The pinned handler copies `envCtx.timeIncrement` into `gTimeSpeed` only when `sunsSongState` is inactive; normal advancement uses `gTimeSpeed` and ordinarily doubles it at night unless it is at least `0x190`. The speed-byte `0xFF` case sets `envCtx.timeIncrement` to zero. Keep pause/message/transition tick suppression separate from the configured clock rate. Verify effective room/layer rates across participants in one area. Preserve Kokiri Forest as frozen and Hyrule Field as advancing.
2. **Area-clock schema/resume:** finalize `world.areaClocks`, active-area cleanup, scene-variant correction after join, and the schema-version bump. Keep empty areas untracked; do not add a background clock. The occupied-only lifecycle is accepted in D-063.
3. **Day-counter schema/mask placement:** D-067 settles the behavior: `bgsDayCount` is personal, and `totalDays` is not an area-clock input or a synchronization source. Still determine whether `totalDays` remains campaign metadata in WorldState or moves outside WorldState through a reviewed schema/mask migration. Preserve the existing v1 representation until that migration is approved.
4. **Semantic dungeon milestone IDs:** complete the per-dungeon/per-puzzle event map and verify each candidate event's source, reset behavior, and reward coupling. The owner accepted the semantic `world.completion` ledger and separate personal reward claims (D-064), but the exact milestone IDs remain unfinished. Under D-066, ambiguous legacy completion/reward flags stay local; the first safe version need not reconstruct every historical partial mechanism. Any later legacy recovery requires a reviewed, versioned per-dungeon converter. Existing blue-warp flags mix completion and personal reward gating; no blanket raw-flag merge is safe.
5. **Additional mutable mechanisms:** only Water Temple's F1/F2/F3 state currently has an approved, source-traced shared-state representation. Other switch/clear states remain U/T until audited.
6. **Provenance and compatibility details:** finalize canonical digest/provenance storage and exact quest/schema/mask/rule/protocol checks.
7. **Campaign names and retained backup:** specify storage, collision handling, restore flow, and backup validation.

Owner-approved design policies already recorded:
- The five identified scene-variant groups are known cross-scene aliases. The new catalogue gives all 101 retail scene-table entries a provisional scene-level identity, but final `areaId` values must account for reused scenes containing distinct room instances (notably Grottos) and room connectivity. Per-room/layer time behavior must be verified; do not assume scene ID or room number alone defines an area (D-065).
- One active clock exists only for an occupied area. Later entrants adopt it; when the last participant leaves, the clock is removed. No empty-area ticking or persistence (D-063).
- `bgsDayCount` remains personal and `totalDays` is excluded from area-clock synchronization; its final schema/mask placement remains open (D-067).
- Verified shared dungeon progress uses semantic milestone IDs in `world.completion`; personal reward claims remain individual, and raw blue-warp/switch/clear unions are not allowed (D-064).
- Ambiguous legacy completion/reward flags remain local; the first safe version need not reconstruct all historical partial dungeon mechanisms. Any later recovery requires a reviewed, versioned per-dungeon converter (D-066).
- The current Anchor session admin breaks ties only for unresolved mutable WorldState fields; this does not make their saved snapshot authoritative (D-060).
- The Temple of Time transition offers connected participants a magical teleport; declining or not responding does not block the campaign-wide age change (D-061).
- Cross-campaign import is explicit, names source/destination campaigns, warns about changes, and preserves an untouched selectable backup (D-062).

No participant's PlayerState or local U/T data may be changed by reconciliation. Never reintroduce a whole-snapshot source selector.


## Small-key availability and disconnect soft-locks

1. Under D-004, the first player to collect a small key owns it personally, while the pickup location becomes unavailable to everyone else. Could this leave the rest of the party unable to progress if that player disconnects or keeps the key? Revisit whether small-key locations should be individually claimable (as maps/compasses are under D-026) or whether another recovery rule is needed. Consider dungeon key-balance/challenge implications before changing D-004. **No decision made; current D-004 remains in force.**

## Shared clock, age, and world interactions

Owner-approved behavior is recorded in D-012–D-013 and D-053–D-065:

- Participants in the same gameplay area share that area's time/day-night state; different areas may have different local times and normal SoH time rates.
- Sun's Song affects everyone in the current area and no one in another area.
- No empty-area background clock or special per-area persistence solely for empty areas or between sessions.
- Age is campaign-wide. Connected participants elsewhere receive an optional magical teleport to the Temple of Time when an age change is initiated there; declining or not responding does not block the transition (D-061).
- Proposed scene groups and active-clock lifecycle are documented in RFC-002 §4.2.

Remaining technical details: resolve scene/room-instance area identity; audit room and alternate-header TIME_SETTINGS and grouped-area rate compatibility; finalize area-clock schema/session-resume semantics; settle totalDays schema/mask placement; implement per-area Sun's Song event coalescing; preserve Epona's shared unlock and personal riding instances under D-015.

8. **Foreground resynchronization barrier (Step 3):** D-069 approves the single session-wide sequence; D-070 approves the primary/backup durability and verified-checkpoint fallback policy. The technical proposal records the canonical WorldState snapshot, active area clocks, atomic latest-snapshot replacement/resync fence, connection/session generations, coalesced newer full snapshots, and idempotent pending-event outcome resolution; it does not require an event-tail replay. Live-session resync must not re-merge stale participant mirrors; a genuinely new/recovered session uses D-039 with every eligible participant's compatible save. Current Anchor queues and legacy team-state snapshot do not implement this contract. Network callbacks must not read live game state from the network worker. Physical iOS lifecycle and Anchor networking tests remain open; Simulator evidence is not a substitute. Verify targets in [BUILD_MATRIX.md](BUILD_MATRIX.md); Linux ARM is not established by the current matrix.

9. **Reconnect grace-period duration and expiry ordering:** D-068 settles occupancy semantics: app backgrounding retains the participant's last known area occupancy; unexpected transport loss retains it only during a reconnect grace period; explicit area/session leave releases it immediately; and return/reconnect requires fresh reconciliation to current area state with no wall-clock catch-up. Still choose the grace-period duration and specify race-safe ordering when reconnect and expiry occur close together.

10. **Resolved by D-070 — coordinator outage behavior:** Use a primary coordinator plus designated durable backup. Critical shared events require durable persistence on both before official commit/broadcast; other participants remain asynchronous mirrors. If the backup is lost, try another fully caught-up candidate; if none qualifies, continue in clearly indicated degraded-durability mode under the original D-034 primary-only rule. On primary loss, fence the old term and promote only a replica that proves the relay's last accepted sequence/digest and durably flushes before promotion. If no safe replica exists, use verified-checkpoint recovery plus D-039 all-participant field-specific reconciliation, with D-060 for remaining mutable conflicts. Preserve PlayerState/U/T and start a new epoch. No separate whole-save recovery popup is planned. The policy is owner-approved; implementation details remain open.

11. **D-071 R2 reconciliation:** owner-level choices are resolved in D-072. RFC-004 now incorporates the accepted claim-set, primary-candidate, generic outcome-ledger, cross-session D-039, abandonment, in-flight backup-loss, H+1 promotion, epoch-local sequence, checkpoint identity, digest, and cache-loss rules. The host-only simulator remains a specification and has not been implemented or run. Remaining technical work is listed in the D-072 reconciliation section below; earlier owner-choice rows in RFC-004 §12 are historical and superseded.

## Collectibles and reward claims

1. Which other collectible locations are globally unique versus independently claimable by each player? *(The owner-approved A/B/C/U categories are in D-031 and RFC-001 §1.4. Remaining U entries and chest/world-mechanism coupling still require technical classification; they must not be synchronized by default.)*
2. Are there additional non-catalogue story rewards that need per-player claim records beyond the owner-approved categories in D-031? Classify any additions before adding them to a mask version.
3. How should player-specific reward presentation work when a shared dungeon/boss is already complete before a player reaches the reward location?

## Co-op settings

1. Which additional mechanics, if any, genuinely need a SoH behaviour versus Co-op behaviour option?
2. Should campaign rules be locked at campaign creation, or can the host change permitted options later? Any change must be synchronized and clearly presented to all participants.

## Durability, checkpointing, and authority

The v1 policy for questions 1–4 is owner-approved in D-034:

1. A critical event is committed only after its required data is validated and durably written on the current authoritative participant's device. When both WorldState and PlayerState change, both are committed together.
2. Critical claims and progression milestones are durably written before broadcast. Under D-070, the designated backup's durable acknowledgement is additionally required for critical shared-state changes; other participant mirrors may persist and acknowledge after receipt, and their acknowledgements do not block continued play.
3. Acknowledged critical claims and milestones have a zero-loss window. Noncritical WorldState-only changes may batch for at most 30 seconds, with earlier flushes on scene exit, explicit save, app backgrounding, or clean shutdown.
4. Version 1 uses full atomic snapshots plus a verified `.prev` copy, not a journal. The implementation must verify platform-appropriate file and directory flush/sync behavior; re-parse and rename alone are insufficient proof of power-loss durability.

Still unresolved:

5. **Resolved by D-070:** use a primary coordinator plus a designated durable backup, fenced promotion, replacement backup when possible, degraded-durability operation if no backup qualifies, and verified-checkpoint/D-039 fallback if no safe replica can be promoted. Exact protocol mechanics remain technical work.
6. Should a campaign export/import file be offered as an additional backup/recovery mechanism?
7. What exact server-side authorization is needed for selecting a world source, changing session rules, and accepting authoritative world events? The current Anchor room owner controls only client UI visibility; the relay does not enforce owner-only updates.
8. **Policy resolved by D-070:** use the best verifiable durable checkpoint plus D-039 reconciliation across all eligible compatible WorldStates; preserve PlayerState/U/T and do not select the newest or highest-revision whole save. Exact common-checkpoint verification and stale-mirror recovery remain technical work.
9. D-069/D-072 settle session-wide sequence ordering and stable event identity. Exact idempotent retry, stale-term rejection, durable outcome resolution, and transport behavior remain technical work in RFC-004.

## Platform/build distribution

1. Should macOS builds be native per architecture, or should we attempt a universal Intel + Apple Silicon output where dependencies permit it?
2. What is the minimum supported macOS version and Linux baseline?
3. For mobile, should the owner build/share an unsigned IPA, or should family members build/sign their own?
4. The desktop start page can be HTML, but actual compilation needs platform scripts. Is a one-command PowerShell/Bash build launcher acceptable?

## Testing scope

1. The four-player scenario is a required test case. Is four also the intended maximum player count, or should the architecture remain open to more?
2. Which devices are available for regular Apple Silicon Mac validation, and who can run those tests?

## D-071 R2 owner dispositions — resolved by D-072 (2026-12-15)

Claude's second independent review has been considered. The owner-level choices it raised are resolved in [D-072](DECISIONS.md#d-072--owner-disposition-of-claudes-second-feasibility-review-and-r2-design-reconciliation); they are no longer open questions: duplicate claimants are retained as a set; A9 includes a primary prepared-candidate record and a generic critical-event ledger; unresolved event evidence carries through ordinary D-039; unprovable events may be explicitly abandoned with durable tombstones and scoped resource reservations; the D-070 in-flight roll-forward and exact H+1 promotion cases are defined; checkpoint comparison is epoch-local; common checkpoint identity excludes cross-device payload-digest equality; `world.claims` is included in the semantic digest; and active relay-cache loss requires a new D-039 epoch without primary refill.

The following remain technical work, not pending owner policy:
1. Final A9 record encoding, schema versions, compatibility fingerprint, migration/copy rules, and stable claimId catalogue.
2. Event-specific consequences for abandoning an unprovable mixed action, especially any small-key debit/refund; no generic automatic rule is approved.
3. Implement and exhaustively run the host-only simulator specified by RFC-004 §§10 and 13, including conditional-liveness assumptions.
4. Prove TASK-004 Checkpoints 5 and 6: durable split-save writes, verified `.prev`, crash recovery, and platform flush semantics.
5. Prove the smallest gameplay-hook path (one small-key door plus one chest) before broad event coverage; ordinary category-B rupee/ammo/refill events remain critical meanwhile.
6. Establish one compatible desktop/iOS Shipwright source line and complete physical iOS lifecycle/reconnect testing before cross-platform protocol work. iOS/iPadOS validation was explicitly carried as a C5 acceptance limitation under D-076 and is deferred, not treated as complete.
7. Rewrite and test Anchor transport/queue/authority behavior; the existing whole-save team sync, network-worker state access, ignored partial send result, and relay volatility do not satisfy the RFC.
8. Measure finalized worst-case full snapshots against the provisional 1 MiB cap; the current ~65 KB estimate is not empirical.
9. Complete RFC-002 room/area clock mapping, scene/room alternate-header behavior, reconnect-grace timing/races, and area-clock cadence.
10. Production relay hosting, maximum roster/resource limits, and some schema/protocol compatibility details remain open. A self-hosted relay is approved for local development/testing only.

No implementation item above is authorized by D-072. The next candidate task is the deterministic host-only simulator and requires explicit authorization.


## D-076 — C5 closeout and deferred verification (2026-12-20)

- C5 is accepted at Shipwright ba543490519985e9929ac0e6e6f8bb104ea96de8 with the evidence and limitations in TASK-004_CHECKPOINT5_FINAL_REVIEW.md.
- iOS/iPadOS target compilation/device verification and in-game legacy-to-split migration are intentionally not being tested in this stage; both remain documented limitations.
- Legacy copy was runtime-tested on Linux and passed, including source preservation and destination sidecar cleanup. The in-game legacy erase action was not run and remains explicitly unverified.
- C6 is deferred until after core multiplayer and Enemy AI features are built. This is a sequencing decision, not cancellation.
- Ordinary split-format runtime writes remain disabled and migration remains default-OFF until later authorized work resolves the save-system hardening gate.
- The next development task is TASK-005 Shared Ordinary Enemy Behavior (Enemy AI).