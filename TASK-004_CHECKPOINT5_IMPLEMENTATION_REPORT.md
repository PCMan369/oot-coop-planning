# TASK-004 Checkpoint 5 — implementation and review report

**Date:** 2026-12-19  
**Status: C5 ACCEPTED WITH DOCUMENTED LIMITATIONS under D-076 (2026-12-20).** Implementation is on `PCMan369/Shipwright` branch `task-004-split-save` at exact accepted source tip `ba543490519985e9929ac0e6e6f8bb104ea96de8`. The full Linux build passed at `7a730c5`; after the two-line modal viewport fix, the changed translation unit passed syntax-only compilation and the existing executable was incrementally rebuilt/relinked at `ba54349`. Current tip is `ba543490519985e9929ac0e6e6f8bb104ea96de8`, 26 commits ahead and 0 behind the accepted Checkpoint 4 baseline (17 changed paths). Stages 1–3 passed at `7a730c5` (5/5 host tests, 29/29 syntax checks, full Linux build/link). At `ba54349`, the modal translation unit passed syntax-only compilation, the incremental Linux build/link passed, and the focused runtime retest confirmed the M3b warning appears in the game window, OK dismisses it, and gameplay remains responsive. The M2 uncertain-write warning and same-session fail-closed behavior have since passed an owner-run Linux runtime test at exact source SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8` using a disposable iPad-originated legacy save and a one-shot sandbox-only directory-`fsync` failure. The fresh-session reclassification/recovery follow-up has also passed on the tested Linux runtime; iOS/iPadOS validation remains outstanding. C5 remains unaccepted; no PR or merge exists.

## Baseline and input package

- Target repository/branch: PCMan369/Shipwright, task-004-split-save.
- Required baseline: 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- The owner supplied Shipwright-C5-source.zip after confirming that branch and HEAD locally. The archive contained 2,762 entries under Shipwright/, no .git directory, no ROM/assets/build paths, and neither of the owner's untracked paths (SoHTimeSplitData.json or mods/).
- Work was performed against an untouched extraction of that source package. The package itself and the owner's local untracked files were not modified.

## Draft source changes

The first nine commits published the initial nine-file implementation. Five follow-up commits then updated `SaveManager.cpp`, `SaveManager.h`, and `SaveWriteGateTest.cpp` directly in the repository:

- Added save_codec/SaveWriteGate.h and tests/SaveWriteGateTest.cpp. The gate supplies a linearized admission callback, monotonically increasing sequence tokens, slot generations, and an RAII barrier that closes admission while existing work drains. The test exercises queue-registration versus barrier ordering, generation invalidation, and stale-token behavior.
- Added save_codec/AtomicSaveFile.h/.cpp and tests/AtomicSaveFileTest.cpp. The helper distinguishes NOT_COMMITTED, COMMITTED and INDETERMINATE. It writes and syncs a temporary file, atomically replaces the target where supported, syncs the parent directory on POSIX, and verifies read-back bytes. Windows uses _commit and MoveFileExW with replace/write-through flags. Switch/Wii U remain on their prior writer; migration and split-copy are disabled/refused there.
- Updated save_codec/CMakeLists.txt and soh/CMakeLists.txt to build the isolated tests and include the atomic helper in the game target.
- Updated soh/soh/SaveManager.h/.cpp to capture serialized snapshots and metadata on the caller thread, register immutable requests inside the admission gate, reject stale requests, preserve legacy sibling/partial sections, and expose a synchronous barrier/commit path.
- Added a developer-only SplitSaveMigration CVar read with default OFF. The migration path is vanilla-only, verifies a non-overwritten .pre-split.bak, uses the existing v1 ownership codec, and checks split/recombine canonical parity. It stages the current legacy image before attempting the split replacement so a pre-replacement split failure leaves a current legacy main save.
- Kept normal split-slot runtime writes disabled. Split-format copying validates the source, assigns a new player.playerId while retaining campaign.id and other sections, and atomically replaces the destination. Erase drains admitted work, invalidates the slot generation, removes the three known sidecars and main file, and leaves timestamped quarantine .bak files alone.
- OnSaveFile notifications are queued by the worker and dispatched from the game-frame hook, avoiding execution of consumers that inspect live game state on the save worker.

No Anchor, HarkinianPad, libultraship, relay/network, wire protocol, gameplay hook implementation, D-039 merge engine, mask table or schema version was changed.

## Verification performed

- Configured the standalone save_codec CMake project. CMake reported that the nlohmann_json development package is unavailable, so the ownership codec and slot-classifier targets were disabled. The planning-repository golden fixture directory was not available in this workspace either.
- Built the isolated targets with the CMake warning flags enabled (-Wall -Wextra -Wpedantic -Werror).
- CTest: save_write_gate_test PASS; atomic_save_file_test PASS. Result: 2/2 passed.
- The atomic-file test also checks that a committed legacy stage remains readable when the subsequent split replacement fails before replacement.
- The uploaded nine-file patch was applied and all nine final paths were fetched back from GitHub. The initial patch was checked for trailing whitespace before publication.
- Generated a unified patch and tested it against a fresh extraction of the uploaded baseline. The patch dry-run succeeded; after applying it, all nine changed files matched the local working tree byte-for-byte.

## Not verified / remaining work

- The owner syntax-compiled 28 selected translation units at the current C5 source revision using GCC 16.2.1 and the generated Shipwright compile commands. `SaveManager.cpp`, `AtomicSaveFile.cpp`, and all selected C/C++ translation units directly including `SaveManager.h` passed (BH-004). No object generation, linking, or full-game build was performed.
- The standalone C++ ownership-codec and slot-classifier CTest golden suites have since passed on the owner's CachyOS host (see the 2026-12-17 test record below). Python golden-vector parity and supplied-save test runs remain unperformed.
- SaveManager integration cases remain untested here: actual metadata equivalence, fileType refusal gates, sibling/partial-save preservation, migration backup failure handling, split-copy identity/sidecar behavior, erase-versus-queued-save, and runtime save/load behavior.
- Owner-run CachyOS checks now include the 4/4 standalone host-test run at `63388ae` and 28/28 targeted syntax compilation at `a5bc9ce`. No C5 full-game build or runtime integration test has been run. No durability or power-loss guarantee is claimed; filesystem behavior still needs platform/device verification.
- Checkpoint 6 recovery work (.prev recovery, corruption-only fallback/quarantine, platform durability certification and its expanded failure matrix) remains outside this implementation and is not authorized.
- The implementation is now committed to Shipwright branch `task-004-split-save` in 15 WIP commits after baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488`; current tip is `5b0a22de81e371cf2ef9360b3bec83679dacf656`. No PR or merge was created.

## Deliverables and exact next action

The published branch is based on the exact accepted baseline above. The owner's MacBook checkout was safely fast-forwarded to `63388ae`; the pre-sync draft remains preserved in a stash and was not reapplied. A separate clean sparse checkout on CachyOS passed all four standalone host tests at `63388ae`. The owner then created a full Linux checkout at `a5bc9ce` and syntax-compiled 28 selected translation units using the generated project compile commands; all 28 passed, including `SaveManager.cpp`, `AtomicSaveFile.cpp`, and C/C++ files that include `SaveManager.h`. No object generation or link was performed. Continue reviewing remaining C5 integration cases and source-level behavior before treating Checkpoint 5 as review-ready. Keep ordinary runtime split writes disabled and migration default OFF throughout review.


## MacBook source review — 2026-12-16

