# TASK-004 Checkpoint 5 — implementation and review report

**Date:** 2026-12-17  
**Status:** WIP implementation published to `PCMan369/Shipwright` branch `task-004-split-save`; not accepted. The branch is 14 commits ahead of the accepted Checkpoint 4 baseline. No PR or merge exists.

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

- SaveManager.cpp and SaveManager.h have not been syntax-compiled or linked into Shipwright. The full-game build was not run.
- The standalone C++ ownership-codec and slot-classifier CTest golden suites have since passed on the owner's CachyOS host (see the 2026-12-17 test record below). Python golden-vector parity and supplied-save test runs remain unperformed.
- SaveManager integration cases remain untested here: actual metadata equivalence, fileType refusal gates, sibling/partial-save preservation, migration backup failure handling, split-copy identity/sidecar behavior, erase-versus-queued-save, and runtime save/load behavior.
- The owner completed a CachyOS Linux standalone host build and all four host tests passed. No full-game build or runtime test has been run. No durability or power-loss guarantee is claimed; filesystem behavior still needs platform/device verification.
- Checkpoint 6 recovery work (.prev recovery, corruption-only fallback/quarantine, platform durability certification and its expanded failure matrix) remains outside this implementation and is not authorized.
- The implementation is now committed to Shipwright branch `task-004-split-save` in 14 WIP commits after baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488`; current tip is `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`. No PR or merge was created.

## Deliverables and exact next action

The published branch is based on the exact accepted baseline above. The owner's MacBook checkout was safely fast-forwarded to the published branch tip `63388ae`; the pre-sync draft remains preserved in a stash and was not reapplied. The owner then used a separate clean sparse checkout on CachyOS for host verification. The four standalone host tests and full C++ codec/classifier golden tests now pass at `63388ae`. Next, syntax-compile the changed SaveManager/game sources within the approved Linux host-only scope, resolve any failures, and review remaining integration gaps before treating Checkpoint 5 as review-ready. Keep ordinary runtime split writes disabled and migration default OFF throughout review.


## MacBook source review — 2026-12-16

- A concrete C compilation blocker was found: `SaveManager.h` is included by C translation units including `z_play.c`, `z_sram.c`, and file-select sources, but the draft included `AtomicSaveFile.h` and `SaveWriteGate.h` before the existing `#ifdef __cplusplus`. Those headers include C++-only standard library headers. An incremental correction patch moves both includes inside the C++ guard.
- The review correction also removes the atomic helper's nested `.pre-split.bak.temp` staging file during sidecar cleanup and keeps assert-based test checks enabled in Release configurations.
- The incremental correction patch applies cleanly to the C5 draft. The standalone Release-configured Linux tests still pass 2/2 after the correction. This does not compile `SaveManager.cpp` or validate a game build.
- Follow-up commit `823c7e0` adds `WriteVerifiedSaveFileAtomically` to `SaveManager.cpp`. It reopens and reparses the replaced file, compares canonical JSON, requires `ClassifySlot` to return the expected Legacy/Split class, and for split saves compares `world.campaign.id` and `player.playerId`. It is used for threaded writes, synchronous writes, both migration stages, and split-copy replacement. Post-replacement verification failures return `INDETERMINATE`.
- The copy source-existence check and erase post-removal existence check now use `std::error_code` overloads and log inspection failures instead of allowing those checks to throw unexpectedly. The gate logic itself was not changed: the accepted plan specifies the highest committed sequence as the stale-request fence. Commit `63388ae` adds an explicit lower-sequence regression test for that rule.
- Earlier standalone Linux gate/atomic tests had passed 2/2 on the prior reviewed draft, but the current branch after `823c7e0` and `63388ae` has not been re-run. `nlohmann_json` and `tools/golden` were unavailable in the earlier workspace; current full codec/classifier tests and actual SaveManager compilation remain unverified. Checkpoint 6 remains unauthorized.


## CachyOS Linux host-test rerun — 2026-12-17

- The owner ran the tests from a separate clean sparse checkout at `~/Projects/TASK-004-C5-host-tests/Shipwright`; the script verified the exact branch revision `63388ae9ebfad9a675e8691e772124c80cd6a794`.
- CMake configured the standalone `save_codec` project in Release mode with the planning repository's `tools/golden` fixture directory. The build completed successfully and all four test targets were present.
- CTest result: **4/4 passed** (100%, total 16.14 seconds):
  - `ootsplit_codec_golden` — PASS, 8.78 s
  - `ootsplit_slot_golden` — PASS, 7.29 s
  - `save_write_gate_test` — PASS, 0.06 s
  - `atomic_save_file_test` — PASS, 0.00 s
- This verifies the standalone Linux host components and the C++ ownership-codec/slot-classifier golden suites at the current C5 branch tip. It does not compile `SaveManager.cpp`, link or run Shipwright, validate runtime save/load integration, or establish platform durability/power-loss guarantees.


## Owner-run CachyOS host tests — 2026-12-17

- The owner ran the tests from a separate clean sparse checkout at `~/Projects/TASK-004-C5-host-tests/Shipwright`. The setup script verified exact revision `63388ae9ebfad9a675e8691e772124c80cd6a794`.
- CMake configured the standalone `save_codec` project in Release mode with the planning repository's `tools/golden` fixture directory. The build completed and all four test targets were present.
- CTest result: **4/4 passed** (100%, total 16.14 seconds):
  - `ootsplit_codec_golden` — PASS, 8.78 s
  - `ootsplit_slot_golden` — PASS, 7.29 s
  - `save_write_gate_test` — PASS, 0.06 s
  - `atomic_save_file_test` — PASS, 0.00 s
- This verifies the standalone Linux host components and the C++ ownership-codec/slot-classifier golden suites at `63388ae`. It does not compile `SaveManager.cpp`, link or run Shipwright, validate runtime save/load integration, or establish platform durability/power-loss guarantees.

## SaveManager source-review follow-up — 2026-12-17

- Review identified a narrow race in `Save_LoadFile()`: after `PrepareLoad()` released `saveMtx`, the C entry point published a non-OK slot status without the lock. A queued worker could acquire the mutex in that gap, still observe the previous `SAVE_LOAD_OK`, and attempt a write to a file that had just failed parse/classification.
- Commit `a3f3f7f` moves publication of `valid = false` and the refusal `slotStatus` into `PrepareLoad()` while its existing `saveMtx` lock is held, and removes the unlocked duplicate status writes from `Save_LoadFile()`. The corresponding comments were clarified in `eee6f0f` and `a5bc9ce`.
- Current branch tip is `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, 14 commits ahead of the accepted baseline, with the same nine changed source paths. The 4/4 host-test run above predates this game-side-only follow-up; those tests do not compile the changed SaveManager integration.
- The new source change has not yet been compiled. SaveManager/game syntax compilation, full-game build, runtime integration, and platform durability verification remain outstanding. No PR or merge exists.
