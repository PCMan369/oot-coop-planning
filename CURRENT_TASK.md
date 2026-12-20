# Current Task and Handoff State

> **Authority:** This is the sole live execution-state document. It records the active task, checkpoint, current evidence, blockers, and next action. Owner policy remains in [DECISIONS.md](DECISIONS.md); task scope and acceptance requirements remain in the applicable approved plan.

## Active task — TASK-004 Checkpoint 5: SaveManager split-save integration

**Status: IN PROGRESS — M2/M3b owner policy approved; implementation and verification pending. Playable-build priority elevated. C5 is not accepted.**

### Source identity and authorization

- Planning repository: `PCMan369/oot-coop-planning`, branch `main`.
- Source repository: [`PCMan369/Shipwright`](https://github.com/PCMan369/Shipwright), branch `task-004-split-save`.
- Accepted Checkpoint 4 baseline: `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- Current C5 source tip: `73aa12b5ea9184121d2a2c57901544e66910e72c` (21 commits ahead, 0 behind the accepted baseline; 14 changed paths).
- C5 implementation was explicitly authorized by the owner on 2026-12-15. See [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) and D-036/D-040–D-052 in [DECISIONS.md](DECISIONS.md).

### Scope and hard boundaries

C5 remains limited to the approved SaveManager split-writer, synchronous commit/admission barrier, conservative developer-only migration, preservation of legacy sibling/partial-save sections, safe copy/erase semantics, host-only tests, and targeted syntax compilation where available.

- Ordinary runtime split-slot writes remain disabled. The newly added split-aware candidate builder is host-test-only and is not called by normal runtime paths.
- Migration remains developer-only and default OFF.
- Preserve the current schema/mask. Do not implement D-039 merge behavior or A9 fields.
- Do not modify Anchor relay/network/protocol, HarkinianPad, libultraship, gameplay hooks, or unrelated files.
- C6 recovery/durability and expanded recovery testing remain separately unauthorized.
- Do not start a full game build, link, launch, or runtime integration test without separate owner approval.
- Do not create a PR or merge without explicit owner approval.

### Review resolution and acceptance checklist

- [x] Independent C5 review received and checked against exact reviewed source `5b0a22d` and the approved plan.
- [x] M1: cache slot identity is invalidated before load; a candidate block is installed only after successful parse/classification.
- [x] L2: save-handler mutations run transactionally and roll back the cached JSON if a handler throws.
- [x] L3: vanilla legacy and split candidates pass `ExtractSlotMetaFromContainer` before replacement.
- [x] M3a: split-aware full/partial candidate construction is implemented in `save_codec/SplitSaveTestWriter.cpp`, which is included only by the standalone host-test CMake target and not by the game CMake source list; runtime split writes remain gated.
- [x] M3b owner policy approved (D-074; not owner-verified): keep migration developer-only/default OFF and add clear pre-migration and post-success warnings that migrated slots are read-only in this version.
- [ ] Implement and test the M3b warnings; do not enable normal runtime split writes.
- [x] M2 owner policy approved (D-074; not owner-verified): retain fail-closed behavior on INDETERMINATE legacy writes and add an explicit user-visible uncertain-save / writes-blocked warning.
- [ ] Implement and test the M2 user-visible warning and SaveManager-level fail-closed policy.
- [x] L1 resolution recorded: reuse an existing backup only when it is independently valid, supported vanilla legacy data and passes startup metadata extraction; never overwrite it and do not require it to equal a newer current legacy snapshot.
- [x] L5 hardening: compile-time slot-count assertion and gate/saveMtx lock-order comment added.
- [ ] Run the expanded standalone host suite at the current source tip.
- [ ] Rerun selected syntax compilation against current source tip `73aa12b`, including the newly added `SaveFileStorage.cpp`.
- [ ] Record owner-run results and obtain owner acceptance before treating C5 as complete.

### Latest verified evidence

- **Previous standalone host tests:** 4/4 passed at source revision `63388ae9ebfad9a675e8691e772124c80cd6a794` (codec golden, slot golden, write gate, atomic file). These do not compile or exercise SaveManager integration.
- **Previous targeted syntax compile:** 28/28 selected translation units passed at earlier source revision `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, using generated project compile commands and GCC 16.2.1. This included `SaveManager.cpp`, `AtomicSaveFile.cpp`, and direct `SaveManager.h` consumers.
- **New coverage added but not yet run:** `save_file_storage_test` now covers M1/L2 cache failure and rollback, partial sibling preservation, L3 invalid metadata rejection for both legacy and split candidates before replacement, host-only full/partial split candidate construction and identity/sibling preservation, M2 typed INDETERMINATE behavior for a legacy replacement, and L1 valid older-backup reuse plus invalid-backup refusal. The standalone suite now has five tests when configured with `OOT_GOLDEN_DIR`.
- `SaveFileStorage.cpp` is included in both the standalone host target and the game source list. No object generation, linking, full-game build, or runtime integration was performed for the new source changes.
- The new host test and syntax compile have **not** yet been run at `73aa12b`. No new CI status checks are present for that commit.
- [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) and [BUILD_HISTORY.md](BUILD_HISTORY.md) contain detailed implementation and test evidence.

### Latest checkpoint — 2026-12-19

Claude's review was performed against `5b0a22d`, before the follow-up source commits. The source branch was still at that reviewed revision when the review was received; the later planning-document migration/cleanup did not alter Shipwright source.

Follow-up implementation commits:
- `80925eca0caa8a28bd71091965cfd663adece4be` — transactional cache operations, host-testable storage/migration validation, metadata validation and isolated split candidate writer/tests.
- `51fb1ebe18fd4be16d1ca844b3e679879a5f4553` — adds the storage source to the game target, removes an unused helper, adds the slot-count assertion and lock-order documentation.
- `73aa12b5ea9184121d2a2c57901544e66910e72c` — preserves split-only campaign metadata in the host writer and extends its regression tests.

### Priority and deferred work

**Immediate priority:** complete the owner-approved M2 and M3b user-facing behavior, then move toward a playable build with the smallest necessary verification path. The owner explicitly prefers practical play/testing feedback over resolving speculative save-sharing concerns in advance.

**Deferred from Claude's re-review:** correct the host-only writer's `world.revision` increment semantics against RFC-001; add SaveManager-level M2 policy coverage; add split-copy identity and erase-versus-queued-save race tests; clarify/revisit migration backup-created-but-verification-failed retry handling; confirm update semantics for split-only `completion` and `gsConsumed`; and assess the cost of deep-copying the full JSON save block during mutation. These are recorded for later, not immediate blockers to the M2/M3b warning work unless implementation exposes a direct dependency.

**Next exact action:** implement M2's explicit uncertain-save warning and M3b's pre-/post-migration read-only warnings without changing the fail-closed policy, migration default, or runtime split-write gate. Then run the focused host tests and targeted syntax compilation at the current source tip. Follow D-075 staged approval gates: after M2/M3b implementation/source review, ask separately before the expanded host suite, targeted syntax-only compilation, full game build/link, launch/runtime checks, final C5 acceptance, PR creation, and merge. Fix definite blockers; defer theoretical or unproven concerns. Keep C6 and normal runtime split writes unauthorized. Stop and reconcile unexpected local modifications rather than resetting or overwriting them.

---

## Related authoritative records

- [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) — approved scope, design constraints, and C5/C6 acceptance requirements.
- [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) — implementation details, review history, and verification evidence.
- [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) — accepted C4 owner build/runtime evidence.
- [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md) — paper-only D-039 constraints; no merge implementation is authorized by this task.
- [DECISIONS.md](DECISIONS.md) — authoritative owner decisions and authorization boundaries.


### Owner direction update — 2026-12-19

D-074 records owner approval of the M2 and M3b policy, explicitly **not owner-verified**. M2 remains fail-closed and needs a visible uncertain-save warning. M3b remains developer-only/default OFF and needs clear pre-migration and post-success read-only warnings. The owner has reprioritized the task toward a playable build quickly; the additional theoretical findings listed above are deferred for later review rather than expanded into the immediate scope.


### Staged verification approvals — D-075 (2026-12-19)

The owner wants to complete the planned checks and continue toward a playable build. This is not blanket authorization. Request explicit approval separately before each main stage: (1) expanded standalone host tests, (2) targeted syntax-only compile at the current source tip, (3) full game build/link, (4) launch and limited runtime/playability checks, (5) final C5 acceptance, and (6) PR creation and merge separately. At each stage present exact source SHA, scope, risks/limitations and blocker criteria.

Fix findings shown by evidence to be definite blockers to the next step or playable path. Defer theoretical, conditional or unproven concerns unless they create a concrete safety risk. Stop before any test that may endanger real saves; use disposable copies/sanitized fixtures where possible. Do not silently expand C5 scope to resolve an out-of-scope issue. C6 and normal runtime split-save writes remain unauthorized. See D-075 and the approval addendum in TASK-004_SAVE_MANAGER_PLAN.md.