- A concrete C compilation blocker was found: `SaveManager.h` is included by C translation units including `z_play.c`, `z_sram.c`, and file-select sources, but the draft included `AtomicSaveFile.h` and `SaveWriteGate.h` before the existing `#ifdef __cplusplus`. Those headers include C++-only standard library headers. An incremental correction patch moves both includes inside the C++ guard.
- The review correction also removes the atomic helper's nested `.pre-split.bak.temp` staging file during sidecar cleanup and keeps assert-based test checks enabled in Release configurations.
- The incremental correction patch applies cleanly to the C5 draft. The standalone Release-configured Linux tests still pass 2/2 after the correction. This does not compile `SaveManager.cpp` or validate a game build.
- Follow-up commit `823c7e0` adds `WriteVerifiedSaveFileAtomically` to `SaveManager.cpp`. It reopens and reparses the replaced file, compares canonical JSON, requires `ClassifySlot` to return the expected Legacy/Split class, and for split saves compares `world.campaign.id` and `player.playerId`. It is used for threaded writes, synchronous writes, both migration stages, and split-copy replacement. Post-replacement verification failures return `INDETERMINATE`.
- The copy source-existence check and erase post-removal existence check now use `std::error_code` overloads and log inspection failures instead of allowing those checks to throw unexpectedly. The gate logic itself was not changed: the accepted plan specifies the highest committed sequence as the stale-request fence. Commit `63388ae` adds an explicit lower-sequence regression test for that rule.
- At the time of this 2026-12-16 review note, the then-current branch had not yet been rerun after `823c7e0` and `63388ae`; the subsequent 2026-12-17 CachyOS 4/4 host-test result and 28/28 syntax-compile result are recorded below. Checkpoint 6 remains unauthorized.


## CachyOS Linux host-test rerun — 2026-12-17

- The owner ran the tests from a separate clean sparse checkout at `~/Projects/TASK-004-C5-host-tests/Shipwright`; the script verified the exact branch revision `63388ae9ebfad9a675e8691e772124c80cd6a794`.
- CMake configured the standalone `save_codec` project in Release mode with the planning repository's `tools/golden` fixture directory. The build completed successfully and all four test targets were present.
- CTest result: **4/4 passed** (100%, total 16.14 seconds):
  - `ootsplit_codec_golden` — PASS, 8.78 s
  - `ootsplit_slot_golden` — PASS, 7.29 s
  - `save_write_gate_test` — PASS, 0.06 s
  - `atomic_save_file_test` — PASS, 0.00 s
- This verifies the standalone Linux host components and the C++ ownership-codec/slot-classifier golden suites at the current C5 branch tip. It does not compile `SaveManager.cpp`, link or run Shipwright, validate runtime save/load integration, or establish platform durability/power-loss guarantees.


## SaveManager source-review follow-up — 2026-12-17

- Review identified a narrow race in `Save_LoadFile()`: after `PrepareLoad()` released `saveMtx`, the C entry point published a non-OK slot status without the lock. A queued worker could acquire the mutex in that gap, still observe the previous `SAVE_LOAD_OK`, and attempt a write to a file that had just failed parse/classification.
- Commit `a3f3f7f` moves publication of `valid = false` and the refusal `slotStatus` into `PrepareLoad()` while its existing `saveMtx` lock is held, and removes the unlocked duplicate status writes from `Save_LoadFile()`. The corresponding comments were clarified in `eee6f0f` and `a5bc9ce`.
- Current branch tip is `5b0a22de81e371cf2ef9360b3bec83679dacf656`, 15 commits ahead of the accepted baseline, with the same nine changed source paths. The 28/28 syntax result below applies to the previous tip `a5bc9ce`, not this latest hardening commit. The 4/4 host-test run above predates this game-side-only follow-up; those tests do not compile the changed SaveManager integration.
- The load-refusal source change had passed syntax compilation as part of the owner's 28/28 translation-unit check at the then-current branch tip `a5bc9ce`. Object compilation, linking, full-game build, runtime integration, and platform durability verification remain outstanding. No PR or merge exists.


## Owner-run CachyOS syntax compilation — 2026-12-17

- The owner created a separate full checkout at `~/Projects/TASK-004-C5-compile/Shipwright`, verified Shipwright branch `task-004-split-save` at exact source SHA `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, and initialized the pinned submodules: libultraship `3aef4880ed40ad6f5a080c78b41da2c957cd3cfd`, Torch `2ab12fe9660aec04e02ee89fe81baed304a1a1d6`.
- CMake configured the complete project in Debug mode with Ninja and generated `build-c5-syntax/compile_commands.json`. Configure completed successfully in 64.8 seconds. CMake 4.5.1 and Ninja 1.13.2 were used.
- The owner ran the selected compiler commands with `-fsyntax-only`, retaining the real compile flags from the generated compile database. Selection included all translation units directly including `SaveManager.h`, plus `SaveManager.cpp` and `AtomicSaveFile.cpp`.
- Compiler: GCC/G++ 16.2.1 on CachyOS Linux rolling x86_64. Result: **28/28 passed, 0 failed**.
- Passing sources include `soh/soh/SaveManager.cpp`, `save_codec/AtomicSaveFile.cpp`, all C translation units including `SaveManager.h`, and all selected C++ consumers of that header.
- This verifies syntax/compile compatibility of the selected current-source translation units, including the 2026-12-17 load-refusal locking fix. It does not verify object generation, linking, a full-game build, launch, runtime save/load/copy/erase behavior, other OS/architectures, or platform durability.
- Exact method: a Python script read `build-c5-syntax/compile_commands.json`, retained each selected entry's compiler and flags, removed object/dependency-output options, and appended `-fsyntax-only`. No objects or game binary were generated.
- Toolchain preflight: GCC 16.2.1, Clang 23.1.7 present, CMake 4.5.1, Ninja 1.13.2, Python 3.12.16. Configure selected GCC/G++.
- Terminal output was supplied by the owner in the TASK-004 C5 conversation; no log file artifact was saved.


## Current branch status correction — 2026-12-18

- Live GitHub comparison confirms `task-004-split-save` is 15 commits ahead of accepted baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488`, with no behind commits and the same nine changed paths. Current tip: `5b0a22de81e371cf2ef9360b3bec83679dacf656`.
- Commit `5b0a22d` adds pre-replacement candidate parse/classification/identity validation to `WriteVerifiedSaveFileAtomically`. The recorded 28/28 syntax check remains pinned to `a5bc9ce`; it does not cover this later change. Re-run the targeted syntax check at the current tip before C5 acceptance.


## Independent Checkpoint 5 review resolution — 2026-12-19

**Review target:** Claude's read-only review of exact Shipwright revision `5b0a22de81e371cf2ef9360b3bec83679dacf656`. The review was completed before the follow-up source changes below. It reported no Critical or High defects, three Medium findings, and a test-coverage gap. The review itself did not compile or run the source.

### Confirmed findings and implementation

