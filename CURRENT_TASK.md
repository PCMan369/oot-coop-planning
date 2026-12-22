# Current Task and Handoff State

> **Authority:** This file is the sole live execution-state document. Owner decisions are in DECISIONS.md; task scope and evidence live in the linked task records.

## Active task — TASK-005: Shared Ordinary Enemy Behavior (Enemy AI)

**Status: New implementation candidate `task-005-auto-discovery-handoff` at `a0d80689a128a56cecef766b01969944a965ecfa` implements the approved pause, authority-continuity, and automatic red-Tektite discovery design. Static source-consistency checks passed. This candidate has NOT been built or runtime-tested. The earlier `task-005-tektite-corrections` candidate at `b68a18c` remains the latest build/runtime-verified source.**

### Objective

Build a focused co-op ordinary-enemy feature so multiple players observe and interact with one logical enemy instance, including spawn/despawn, health/damage, death, authority, and area entry/exit behavior.

Task plan: [TASK-005_SHARED_ENEMY_AI.md](TASK-005_SHARED_ENEMY_AI.md). Execution workflow: [TASK-005_EXECUTION_PLAN.md](TASK-005_EXECUTION_PLAN.md). Phase A audit: [TASK-005_SOURCE_AUDIT_REPORT.md](TASK-005_SOURCE_AUDIT_REPORT.md). Phase B scope and progress: [TASK-005_IMPLEMENTATION_SCOPE.md](TASK-005_IMPLEMENTATION_SCOPE.md). Coordinated authority-continuity and auto-discovery plan: [TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md](TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md). First review packet: [TASK-005_CLAUDE_REVIEW.md](TASK-005_CLAUDE_REVIEW.md). Updated frozen review packet: [TASK-005_CLAUDE_REVIEW_2.md](TASK-005_CLAUDE_REVIEW_2.md). Roadmap alignment: Phase 6, Shared Ordinary Enemies. Enemy behavior inventory and proposed primary classifications: [ENEMY_BEHAVIOR_CATALOG.md](ENEMY_BEHAVIOR_CATALOG.md).

### Phase A outcome

- Verified live Shipwright, HarkinianPad, libultraship, Torch, and Anchor refs on 2026-12-20.
- Confirmed the accepted C5 Shipwright SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8` is 42 commits ahead and 0 behind the Anchor/iOS source SHA. It is the preferred base, subject to G1 approval.
- Evaluated the generic Actor-level sync proposal. Recommended one generic EnemySyncManager/ObjectExtension core with narrow opt-in actor adapters; not separate per-enemy network systems.
- Traced Actor spawn/indexing, update, collision damage, defeat/kill, Anchor game-thread packet handling, area metadata, late-join behavior, and relay team routing.
- Identified an existing potential data race: network-thread Anchor::OnIncomingJson reads the clients map while game-thread packet handlers update it.
- Recommended first candidate: one red Tektite on Death Mountain Trail (scene 96); exact room and static ActorListIndex to be confirmed from the local debug actor listing.
- Proposed session-only enemy snapshots/tombstones and sequenced damage/state events. Do not reuse UPDATE_TEAM_STATE for enemy state; it merges SaveContext/player-owned fields.
- Full findings, source paths, protocol sketch, candidate comparison, limits, and G1 decisions are in the Phase A report.

### Phase A / G1 outcome

The owner approved the five G1 design items under D-078. Remote Shipwright branch [task-005-shared-enemy-ai](https://github.com/PCMan369/Shipwright/tree/task-005-shared-enemy-ai) was created at exact base SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`.

### Phase B implementation status

