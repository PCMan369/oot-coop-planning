# TASK-004 Checkpoint 5 — implementation draft report

**Date:** 2026-12-15  
**Status:** Local implementation draft prepared; not committed to Shipwright and not accepted.

## Baseline and input package

- Target repository/branch: PCMan369/Shipwright, task-004-split-save.
- Required baseline: 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- The owner supplied Shipwright-C5-source.zip after confirming that branch and HEAD locally. The archive contained 2,762 entries under Shipwright/, no .git directory, no ROM/assets/build paths, and neither of the owner's untracked paths (SoHTimeSplitData.json or mods/).
- Work was performed against an untouched extraction of that source package. The package itself and the owner's local untracked files were not modified.

## Draft source changes

Nine files are changed in the local working tree:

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
- Checked the nine changed files for trailing whitespace; none found.
- Generated a unified patch and tested it against a fresh extraction of the uploaded baseline. The patch dry-run succeeded; after applying it, all nine changed files matched the local working tree byte-for-byte.

## Not verified / remaining work

- SaveManager.cpp and SaveManager.h have not been syntax-compiled or linked into Shipwright. The full-game build was not run.
- The full ownership-codec and slot-classifier test suites, Python golden-vector parity, and supplied-save test runs were not performed because nlohmann_json and the golden fixture directory were unavailable.
- SaveManager integration cases remain untested here: actual metadata equivalence, fileType refusal gates, sibling/partial-save preservation, migration backup failure handling, split-copy identity/sidecar behavior, erase-versus-queued-save, and runtime save/load behavior.
- No owner CachyOS or Intel macOS build/runtime test has been run on this draft. No durability or power-loss guarantee is claimed; filesystem behavior still needs platform/device verification.
- Checkpoint 6 recovery work (.prev recovery, corruption-only fallback/quarantine, platform durability certification and its expanded failure matrix) remains outside this implementation and is not authorized.
- The implementation has not been committed or pushed to Shipwright. No PR or merge was created.

## Deliverables and exact next action

The local patch is intended for the exact baseline above. Apply it from the root of a matching Shipwright checkout with patch -p1. Then compile the touched game sources in the owner's configured CachyOS build environment, run the full codec/classifier host tests with the planning repository tools/golden fixtures, and resolve any compile/test findings before treating Checkpoint 5 as review-ready. Keep ordinary runtime split writes disabled and migration default OFF throughout review.


## MacBook source review — 2026-12-16

- A concrete C compilation blocker was found: `SaveManager.h` is included by C translation units including `z_play.c`, `z_sram.c`, and file-select sources, but the draft included `AtomicSaveFile.h` and `SaveWriteGate.h` before the existing `#ifdef __cplusplus`. Those headers include C++-only standard library headers. An incremental correction patch moves both includes inside the C++ guard.
- The review correction also removes the atomic helper's nested `.pre-split.bak.temp` staging file during sidecar cleanup and keeps assert-based test checks enabled in Release configurations.
- The incremental correction patch applies cleanly to the C5 draft. The standalone Release-configured Linux tests still pass 2/2 after the correction. This does not compile `SaveManager.cpp` or validate a game build.
- Additional review item before C5 acceptance: `CommitSnapshotSync` verifies the final file by byte-for-byte read-back through `WriteFileAtomically`, but the plan describes an explicit re-parse and identity check for the synchronous snapshot. Confirm whether byte-identical read-back is accepted as sufficient or add the specified structured verification.
- Remaining verification blockers are unchanged: `nlohmann_json` and the planning golden fixtures are unavailable in this workspace, so codec/classifier tests and actual SaveManager compilation remain unverified. Checkpoint 6 remains unauthorized.