- **M1 — failed slot switch could poison the shared cache:** fixed in `save_codec/SaveBlockCache.h`. `EnsureCachedSaveBlockForSlot` invalidates the cached slot key before attempting the load, parses/classifies into a local candidate, and only swaps the candidate into the cache after success. A failed B load leaves the key invalid, forcing a later A request to reload A.
- **L2 — partial mutation after a throwing save handler:** fixed by `MutateSaveBlockTransactionally`, used by `SaveManager::BuildSaveBlock`. The handler mutates the working cache value; an exception swaps the prior block back and clears `currentJsonContext`.
- **L3 — candidate metadata was not checked against startup extraction:** fixed in `save_codec/SaveFileStorage.cpp`. Vanilla legacy candidates and the recombined legacy form of split candidates must pass `ExtractSlotMetaFromContainer` before atomic replacement. A negative test removes `sohStats.data` from a candidate that still classifies as Legacy and verifies that the previous file remains byte-identical.
- **M3 — no split-aware writer available for isolated validation:** added `BuildSplitSaveCandidateForHostTest`. Full-save candidate construction preserves `campaign.id`, `playerId`, campaign creation metadata, split-only world metadata, and player-local data while rebuilding from the latest legacy snapshot. Partial saves keep the existing `world`/`player` sections and update legacy sibling sections. It is deliberately not called by SaveManager runtime code; ordinary runtime split-slot writes remain refused as required by plan §5.K.
- **M1/L2 regression coverage:** `SaveFileStorageTest.cpp` exercises a cache load for A, an injected failing load for B, a reload of A, partial sibling preservation, and rollback after a throwing mutator.
- **L5 hardening:** a compile-time assertion ties `SaveManager::MaxFiles` to `SaveWriteGate::kSlotCount`; the gate header documents the gate-mutex → `saveMtx` admission lock order and why `MarkCommitted` must remain outside `saveMtx`.

### Plan interpretation — no unsafe relaxation

- **M2 — INDETERMINATE on a legacy write:** no behavior change was made. Plan §5.J defines INDETERMINATE as a result where replacement may have happened but required confirmation failed; it must not publish success and the affected operation must stop for inspection. The implementation therefore continues to withhold metadata and the save hook, marks the slot damaged for the rest of the session, and refuses later writes until the slot is re-read/reclassified. This is the safer specific rule for an uncertain replacement; treating the slot as writable could overwrite the only surviving version. The general §5.C statement that ordinary legacy saving remains unchanged while migration is OFF does not justify ignoring §5.J's explicit uncertain-commit semantics.
- **L1 — reuse of an older `.pre-split.bak`:** adjusted to match the backup's role as a one-time rollback point. An existing backup may be older than the latest legacy snapshot after a prior split-stage failure, but can be reused when it independently parses, classifies as Legacy, is eligible vanilla data, and passes startup metadata extraction. It remains untouched and is never overwritten. Invalid, incompatible, ambiguous, or unreadable backups continue to block migration. The candidate split is always generated from the latest in-memory legacy snapshot and must pass split/recombine parity.
- **L4 and L6:** no changes. Switch/Wii U durability/write behavior remains outside C5 under D-006; startup orphan cleanup and crash-recovery behavior remain within the separately gated C6 work.

### Source commits

The Shipwright branch `task-004-split-save` now points to `73aa12b5ea9184121d2a2c57901544e66910e72c`, 21 commits ahead and 0 behind accepted C4 baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488`.

- `80925eca0caa8a28bd71091965cfd663adece4be` — transactional cache/mutation helpers, host-testable save storage/migration preparation, verified candidate metadata, split full/partial candidate builder, and focused tests.
- `51fb1ebe18fd4be16d1ca844b3e679879a5f4553` — includes `SaveFileStorage.cpp` in the game target, adds slot-count/lock-order hardening, and removes an unused helper.
- `4c6d39847ec64d226567764f2b228fe1cf14e6eb` — preserves split-only campaign metadata during full candidate rebuilding and extends the tests for it.
- `185291d8dc9606ed98cf176a67946f59badc182b` — adds negative metadata validation for split-form candidates and confirms legacy post-replacement directory-sync failure remains INDETERMINATE.

### Verification status after the review fixes

The new host tests have been added but have **not** been executed in this environment. The previous 4/4 host run remains pinned to `63388ae`; the previous 28/28 syntax-only compile remains pinned to `a5bc9ce`. Neither result covers these commits. The standalone suite now includes `save_file_storage_test` when configured with the planning repository's `tools/golden` directory, bringing the full host test count to five. `SaveFileStorage.cpp` is also in the game source list and must be included in the next syntax-only selection.

No full-game build/link/run, runtime integration test, platform durability verification, PR, or merge was performed. The C5 runtime split-write gate remains closed and migration remains default OFF.


**Final source-tip correction:** after the initial review-resolution entry, commit `185291d8dc9606ed98cf176a67946f59badc182b` extended `SaveFileStorageTest.cpp` with two further checks: (1) a split container that classifies as Split but whose recombined legacy form fails startup metadata extraction must be rejected before replacing the existing file; and (2) a legacy write that is replaced but fails the injected parent-directory-sync confirmation must return INDETERMINATE while the replacement bytes remain present. The current source tip is therefore `73aa12b5ea9184121d2a2c57901544e66910e72c`, 21 commits ahead and 0 behind the accepted C4 baseline. These tests are authored but still await owner execution.


## Final host-writer isolation and tree-integrity verification — 2026-12-19

- The split-aware full/partial candidate builder was moved out of `SaveFileStorage.cpp` into `save_codec/SplitSaveTestWriter.cpp`. The standalone `save_codec/CMakeLists.txt` compiles both files for host tests; `soh/CMakeLists.txt` includes only `SaveFileStorage.cpp`. Confirmed that `SplitSaveTestWriter.cpp` is not in the game target and there are no SaveManager runtime calls to `BuildSplitSaveCandidateForHostTest`. The runtime split-write refusal remains unchanged.
- During that separation, a Git tree integrity check detected that an intermediate tree update had omitted unchanged repository paths. The source history was preserved; commit `73aa12b5ea9184121d2a2c57901544e66910e72c` restored the full tree from the intact preceding `51fb1eb` tree and overlaid the final storage, test and host-only writer files. The restored branch tree was independently read back: **26,050 entries, not truncated**.
- Live compare against accepted C4 baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488`: **21 commits ahead, 0 behind, 14 changed paths**. The resulting diff includes the C5 implementation plus the dedicated host-test writer; unchanged repository paths are present.
- The tree restoration did not run any tests or builds. The new five-test host suite and targeted syntax-only compile at `73aa12b` remain owner-run verification tasks. No full-game build/link/run, PR, or merge was performed.


## Owner direction and deferred findings — 2026-12-19

**Decision:** D-074 in `DECISIONS.md` records the owner's approval of M2 and M3b. The approval is explicitly **not owner-verified**: the owner has not independently confirmed that either implementation works.

### M2 — approved completion criteria

- Preserve fail-closed behavior after an INDETERMINATE legacy write: no success metadata publication, no successful-save hook, and no subsequent write in the same session until re-read/reclassification.
- Add a clear user-visible warning that the save outcome is uncertain and saving is blocked pending recheck. Do not imply definite success, definite failure, or an empty slot.
- Add SaveManager-level coverage of the policy if feasible within the existing C5 host-test boundary; Claude noted that the current test only verifies the storage helper's INDETERMINATE result.

### M3b — approved completion criteria

- Migration remains developer-only and default OFF; normal runtime split writes remain disabled.
- The developer control/description must warn before migration that a successfully migrated slot is read-only in this version.
- Successful migration must produce a visible warning explaining that subsequent gameplay progress will not be saved until split-format runtime writing is implemented in a separately authorized later stage.

### Deferred findings from Claude's re-review

These are logged for later rather than made prerequisites for the immediate M2/M3b work or playable milestone, unless implementation reveals a direct dependency:

1. **Host-only writer revision semantics (Medium):** `SplitSaveTestWriter.cpp` currently increments `world.revision` on every full candidate build. RFC-001 says it increments only on an accepted world change. Correct and test this before relying on the host writer as a spec-conformant reference.
2. **M2 integration coverage (Medium):** exercise SaveManager's fail-closed response to INDETERMINATE, including status publication, suppression of the success hook, and blocking later writes.
3. **Split-copy and erase race coverage (test gap):** add copy identity/metadata tests and an erase-versus-queued-save race test.
4. **Migration backup retry edge case (Low):** if a backup is created but verification fails, the retained backup may block retry and require manual cleanup. Revisit safe recovery/diagnostics; do not automatically delete a potentially useful backup.
5. **Split-only metadata semantics (review question):** the host writer preserves `completion` and `gsConsumed`; their freshness/recompute/update semantics are not yet established. Preserve rather than discard until those semantics are specified.
6. **Mutation-copy cost (Low/performance concern):** `MutateSaveBlockTransactionally` deep-copies the JSON block for rollback on each mutation. Profile with realistic save sizes before considering a more complex optimization.

L4 platform durability and L6 startup orphan cleanup remain outside C5 under their existing scope. No C6 work is authorized.

### Priority change

The immediate goal is to finish M2 and M3b and reach a playable build quickly. The owner prefers to use practical play/testing to identify concrete problems, then make targeted fixes, rather than spending the immediate milestone on theoretical save-sharing/recovery completeness. This priority change does not accept C5 or authorize a full game build, link, launch, runtime integration test, PR, merge, or C6; existing authorization boundaries remain in force.



## Staged approval path — D-075 (2026-12-19)

The owner confirms that the planned checks should still be completed, with explicit approval requested before each main stage. This is not blanket authorization for builds or runtime activity.

After M2/M3b implementation and source review, the approval sequence is:
1. Expanded standalone host-test suite at the exact current source revision.
2. Targeted syntax-only compilation at that revision, including SaveFileStorage.cpp and selected SaveManager consumers.
3. Full game build and link.
4. Launch and limited runtime/playability testing, only after the build has succeeded and the owner has approved this stage.
5. Final review and explicit C5 owner acceptance.
6. PR creation and merge separately, if proposed.

For each stage, present the exact source SHA, scope, known risks/limitations and blocker criteria before asking approval. A reproducible issue that definitely blocks the next step or intended playable path should be fixed, provided the fix stays within approved scope. Theoretical, conditional or unproven concerns are logged and deferred by default. If an uncertain test could risk real save data, stop and explain before proceeding; prefer disposable copies and sanitized fixtures. Any confirmed blocker requiring work outside C5/M2/M3b needs separate authorization.

C6, normal runtime split-save writes, platform durability certification, and Anchor/gameplay/network work remain unauthorized. Passing an individual test stage does not itself accept C5.


## M2/M3b warning implementation — 2026-12-19

**Source commit:** https://github.com/PCMan369/Shipwright/commit/d0de5602103cac1f884f7c0fd198e82e21bb34e4  
**Status:** Published; source-only review completed; not compiled, tested, or owner-verified.

### M2 — uncertain save warning

- Added a mutex-protected pending-popup queue beside the existing pending save-hook queue.
- SaveFileThreaded enqueues the M2 warning when an INDETERMINATE write fails verification on the supported atomic-write platforms.
- CommitSnapshotSync enqueues the same warning for synchronous INDETERMINATE outcomes.
- Popups are dispatched from the existing game-frame/exit notification processing path. Worker threads do not call the UI directly.
- Message explains that the replacement may have happened but could not be verified, that subsequent writes to the slot are blocked for the session, and that relaunching re-reads/reclassifies the slot. It warns not to assume the latest progress was saved and recommends keeping a separate copy.
- Existing fail-closed status behavior, metadata suppression, hook suppression, and normal split-write refusal are unchanged. The platform-specific legacy write path that already reports durability as unverified was not changed.

### M3b — pre- and post-migration read-only warnings

- Added Dev Tools → General → Split Save Migration, backed by the existing CVAR_DEVELOPER_TOOLS("SplitSaveMigration") key and explicitly defaulted OFF in the widget.
- Its tooltip explains that an eligible full save attempts migration, that split saves are readable but not writable in this build, that the migrated slot becomes read-only, and that a separate backup should be kept.
- A successfully committed migration queues a post-migration read-only warning.
- Startup scanning of an existing split-format slot also queues a read-only warning, so the limitation is surfaced again after restarting the game.
- The migration control remains developer-only/default OFF. Normal runtime split-format writes remain disabled.

### Source review and integrity

- Changed exactly three source files: soh/soh/SaveManager.cpp, soh/soh/SaveManager.h, and soh/soh/SohGui/SohMenuDevTools.cpp.
- Live comparison against accepted C4 baseline 477696e33992be6fd1ae50c1c72e47cd55c8d488: **22 commits ahead, 0 behind, 15 changed paths**.
- The new commit is a single fast-forward child of 73aa12b5ea9184121d2a2c57901544e66910e72c; no rebase, squash, force-push, PR, or merge was performed.
- Recursive tree verification: **26,050 entries, not truncated**.
- A source-only review checked both asynchronous and synchronous commit paths, the startup scan, popup dispatch, the developer setting, the existing fail-closed state changes, and the split-write refusal. No definite blocker was identified in that review. This does not establish compile correctness or runtime behavior.

### Verification not yet performed

No tests or builds were run for d0de5602103cac1f884f7c0fd198e82e21bb34e4. Specifically, the expanded standalone host suite, targeted syntax-only compile, full game build/link, launch, and runtime/playability checks remain outstanding. The old 4/4 host test and 28/28 syntax compile results apply only to their earlier recorded SHAs, not this revision.

**Next gate:** request explicit owner approval under D-075 to run the expanded standalone host-test suite at exact source revision d0de5602103cac1f884f7c0fd198e82e21bb34e4. Ask separately before the syntax-only compile and every later major stage.


### Additional source-review note — M2 platform scope

The source review confirmed M2 end-to-end wiring for the supported desktop atomic-write path (POSIX/Windows): asynchronous and synchronous INDETERMINATE results set the slot to invalid/damaged under saveMtx, do not publish new metadata or success hooks, and queue the uncertain-save popup for game-thread display.

A known exception remains in the existing Switch/Wii U legacy-write path. When WriteFileSafely reports success, the code labels the outcome INDETERMINATE because durability is not verified, but the legacyPlatformWriteSucceeded special case still publishes metadata and skips the M2 warning/fail-closed status. This preserves the existing D-006 path and its no-durability-claim limitation. Switch and Wii U are therefore explicitly outside the TASK-004 split-save target scope.

The owner clarified that the intended targets are desktop (Windows/Linux/macOS) **and iOS/iPadOS**. The iOS/iPadOS path is expected to use the POSIX atomic-write implementation rather than the Switch/Wii U legacy path, but target compilation and device-level save behavior have not yet been verified. No platform durability certification is claimed.

This is a source-level finding only. No iOS/iPadOS platform build or device runtime check was run.


### Owner target-platform clarification — 2026-12-19

The Shipwright README now documents the correct intended C5 target platforms: desktop plus iOS/iPadOS. Switch and Wii U are excluded. The latest README-only commit is `a4181d6747a9ae2a4cceae294d8532b35d3b9ff1`; the Stage 1 host test remains pinned to the exact owner-approved source/test SHA `d0de5602103cac1f884f7c0fd198e82e21bb34e4`, because the intervening changes only touched README documentation. Stage 1 is approved but has not yet been executed; the owner is preparing a fresh sparse checkout on their CachyOS MacBook.


## Owner-run Stage 1 expanded standalone host tests — 2026-12-19