The owner authorized Phase B under D-079. The baseline prototype at `d904f0c3fa23ce0e89430d22331d9728d8db08c6` remains the original two-client proof. The corrective candidate is on [task-005-tektite-corrections](https://github.com/PCMan369/Shipwright/tree/task-005-tektite-corrections) at `b68a18c8e6a0c74c68015afdd70e62429480912a`; both CachyOS systems completed full `soh` builds successfully. Two-client runtime testing passed remote health damage and knockback in both authority directions. The report is [TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md](TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md). H2 collision isolation, H3 hammer-distance, and H4 off-camera/culling runtime checks remain open. The baseline branch remains untouched.

### Immediate next action

The owner approved [TASK-005_PROTOCOL_AND_DISCOVERY_DESIGN_PROPOSAL.md](TASK-005_PROTOCOL_AND_DISCOVERY_DESIGN_PROPOSAL.md) on 2026-12-22 and authorized implementation. The resulting source candidate is on [`task-005-auto-discovery-handoff`](https://github.com/PCMan369/Shipwright/tree/task-005-auto-discovery-handoff) at exact HEAD `a0d80689a128a56cecef766b01969944a965ecfa`. Detailed implementation and verification status: [TASK-005_IMPLEMENTATION_CANDIDATE_2026-12-22.md](TASK-005_IMPLEMENTATION_CANDIDATE_2026-12-22.md).

Implemented in the candidate:
- Pause-only `PLAYER_UPDATE` signaling from the existing pause-menu hook, plus pause persistence through `UPDATE_CLIENT_STATE` / `ALL_CLIENT_STATE` so late joiners receive paused status.
- Paused players are excluded from shared AI target selection and remote enemy-contact collision/damage. Resume publishes the active state again.
- Same-area authority takeover uses a monotonically increasing authority term, the existing area epoch, and a portable red-Tektite action/animation checkpoint. Receivers reject lower/equal-term authority state.
- Static red Tektites are automatically registered by scene/room/actor-list identity. Red Tektites spawned by supported `EnEncount1` Tektite spawners receive authority-issued dynamic IDs; followers suppress independent spawns and reconcile the authoritative child/counters.
- Live enemy state is retained when actors are destroyed as part of an area teardown, avoiding a false removal tombstone during authority departure.

**Verification status:** static source-consistency checks passed, including removal of the prototype scene/room/actor-index CVar pin from the manager. No full game build, standalone host-test run, or runtime test has been performed on this new SHA. Do not treat it as build-verified. The prior `b68a18c` candidate's two-direction health-damage/knockback test remains valid only for that prior SHA.

Next gates:
1. Inspect the local working tree before switching branches; preserve any local work. Build the new exact SHA on both CachyOS systems and run `enemy_sync_tests`.
2. After builds pass, run the focused two-client matrix: authority pause/resume; authority room departure and disconnect; former-authority return; follower pause while hit-flashing and while not hit-flashing; automatic static Tektite discovery in different rooms/scenes without CVars; dynamic EnEncount1 child spawn/no-duplicate/counter behavior; late join; death/removal across handoff; single-player/no-peer fallback; and the still-open H2–H4 collision, hammer-range, and off-camera cases.
3. Fix failures and retest on a frozen SHA. Only then send one read-only Claude review packet. Do not spend Claude review budget on this unbuilt candidate.

The tested baseline and previous corrective branches remain unchanged. The follower-only red-Tektite shadow defect remains low-priority and deferred.

### Active boundaries

- Keep the first slice limited to ordinary enemies; bosses/minibosses remain later work.
- Prefer existing SoH debug/warp tools and a lightweight two-client setup; do not build a large test framework.
- Do not assume every client should simulate authoritative AI. Use one area authority, but it must be safely re-elected when the current authority leaves/disconnects; a remaining area member must not be left with a frozen enemy.
- Do not enable normal split-format runtime writes or migration. C5 is accepted, but the C6 gate remains in force.
- C6 is deferred until after the core multiplayer and Enemy AI feature milestones are built; it is not canceled.
- Keep player-owned inventory and reward state separate from shared enemy/world state.
- Keep current corrective changes limited to the Tektite prototype. The owner has confirmed that authority departure or local pause must not freeze an encounter for unpaused teammates, paused players must not remain active combat targets, and manual scene/room/actor-index CVar setup must be replaced by automatic discovery/identity/registration before adding enemy types. Coordinate those designs; any material new packet contract or broader network redesign must be separately reviewed. Builds and runtime tests must be tied to an exact frozen SHA; inspect the owner's working tree before any local checkout or build.

## Completed task — TASK-004 Checkpoint 5: SaveManager split-save integration

**Status: COMPLETE / ACCEPTED WITH DOCUMENTED LIMITATIONS under D-076 (2026-12-20).**

- Accepted Shipwright source: PCMan369/Shipwright, branch task-004-split-save, exact SHA ba543490519985e9929ac0e6e6f8bb104ea96de8.
- D-075 Stage 1: expanded host suite 5/5 passed.
- D-075 Stage 2: targeted syntax-only compilation 29/29 passed.
- D-075 Stage 3: full Linux build/link passed at 7a730c5; after the final modal viewport fix, the changed translation unit passed syntax-only compilation and the executable was incrementally rebuilt/relinked at ba54349.
- Linux runtime: M2 uncertain-write warning/fail-closed and fresh-session reclassification passed; M3b startup warning/modal passed; independent legacy-slot loads, partial-save sibling/slot preservation, new-slot save/reload, and legacy copy/source/destination-sidecar checks passed.
- The in-game legacy erase action was not run. This is recorded as unverified, not passed.
- iOS/iPadOS compilation and device/runtime validation were not performed; legacy-to-split migration was not executed. Both are accepted C5 limitations.
- Full review packet: [TASK-004_CHECKPOINT5_FINAL_REVIEW.md](TASK-004_CHECKPOINT5_FINAL_REVIEW.md). Detailed evidence: [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) and [BUILD_HISTORY.md](BUILD_HISTORY.md).

### C5/C6 safety boundary

- C5 acceptance is not a durability certification or production-readiness claim.
- Normal split-format runtime writes remain disabled; split-format slots remain read-only during ordinary gameplay.
- Migration remains developer-only and default OFF.
- C6 recovery/durability/failure-injection/atomic split-copy/concurrency work is deferred until after core multiplayer and Enemy AI milestones.
- C5 source remains on its feature branch. No PR or merge has been created or authorized.

## Source and project references

- Source: [Shipwright task-004-split-save at ba54349](https://github.com/PCMan369/Shipwright/tree/ba543490519985e9929ac0e6e6f8bb104ea96de8).
- Owner decisions: [DECISIONS.md](DECISIONS.md), D-076 and D-077.
- Project sequence: [ROADMAP.md](ROADMAP.md).
- Handoff rules: [AI_HANDOFF.md](AI_HANDOFF.md).