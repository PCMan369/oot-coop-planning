# Current Task and Handoff State

> **Authority:** This file is the sole live execution-state document. Owner decisions are in DECISIONS.md; task scope and evidence live in the linked task records.

## Active task — TASK-005: Shared Ordinary Enemy Behavior (Enemy AI)

**Status: PROCESS APPROVED; READ-ONLY SOURCE AUDIT AUTHORIZED — D-076/D-077. ChatGPT implements, Claude independently reviews, ChatGPT verifies findings and fixes; formal build and runtime tests use exact-SHA gates. No TASK-005 source implementation has started.**

### Objective

Build a focused co-op ordinary-enemy feature so multiple players observe and interact with one logical enemy instance, including spawn/despawn, health/damage, death, authority, and area entry/exit behavior. The next step is a read-only source audit and a small two-client vertical-slice design.

Task plan: [TASK-005_SHARED_ENEMY_AI.md](TASK-005_SHARED_ENEMY_AI.md). Execution workflow: [TASK-005_EXECUTION_PLAN.md](TASK-005_EXECUTION_PLAN.md). Roadmap alignment: Phase 6, Shared Ordinary Enemies.

### Immediate next action

Perform the read-only source audit described in TASK-005_EXECUTION_PLAN.md: verify live pins/branch heads; trace candidate enemy actor lifecycle and current Anchor dispatch/threading; compare viable first enemies; then return with a minimal two-client vertical-slice design and exact source-base recommendation. No source edits until the owner approves that design.

### Active boundaries

- Keep the first slice limited to ordinary enemies; bosses/minibosses remain later work.
- Prefer existing SoH debug/warp tools and a lightweight two-client setup; do not build a large test framework.
- Do not assume every client should simulate authoritative AI. Determine the authority model from the source audit.
- Do not enable normal split-format runtime writes or migration. C5 is accepted, but the C6 gate remains in force.
- C6 is deferred until after the core multiplayer and Enemy AI feature milestones are built; it is not canceled.
- No source edits, protocol changes, or broad network redesign until the TASK-005 audit/design is reviewed and its implementation stage is authorized.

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
- Owner decisions: [DECISIONS.md](DECISIONS.md), D-076.
- Project sequence: [ROADMAP.md](ROADMAP.md).
- Handoff rules: [AI_HANDOFF.md](AI_HANDOFF.md).