**Implementation base:** `d0de5602103cac1f884f7c0fd198e82e21bb34e4`  
**Current source branch tip after test-source corrections:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

The owner ran the expanded standalone host suite from a fresh sparse checkout on CachyOS Linux running on their MacBook. The environment used GCC/G++ 16.2.1, CMake, `nlohmann-json 3.12.0-3`, and the planning repository's `tools/golden` fixtures.

- All five host-test targets compiled successfully.
- CTest result: **5/5 passed**, 100%, total 20.35 seconds:
  - `ootsplit_codec_golden` — PASS, 11.18 s
  - `ootsplit_slot_golden` — PASS, 9.07 s
  - `save_file_storage_test` — PASS, 0.04 s
  - `save_write_gate_test` — PASS, 0.06 s
  - `atomic_save_file_test` — PASS, 0.00 s

### Defects found and corrected during Stage 1

1. `save_codec/tests/SaveFileStorageTest.cpp` used `ClassifySlot`, `SlotClass`, and `ExtractSlotMetaFromContainer` without directly including the headers that declare them. Added direct includes for `SlotClassifier.h` and `SlotMeta.h`.
2. The test added an arbitrary `hostMarker` under `player.local.transient`. This was not classified as an allowed T-owned field, so the validator correctly rejected the synthetic split fixture. Removed the invalid field and replaced its preservation assertion with a whole-section equality check for the valid existing `player.local` data.

Both defects were reproducible source/test defects, not machine-specific configuration issues. The corrections were committed together in [`7a730c5`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0), changing only `save_codec/tests/SaveFileStorageTest.cpp`. No runtime/gameplay implementation changed.

### Stage boundary

This completes Stage 1 under D-075. The test suite validates the standalone codec, slot classifier, storage/migration helpers, write gate, and atomic-save helper. It does not compile the SaveManager/game translation units, validate M2/M3b popup behavior, perform a full game build/link, launch the game, or test runtime save/load/copy/erase. iOS/iPadOS target compilation and device-level save behavior remain unverified.

**Next gate:** request separate explicit owner approval under D-075 before Stage 2 targeted syntax-only compilation at exact source tip `7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`, including `SaveFileStorage.cpp`, `SaveManager.cpp`, `AtomicSaveFile.cpp`, and selected `SaveManager.h` consumers. A CachyOS/Linux host syntax check does not validate the iOS/iPadOS toolchain or device behavior. Full game build/link and launch/runtime testing remain separately gated. C5 is not accepted.


## Owner-run Stage 2 targeted syntax-only compilation — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

The owner completed Stage 2 on CachyOS Linux running on their MacBook.

### Configuration

- GCC/G++ 16.2.1, CMake 4.5.2, Ninja 1.13.2.
- Full Shipwright project configured successfully in the existing `build-c5` directory using Ninja and `CMAKE_EXPORT_COMPILE_COMMANDS=ON`.
- Real project compile database contained 1,712 entries.
- Source checkout was verified clean at exact revision `7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`.

### Selected source files and method

The selection contained **29 translation units**:
- Required implementation files: `save_codec/AtomicSaveFile.cpp`, `save_codec/SaveFileStorage.cpp`, and `soh/soh/SaveManager.cpp`.
- 26 selected C/C++ source files that directly include `SaveManager.h`, covering the relevant game and decomp consumers.

A script reused each entry's actual compiler command and project flags from `compile_commands.json`, removed object/dependency-output options, and appended `-fsyntax-only`. No object generation or link was performed.

### Result

**29/29 PASS, 0 failures.**

All selected C and C++ translation units passed syntax-only compilation, including the three implementation files and all selected `SaveManager.h` consumers. Full compiler output was saved locally by the owner at `/tmp/c5-stage2-syntax.log`; that local log was not uploaded to the repository.

### Stage boundary

This completes Stage 2 under D-075. It does not establish full-game build/link success, launch/runtime correctness, M2/M3b popup behavior, runtime save/load/copy/erase behavior, iOS/iPadOS target compilation, or Apple device-level save behavior. No game binary was built or launched in this stage. C5 remains unaccepted.

**Next gate:** request separate explicit owner approval for Stage 3 full game build and link at the same exact source SHA. Reuse the existing `~/Projects/Shipwright-C5-Stage2/build-c5` configuration, and do not create another clone or build directory. Launch and limited runtime/playability checks remain a separate subsequent approval gate.


## Owner-run Stage 3 full Linux game build and link — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

The owner approved Stage 3 separately and ran the full default CMake/Ninja build on CachyOS Linux.

### Environment and build setup

- Reused the existing checkout `~/Projects/Shipwright-C5-Stage2`.
- Reused the existing configured build directory `build-c5`; no second clone/build directory was created.
- Preflight reported 37 GB free disk, 9.8 GB available RAM, and 12 CPU threads.
- Build ran with `cmake --build "$BUILD" --parallel 2`.
- The checkout was verified at exact approved source revision `7a730c5fea21bfa60407a0f55adbcc38b3a88cb0` before the build.

### Result

**BUILD PASSED.** The full default build completed, including the application compile/link steps. The output executable exists at:

`/home/jacobs/Projects/Shipwright-C5-Stage2/build-c5/soh/soh.elf`

Reported file size: **912,567,656 bytes** (approximately 870 MiB).

### Stage boundary

This establishes successful full Linux desktop build/link for the tested source revision and CachyOS/GCC toolchain. The binary was **not launched** during Stage 3. No real save files were opened or intentionally modified. The result does not validate iOS/iPadOS compilation or device behavior, or runtime M2/M3b warning behavior and save/load/copy/erase semantics. C5 remains unaccepted.

**Next gate:** separate owner approval under D-075 for Stage 4 limited launch/runtime checks. Reuse the existing executable. Before launching, verify source-tree status and isolate `SHIP_HOME` so runtime tests cannot affect the owner's normal save/settings directory. Do not enable migration or use real save slots during initial verification. C5 acceptance, PR creation and merge remain separately gated.


## Owner-run Stage 4 limited launch/runtime checks — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

Stage 4 was separately approved under D-075. The owner reused the existing full source checkout, configured `build-c5` directory, and linked Linux executable. The source revision was verified clean at the approved SHA before runtime testing. `ldd` reported no missing shared libraries. The local source confirmed that an explicit `SHIP_HOME` selects the Linux application data directory and bypasses the AppImage fallback, so all runtime data was isolated under `build-c5/stage4-sandbox`.

The owner imported the legally held `.z64` through Shipwright's ordinary first-start ROM extraction flow. The game launched and reached the UI.

### M3b developer setting

- Dev Tools → General displayed `SplitSaveMigration`.
- The setting was unchecked by default.
- Its tooltip described the migration and included an explicit warning not to use it on a normal save intended for continued play.
- Migration was not enabled.

### Synthetic split-save startup warning

The existing planning fixture `tools/golden/synthetic-early.split.json` was copied to sandbox `Save/file1.sav` only. The installed fixture SHA-256 was:

`32a7b5c0c2c93490a62e38d2a942b535fbc4f472b3165e54c9871de580e08adc`.

On startup, Shipwright displayed the split-save read-only warning, verifying that the startup scan recognized the synthetic split-format fixture.

**However, the modal did not behave correctly in the owner's runtime session.** The owner reported that the visible OK button did nothing, the game could not be interacted with, and the window could not be dismissed with the expected window-manager shortcut. Terminating and relaunching repeated the warning while the fixture remained present. After stopping the process, verifying the fixture hash, removing only that synthetic fixture, and relaunching with the same sandbox, normal game interaction returned.

