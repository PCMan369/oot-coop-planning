# Current Task and Handoff State

> **Authority:** This file is the sole live execution-state document. Owner decisions are in DECISIONS.md; task scope and evidence live in the linked task records.

## Active task — TASK-005: Shared Ordinary Enemy Behavior (Enemy AI)

**Status: BASELINE TEKTITE PROTOTYPE BUILT/RUNTIME-TESTED at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`; H1–H4 corrective patch drafted on `task-005-tektite-corrections` at `b68a18c8e6a0c74c68015afdd70e62429480912a`. 63-assertion host suite passes; independent review, candidate game builds and runtime tests remain pending. Authority departure must also be fixed before completing this slice.**

### Objective

Build a focused co-op ordinary-enemy feature so multiple players observe and interact with one logical enemy instance, including spawn/despawn, health/damage, death, authority, and area entry/exit behavior.

Task plan: [TASK-005_SHARED_ENEMY_AI.md](TASK-005_SHARED_ENEMY_AI.md). Execution workflow: [TASK-005_EXECUTION_PLAN.md](TASK-005_EXECUTION_PLAN.md). Phase A audit: [TASK-005_SOURCE_AUDIT_REPORT.md](TASK-005_SOURCE_AUDIT_REPORT.md). Phase B scope and progress: [TASK-005_IMPLEMENTATION_SCOPE.md](TASK-005_IMPLEMENTATION_SCOPE.md). First review packet: [TASK-005_CLAUDE_REVIEW.md](TASK-005_CLAUDE_REVIEW.md). Updated frozen review packet: [TASK-005_CLAUDE_REVIEW_2.md](TASK-005_CLAUDE_REVIEW_2.md). Roadmap alignment: Phase 6, Shared Ordinary Enemies. Enemy behavior inventory and proposed primary classifications: [ENEMY_BEHAVIOR_CATALOG.md](ENEMY_BEHAVIOR_CATALOG.md).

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

The owner authorized Phase B under D-079. After the original authority-only target limitation was rejected, the Tektite implementation was revised under the single-player/independent-encounter requirement recorded in D-080. The current implementation is committed on [task-005-shared-enemy-ai](https://github.com/PCMan369/Shipwright/tree/task-005-shared-enemy-ai) at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`. Both CachyOS systems completed full `soh` builds; standalone EnemySyncProtocol host tests passed; and a two-client runtime test confirmed shared Tektite targeting, movement/state, and enemy damage/death synchronization. A focused follow-up reproduced H1: the remote player receives the hit reaction but loses no health. Engine-source review confirmed H1, H3 and H4 mechanics for the tested revision; H2's broad collision acceptance is also a confirmed scope issue. The authority-camera and hammer runtime cases remain untested. No source changes have been made since the tested commit. See [TASK-005_CLAUDE_REVIEW_3.md](TASK-005_CLAUDE_REVIEW_3.md), [TASK-005_CLAUDE_REVIEW_4.md](TASK-005_CLAUDE_REVIEW_4.md), and the corrective-pass section in [TASK-005_IMPLEMENTATION_SCOPE.md](TASK-005_IMPLEMENTATION_SCOPE.md). Candidate branch `task-005-tektite-corrections` is at `b68a18c8e6a0c74c68015afdd70e62429480912a`; the baseline branch remains untouched.

### Immediate next action

Have Claude perform the read-only independent review in [TASK-005_CLAUDE_REVIEW_4.md](TASK-005_CLAUDE_REVIEW_4.md) against exact candidate SHA `+candidate+` on `task-005-tektite-corrections`. The standalone EnemySyncProtocol host suite passes 63 assertions with GNU C++ 14.2.0 and warnings-as-errors, but the candidate `soh` game target has not been built and H1–H4 corrective runtime tests have not been run. Claude must not modify source. ChatGPT will independently check the review findings, then we will make justified fixes, rebuild on both CachyOS systems, and rerun the focused two-client acceptance matrix in the scope document.

The authority-departure freeze is now a confirmed required functional issue under D-083: the remaining player must be able to continue the same encounter after the authority leaves/disconnects. It is the next functional task after H1–H4 and must be fixed before the Tektite slice is declared complete. Keep authority handoff bounded to the active encounter; do not begin automatic discovery implementation or add another enemy type yet. Automatic discovery/identity/registration remains a prerequisite to expansion under D-082. The low-priority shadow-height cleanup remains deferred.

The tested baseline branch `task-005-shared-enemy-ai` at `d904f0c3fa23ce0e89430d22331d9728d8db08c6` remains unchanged. Before any local branch checkout/build, inspect the owner's working tree and submodule pins; do not overwrite local work.

### Active boundaries

- Keep the first slice limited to ordinary enemies; bosses/minibosses remain later work.
- Prefer existing SoH debug/warp tools and a lightweight two-client setup; do not build a large test framework.
- Do not assume every client should simulate authoritative AI. Use one area authority, but it must be safely re-elected when the current authority leaves/disconnects; a remaining area member must not be left with a frozen enemy.
- Do not enable normal split-format runtime writes or migration. C5 is accepted, but the C6 gate remains in force.
- C6 is deferred until after the core multiplayer and Enemy AI feature milestones are built; it is not canceled.
- Keep player-owned inventory and reward state separate from shared enemy/world state.
- Keep current H1–H4 corrections limited to the approved Tektite prototype. The owner has separately confirmed that authority departure must not freeze the remaining player's encounter; implement bounded authority continuity after H1–H4. Any new packet contract or broader network redesign must be separately reviewed. Builds and runtime tests must be tied to an exact frozen SHA; inspect the owner's working tree before any local checkout or build.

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