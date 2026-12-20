# TASK-005 — Shared Ordinary Enemy Behavior (Enemy AI)

**Status: PLANNING / READ-ONLY SOURCE AUDIT AUTHORIZED — D-076/D-077 (2026-12-20). No Enemy AI source implementation, build, or runtime test has started.**

**Execution process:** [TASK-005_EXECUTION_PLAN.md](TASK-005_EXECUTION_PLAN.md) — ChatGPT implements, Claude independently reviews, ChatGPT verifies findings and fixes, then exact-SHA build and bounded runtime testing.

Build the first practical co-op enemy feature so an ordinary enemy behaves as one shared world entity for all players in the same gameplay area. This corresponds to Phase 6, Shared Ordinary Enemies, in ROADMAP.md.

## 2. Initial feature scope

The first implementation should focus on a small, representative ordinary enemy set, not the full enemy catalogue. The source audit must determine which parts of enemy behavior can be authoritatively simulated and which state needs replication.

Candidate shared state and behavior:

- Stable identity for an enemy instance within the shared world/area.
- Spawn and despawn state.
- Health, damage application, and death state.
- Essential actor state needed for other clients to render and interact with the same encounter.
- Clear authority for accepting damage/outcomes and protection against duplicate damage events.
- Correct behavior when another participant enters or leaves the area while an enemy is active.

Do not assume all clients should independently run authoritative AI. Audit the existing actor update, collision, damage, and scene lifecycle paths first; choose a narrow authority/replication model from the code evidence.

## 3. Candidate first vertical slice

After source audit, select one ordinary enemy and one test area and use two clients/instances. The intended proof is:

1. Both clients refer to the same logical enemy instance.
2. An attack from one client produces one accepted damage outcome, not duplicated damage.
3. Both clients observe consistent health and death/despawn.
4. A participant entering after the encounter begins receives the current enemy state.
5. Leaving/re-entering does not create a duplicate enemy or resurrect an already-defeated instance.

This is a candidate slice; finalize the exact enemy, scene, protocol messages, and pass criteria only after inspecting the current source and existing networking path.

## 4. Required discovery before implementation

- Verify current Shipwright, Anchor, libultraship, and HarkinianPad source pins and branch heads. Do not assume the old TASK-004 branch is the correct base for TASK-005.
- Trace representative enemy spawn, actor identity, update/AI, collision, damage, health, death, room/scene teardown, and respawn behavior in Shipwright.
- Trace the current Anchor message/event path and identify game-thread versus network-thread ownership. Network callbacks must not read or mutate live game state unsafely.
- Identify how clients represent a shared gameplay area and how late entrants/reconnects receive state.
- Propose the smallest state schema/message contract and a low-effort repeatable two-client test using existing debug/warp tools.
- Identify whether any required shared state needs persistence. Do not silently depend on normal split-save runtime writes while the C5/C6 gate remains in force.

## 5. Boundaries

- Keep bosses and minibosses out of the first ordinary-enemy slice unless a later task explicitly expands scope.
- Do not broaden into full dungeon mechanics, shared clocks, general WorldState merge, or production relay/failover work.
- Do not enable normal split-format save writes or migration. C6 remains deferred until after core multiplayer and Enemy AI milestones are built.
- Avoid building a large debug framework. Prefer existing SoH developer tools and a minimal repeatable two-client setup.
- Keep player-owned inventory/reward state separate from shared enemy/world state.
- No changes to source repositories until the source audit, narrow design, and implementation scope are reviewed and authorized under the task's stage gates.

## 6. Initial acceptance direction

The first milestone is a demonstrated shared ordinary-enemy encounter with two clients: one logical enemy identity, one authoritative damage/death outcome, consistent state on both clients, and no duplicate/resurrected enemy on area re-entry. Expand enemy types and edge cases only after this slice is stable.

Detailed scenario coverage and implementation-stage approvals will be added after the source audit. This task does not reopen or alter D-076.

## 7. Approved build/review/test workflow

The owner approved the following responsibility split under D-077:

- ChatGPT builds the implementation in small increments.
- Claude independently reviews a frozen exact SHA and its evidence.
- ChatGPT checks each Claude conclusion against the actual source and requirements, then makes justified in-scope fixes.
- Formal compile/full build occurs after review/fixes stabilize; two-client runtime tests occur only after the exact build succeeds.
- The owner reviews the evidence and accepts each feature milestone.

See TASK-005_EXECUTION_PLAN.md for detailed phases, the proposed source baseline, test matrix, and approval gates. The current authorization covers planning and read-only source audit only.