Source inspection shows that `QueueSplitSaveReadOnlyWarning` enqueues the warning for game-thread dispatch through `ProcessPendingSaveFileHooks`, which calls the existing `SohGui::RegisterPopup` API. The existing modal implementation defaults to an `OK` button and is intended to close/remove the current modal when the button is activated. No intentional requirement to restart the application was found. The exact cause of failed dismissal/input has not been isolated. Therefore the warning's appearance is verified, but its **dismissibility is not verified**; record this as an unresolved M3b runtime issue, not a passing popup test.

### Safety and test boundaries

- No iPad save was copied or opened.
- No save slot was loaded or written.
- The synthetic fixture was removed after its hash was checked.
- Migration remained OFF.
- No failure was deliberately induced to test the M2 uncertain-write warning; that warning remains unverified.
- No iOS/iPadOS compilation or device-level behavior was tested.

### Stage 4 result and next action

Stage 4 is **partially complete, not a full pass**. Linux launch/startup, Dev Tools setting presence/default, tooltip, and split-format detection passed. Modal dismissal/game input did not pass and must be diagnosed before Stage 4 can be closed. C5 remains unaccepted. The next action is a scoped investigation of the M3b modal/input issue; any source modification and replacement build must use a new exact SHA and stay within C5 scope. No PR or merge has been authorized.


## M3b separate-window investigation and narrow mitigation — 2026-12-19

**New source commit:** [`ba543490519985e9929ac0e6e6f8bb104ea96de8`](https://github.com/PCMan369/Shipwright/commit/ba543490519985e9929ac0e6e6f8bb104ea96de8)

The owner added that the split-save read-only warning appeared as a separate window from the game. Inspection found:

- The Linux `Fast3dGui::SupportsViewports()` path returns true except under Gamescope.
- `Gui::Init()` enables ImGui multi-viewports by default when the backend supports them, unless the `CVAR_ENABLE_MULTI_VIEWPORTS` CVar is disabled.
- `SohModalWindow::DrawElement()` positioned the popup using the main viewport center but did not explicitly assign the popup to that viewport.
- The ordinary modal button code does call `ImGui::CloseCurrentPopup()` and removes the active modal after a button click. No intentional restart-only behavior is implemented.

**Narrow mitigation committed:** `soh/soh/SohGui/SohModals.cpp` now calls `ImGui::SetNextWindowViewport(ImGui::GetMainViewport()->ID)` immediately before setting the modal position and opening it. The change adds two lines and keeps the modal hosted in the main game viewport when desktop multi-viewports are enabled. No libultraship or save-system code changed.

This diagnosis is plausible from the separate-window symptom and viewport code, but the mitigation is **not yet confirmed**. The new commit has not been syntax-compiled, rebuilt, or runtime-tested. The earlier host tests, syntax checks, and full Linux build were performed at `7a730c5` and do not certify the new source tip.

The source branch now compares 26 commits ahead, 0 behind the accepted C4 baseline, across 17 changed paths. The new commit is a direct child of `7a730c5`.

**Next gate:** obtain separate owner approval to syntax-compile and incrementally rebuild the updated source, then retest the split-warning modal in the isolated Stage 4 sandbox. Confirm that it stays in the game window and the OK button dismisses it. If it remains unresponsive, a deeper investigation may require changes to the shared libultraship GUI mouse-capture/input path; that is outside the current C5 boundary and must be approved separately. No C5 acceptance, PR, or merge is implied.


## Owner-run modal fix verification — 2026-12-19

**Source revision:** [`ba543490519985e9929ac0e6e6f8bb104ea96de8`](https://github.com/PCMan369/Shipwright/commit/ba543490519985e9929ac0e6e6f8bb104ea96de8)

### Targeted syntax compilation

- Reused the owner's existing full checkout at `~/Projects/Shipwright-C5-Stage2` and its existing `build-c5` CMake compile database.
- The checkout was clean and advanced from detached `7a730c5` to the approved remote commit `ba54349`.
- The exact project compiler command and flags for `soh/soh/SohGui/SohModals.cpp` were reused with `-fsyntax-only`.
- **Result: PASS.** Log: `/tmp/c5-stage4-modal-syntax.log`.
- This is a one-translation-unit syntax result at `ba54349`; it does not change the earlier Stage 2 29/29 result's source identity (`7a730c5`).

### Incremental Linux build and link

- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Tool versions:** CMake 4.5.2; Ninja 1.13.2; GCC/G++ 16.2.1 from the configured build.
- Reused the same checkout and `build-c5`; no duplicate clone/build directory.
- After restoring missing CMake/Ninja packages on the MacBook, `cmake --build "$BUILD" --parallel 2` completed successfully. CMake reconfigured because three generated custom-shader files were detected by the glob check. Configuration printed non-fatal messages for no exact matching Git tag and missing ImageMagick.
- **Result: PASS — incremental build and link completed.**
- Executable: `build-c5/soh/soh.elf`; size 912,567,688 bytes.
- This verifies the Linux game build/link at the new source SHA. It does not validate iOS/iPadOS compilation or device behavior.

### Focused runtime retest

- Reused the updated executable and isolated Stage 4 `SHIP_HOME` sandbox.
- Used only the existing synthetic split-save fixture; no real save was copied, opened, or written.
- Owner confirmed the read-only split-save warning appeared in the game window (not a detached window), the **OK** button dismissed it, and the game remained responsive/playable afterward.
- **Result: PASS for the M3b split-save startup-warning modal path on this Linux runtime.** The main-viewport assignment in `SohModals.cpp` resolves the previously observed undismissable modal in this tested environment.
- The test script included hash-guarded removal of the synthetic fixture on exit. The owner did not provide the final terminal cleanup line; check that `stage4-sandbox/Save/file1.sav` is absent before future sandbox reuse.

### Remaining boundaries

- The M2 uncertain-write warning is still unverified; no artificial write failure was induced.
- Migration remained default OFF and was not enabled.
- Ordinary runtime split-slot writes remain disabled.
- No iPad save or other real save was loaded or modified.
- No iOS/iPadOS target compile or device-level save test was performed.
- Stage 4's modal portion is now verified, but C5 remains WIP and unaccepted. No PR or merge has been created or authorized.


## Owner-run M2 uncertain-write warning and fail-closed runtime verification — 2026-12-19

**Result: PASS for the tested CachyOS/Linux desktop runtime at exact Shipwright source SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`.** The runtime test used a disposable copy of an iPad-originated vanilla legacy save and a one-shot, path-restricted Linux `LD_PRELOAD` shim. No Shipwright source or executable changes were made for this test.

### Test setup

- Reused `~/Projects/Shipwright-C5-Stage2`, `build-c5`, and the already-built `build-c5/soh/soh.elf` (912,567,688 bytes). Source remained at `ba543490519985e9929ac0e6e6f8bb104ea96de8`; no rebuild was performed.
- Launched with `SHIP_HOME=~/Projects/Shipwright-C5-Stage2/build-c5/stage4-sandbox` and `LD_PRELOAD=/tmp/c5-m2-fsync-shim.so`.
- The input was a copy of an iPad-originated save at `~/Downloads/c5-m2-ipad-source.sav`, SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`. It was vanilla legacy format (`fileType: 0`, container version 1, base section version 4), with the required startup metadata fields and no split sections.
- The source file, an untouched reference copy at `stage4-sandbox/file2.sav.untouched`, and the disposable runtime copy at `stage4-sandbox/Save/file2.sav` were verified byte-identical before launch. Slot 2 (SaveManager fileNum 1) loaded into Kokiri Forest and reached playable gameplay. The fixture was early-game, but adequate for a save-failure-path test.
- Migration remained OFF. The test did not use real save data in place; the iPad source and untouched reference copy were not modified.

### Failure injection and observed result

- A temporary shared-library shim at `/tmp/c5-m2-fsync-shim.so` intercepted `fsync` only when the descriptor was a directory and resolved exactly to the sandbox's `Save` directory, and only while a one-shot trigger file existed. The self-test verified that unarmed directory `fsync` and regular-file `fsync` worked; the armed exact-directory call returned `EIO` once, consumed the trigger, and the next call succeeded.
- The trigger was armed immediately before one manual save in slot 2. File data sync and atomic replacement were allowed to proceed; the parent-directory `fsync` then received the injected `EIO`.
- At **22:59:55.263 -0800**, SaveManager logged:
  `Save File - slot 1 sequence 1 was not confirmed committed (INDETERMINATE): replacement occurred; parent-directory sync/close failed`.
- The owner observed the in-game **Save Could Not Be Confirmed** popup.

### Disk-state and fail-closed result

- The resulting `Save/file2.sav` was valid JSON and remained in legacy form (base present; no world/player sections). Its SHA-256 was `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885`, different from the input, consistent with replacement having occurred.
- The untouched reference copy retained the original input SHA-256. No `.temp`, `.prev`, or `.pre-split.bak` sidecar remained, and the trigger had been consumed.
- After the warning was dismissed, the owner attempted another save in the same session. At **23:02:12.120 -0800**, SaveManager logged `SaveSection: refusing to write to slot 1 with non-OK status 4`.
- The current test-save hash remained unchanged at `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885` after the refusal; no temporary save file appeared.

### What this establishes — and what it does not

- **Verified:** the Linux desktop SaveManager reaches the real post-replacement INDETERMINATE path; queues/displays the uncertain-save popup; and refuses a subsequent same-session write to that slot.
- **Not a durability certification:** the directory-sync failure was deliberately injected. No actual power-loss, failing storage device, or hardware/filesystem failure was tested.
- Metadata/success-hook suppression was not independently instrumented at runtime; it is covered by source-path inspection, not a separate hook-observation test.
- Fresh-session startup reclassification and successful saving after re-read remain untested and are the next narrow follow-up.
- iOS/iPadOS target compilation and device behavior remain unverified. Broader runtime save/load/copy/erase testing is incomplete. Migration stayed OFF; normal split-format runtime writes stayed disabled; no C6, PR, merge, or C5 acceptance occurred.



## Owner-run M2 fresh-session reclassification and recovery verification — 2026-12-19

**Result: PASS for the tested CachyOS/Linux desktop runtime at Shipwright source SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`.** This follow-up completed the fresh-session portion of the M2 uncertain-write runtime test. It reused the same disposable slot 2 save and isolated Stage 4 sandbox; no Shipwright source changes or rebuild were made.

### Restart and reclassification

- The owner closed Shipwright normally after the first session's INDETERMINATE result and same-session write refusal.
- Before relaunch, read-only checks confirmed the game process had stopped; the test save still had SHA-256 `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885`; the untouched iPad reference still had SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`; the one-shot failure trigger was absent; and no `.temp`, `.prev`, or `.pre-split.bak` sidecars remained.
- Shipwright was relaunched using the same `build-c5/soh/soh.elf`, the same isolated `SHIP_HOME=build-c5/stage4-sandbox`, and the same `LD_PRELOAD=/tmp/c5-m2-fsync-shim.so`. The one-shot trigger remained absent, so the shim was loaded but unarmed and did not inject another failure.
- On the save-selection screen, slot 2 displayed normally. The owner selected and loaded it successfully into gameplay.

### Successful post-restart write and disk verification

- The owner performed one manual save in slot 2. At **23:10:41.754 -0800**, the runtime logged:
  `[SaveManager.cpp:1831] [info] Save File Finish - fileNum: 1`.
- A subsequent read-only check found the runtime save at `stage4-sandbox/Save/file2.sav` had changed to SHA-256 `986c20bcf5dc49cf49a90266f336235911c75ee8ee9d0cc882d76df0e6454561`, different from the pre-restart INDETERMINATE replacement hash. Python's JSON parser accepted the updated file.
- The untouched reference copy remained at its original SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`.
- The failure trigger remained absent and no `.temp`, `.prev`, or `.pre-split.bak` sidecars were present.

### What this establishes — and what it does not

- **Verified:** after a clean game shutdown and fresh launch, the disposable slot 2 legacy save was recognized/displayed normally, loaded successfully, and accepted a new manual save. The new save completed and changed the on-disk file. This confirms that the prior session's non-OK status did not persist as a permanent block after startup reclassification.
- This is a focused owner-run runtime check on CachyOS/Linux with one disposable legacy save. The unarmed shim was present for the relaunch; no second failure was injected.
- It does not establish iOS/iPadOS target compilation or device behavior, actual hardware/filesystem failure or power-loss durability, metadata/success-hook suppression by independent runtime instrumentation, or broad runtime save/load/copy/erase coverage.
- Migration remained OFF, ordinary runtime split-format writes remained disabled, and no C6 work, PR, merge, or C5 acceptance occurred. Separate SaveManager-level host policy coverage remains deferred per D-074.



## Owner-run current-tip Stage 1 host-test rerun — 2026-12-20

**Source revision:** `ba543490519985e9929ac0e6e6f8bb104ea96de8` (exact current C5 tip at test time).

The owner reran the expanded standalone C++ host suite on CachyOS Linux using the existing full Shipwright checkout and build tree. This is a current-tip rerun of D-075 Stage 1, separate from the earlier 5/5 result at `7a730c5`.

### Configuration and identity

- Shipwright checkout: `~/Projects/Shipwright-C5-Stage2`; exact HEAD matched `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- The source checkout was clean before the test and remained clean afterward.
- Existing build directory reused: `~/Projects/Shipwright-C5-Stage2/build-c5`; standalone test build: `build-c5/host-tests`.
- Planning checkout: `~/Projects/oot-coop-planning-Stage1`, HEAD `9b8767a`; `tools/golden` contained 70 files.
- CMake configured `save_codec` in Release mode with `OOT_GOLDEN_DIR` pointing to the planning checkout's fixtures. The detected compiler was GNU/G++ 16.2.1.

### Build and test result

All five standalone targets compiled and linked:
- `ootsplit_codec_test`
- `ootsplit_slot_test`
- `save_file_storage_test`
- `save_write_gate_test`
- `atomic_save_file_test`

CTest result: **5/5 passed, 0 failures**, total **19.37 seconds**.

| Test | Result | Time |
|---|---:|---:|
| `ootsplit_codec_golden` | PASS | 10.51 s |
| `ootsplit_slot_golden` | PASS | 8.76 s |
| `save_file_storage_test` | PASS | 0.04 s |
| `save_write_gate_test` | PASS | 0.06 s |
| `atomic_save_file_test` | PASS | 0.00 s |

The pre-build `ctest -N` listing emitted expected executable-not-found notices because the test binaries had not yet been built. It still enumerated all five registered tests; the subsequent build created all five executables, and the actual CTest execution passed 5/5.

### Scope and conclusion

- **PASS:** expanded standalone host-test suite at exact current source tip `ba54349`.
- This stage compiled/tested the standalone host components only. It did not compile the game/SaveManager translation units, link or launch Shipwright, perform runtime SaveManager integration, access save files, modify source, or validate iOS/iPadOS.
- This completes D-075 Stage 1 at the current C5 source tip. Stage 2 targeted syntax-only compilation is a separate approval gate; no Stage 2 work was started by this test.



## Owner-run current-tip Stage 2 syntax-only compilation — 2026-12-20

**Source revision:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`.

The owner reran the targeted syntax-only compilation at the current C5 source tip on CachyOS Linux.

### Selection and method

- Reused the full Shipwright checkout at `~/Projects/Shipwright-C5-Stage2` and its existing `build-c5/compile_commands.json`.
- Verified the exact source SHA before compilation and verified the checkout remained clean afterward.
- Selected **29 translation units**: `save_codec/AtomicSaveFile.cpp`, `save_codec/SaveFileStorage.cpp`, `soh/soh/SaveManager.cpp`, and 26 selected C/C++ translation units that directly include `SaveManager.h`.
- Reused the real compiler command and flags from each compile-database entry, removed object/dependency-output options, and appended `-fsyntax-only`.
- Compiler: GCC/G++ 16.2.1; OS: CachyOS Linux rolling, x86_64.

### Result

**29/29 PASS, 0 failures.** All three required implementation units and all 26 selected consumers passed. Full compiler output was preserved locally at `/tmp/c5-stage2-syntax-current.log`.

### Stage boundary

- This is syntax-only verification. No object files, link, full game build, launch, or save-file operations occurred.
- The source checkout remained unchanged and clean at the exact tested SHA.
- **D-075 Stage 2 current-tip rerun: PASS.** This does not establish iOS/iPadOS target compilation or device behavior. C5 remains IN PROGRESS / NOT ACCEPTED.


---

## Owner-run Stage 4 legacy-slot runtime verification — 2026-12-20

**Exact Shipwright source revision:** ba543490519985e9929ac0e6e6f8bb104ea96de8  
**Environment:** CachyOS Linux rolling, x86_64, owner's MacBook.  
**Executable:** reused ~/Projects/Shipwright-C5-Stage2/build-c5/soh/soh.elf; no rebuild or source changes for this test group.  
**Isolation:** separate disposable sandboxes under build-c5, each launched with SHIP_HOME pointing to its own sandbox.

### Two-slot load isolation and partial-save preservation — PASS

- Slot 1 and Slot 2 were loaded independently from stage4-multislot-sandbox; both reached gameplay. The owner confirmed the expected distinguishing values: **17 rupees** in Slot 1 and **29 rupees** in Slot 2.
- The baseline files were valid legacy containers with sections base, hintTrackerData, itemTrackerData, sohStats, and trackerData.
- Baseline SHA-256 values: Slot 1 84c267765386325ca3cea0b0296e1be4f7428650618aff20bbf4598fffd397b4; Slot 2 fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88.
- With Slot 1 active, the owner used Instant Age Change → Change Age. The age change worked in-game and triggered the entrance-discovery partial-save path.
- After the game was closed, Slot 1's SHA-256 changed to 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc. A JSON-section hash comparison found exactly one modified section: sohStats. No sections were added or removed.
- Slot 2's complete file hash remained fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88, proving it was byte-identical to baseline.
- **Conclusion:** the tested legacy partial-save operation updated the intended parent section, preserved sibling sections, and did not modify the other slot.

### New-slot creation and persistence — PASS

- A fresh stage4-newslot-sandbox was made from the previous disposable test sandbox. Slot 1 was retained at SHA-256 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc; Slot 2 was absent before launch.
- The owner created a new game in Slot 2, collected a rupee, performed a normal in-game save, exited, and reloaded Slot 2. The collected rupee was still present after reload.
- Slot 1 remained unchanged at SHA-256 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc.
- New Slot 2 was present as valid JSON (43,648 bytes) with sections base, hintTrackerData, itemTrackerData, sohStats, and trackerData; SHA-256 3ea7d269c1daece1ef5a8e1205cb845a86242c92a208a6c05ba2f88a86681119.
- **Conclusion:** new legacy slot creation, ordinary save persistence, reload, and isolation from the existing slot passed on this Linux build.

### Legacy copy/erase test fixture — prepared, actions pending

- A third isolated sandbox, stage4-legacy-copyerase-sandbox, was created without modifying the previous test sandboxes.
- The original iPad-originated legacy save at ~/Downloads/c5-m2-ipad-source.sav was verified at SHA-256 f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869. Its disposable Slot 1 copy has the same hash. Slot 2 is absent.
- Disposable sidecar sentinels were added for both slots: file1.sav.temp, file1.sav.prev, file1.sav.pre-split.bak, and the corresponding three file2.sav.* paths. Each sentinel is 27 bytes and contains only test text.
- The in-game copy and erase actions have **not** been executed. The setup command's config search returned no explicit SplitSaveMigration entry; migration has not been invoked.
- **Next:** copy Slot 1 to Slot 2 in the game, then verify byte identity/source preservation and destination-sidecar cleanup. After verifying that Slot 2 matches the copied legacy source and its destination sidecars are absent, erase the disposable Slot 1 source. Verify Slot 1's main file and source sidecars are removed while Slot 2 remains intact.

### Stage boundary

- **Verified on this Linux runtime:** independent legacy Slot 1/Slot 2 loading, a partial-save section update with sibling/other-slot preservation, and new-slot creation/save/reload.
- **Still pending in the agreed runtime sequence:** legacy copy and erase behavior.
- **Not covered:** actual split-format runtime writes (still disabled), migration execution (left default-OFF), iOS/iPadOS target compilation/device behavior, actual power-loss durability, C6 recovery, atomic split-copy replacement, and copy/erase queued-save concurrency.
- The source checkout and executable were not modified in this runtime group. C5 remains IN PROGRESS / NOT ACCEPTED.


## Final owner review and C5 acceptance — 2026-12-20 (D-076)

**Disposition: C5 ACCEPTED WITH DOCUMENTED LIMITATIONS.**

The owner accepted C5 at Shipwright task-004-split-save SHA ba543490519985e9929ac0e6e6f8bb104ea96de8. The source branch head was rechecked against GitHub on 2026-12-20 and matched the accepted SHA.

The completed evidence includes the current-tip 5/5 standalone host suite, 29/29 targeted syntax-only compilation, full Linux build at 7a730c5 plus current-tip incremental rebuild/relink at ba54349, M2/M3b runtime warning checks, M2 same-session fail-closed and fresh-session reclassification, independent legacy-slot loading, partial-save sibling/slot preservation, new-slot creation/save/reload, and a successful legacy copy test with source preservation and destination-sidecar cleanup. See BH-008 through BH-011 in BUILD_HISTORY.md and the dedicated final review packet TASK-004_CHECKPOINT5_FINAL_REVIEW.md.

**Explicit acceptance limitations:** iOS/iPadOS target compilation and device/runtime verification were not performed; legacy-to-split migration was not executed and remains default-OFF; the in-game legacy erase action was not run; no hardware/power-loss durability certification is claimed. These are not represented as passed tests.

**C6 disposition:** deferred, not canceled, until after core multiplayer and Enemy AI feature milestones are built. Recovery chains, platform-specific durability/failure testing, atomic split-copy, erase/concurrency races, and related hardening remain for that later checkpoint.

**Safety boundary:** ordinary split-format runtime writes remain disabled and split-format slots remain read-only in normal gameplay. Migration remains developer-only/default OFF. C5 acceptance does not authorize a PR or merge; those require separate owner approval.

**Next task:** TASK-005 Shared Ordinary Enemy Behavior (Enemy AI), beginning with a focused source audit and two-client vertical-slice design.