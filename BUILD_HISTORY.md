# Build History

Record each meaningful local or CI build attempt. This is an evidence log, not a list of planned builds. Never mark a build successful based only on a workflow definition or a compile-symbol scan.

## Required fields for each entry

- Date and time (include timezone where known)
- Repository and branch
- Commit SHA
- Pinned Shipwright, libultraship, Anchor, and relevant dependency revisions
- Target OS, architecture, and device/simulator
- Toolchain / SDK / Xcode / compiler versions
- Workflow or exact local command
- Result: passed / failed / cancelled / incomplete
- What was actually verified (compile, link, package, launch, network join, gameplay test)
- Logs/artifacts and troubleshooting entry links

## Initial baseline — 2026-11-27

### BH-000 — iOS Anchor build workflows inspected; active IPA path clarified

| Field | Evidence |
|---|---|
| Repository | PCMan369/harkinianpad |
| Diagnostic branch inspected | codemagic/anchor-ios-symbol-check |
| Active owner-confirmed branch | codemagic/anchor-ios-unsigned-ipa |
| Diagnostic-branch commit at audit | 7b1f5f4abf72d060adb5d137692ab57b497fd4da |
| Active unsigned-IPA branch commit at audit | e0d0b63e59340627034c7ae11ae8e840a30bed34 |
| Shipwright pin | PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030 |
| libultraship pin | chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd |
| Build target | iOS arm64 device .app |
| Build environment in workflow | Codemagic Mac mini M2, Xcode 26.3 |
| Diagnostic workflow purpose | Unsigned compile plus Anchor / SDL2_net symbol and local-network-permission checks |
| Active IPA workflow | harkinianpad-anchor-ios-unsigned-ipa in codemagic/anchor-ios-unsigned-ipa; compiles, packages and audits an unsigned IPA |
| IPA packaging | Not performed by the symbol-check workflow; performed by the separate owner-used unsigned-IPA workflow |
| Result status | Workflow definition inspected; do not record as a passing build until the actual build log/result is attached |
| Evidence | codemagic.yaml on the branch; see REPO_MAP.md |

This entry records inspected workflow configuration and the owner's clarification of the active workflow. It does not identify or validate a specific Codemagic run; attach a run ID/log before recording a particular build result.

## Build entries

Add one entry per relevant build attempt. A suggested compact format:

    ### BH-NNN — Short description

    - Date:
    - Repository / branch / commit:
    - Source pins:
    - Platform / architecture / device:
    - Toolchain:
    - Command / workflow:
    - Result:
    - Verified:
    - Not verified:
    - Logs / artifacts:
    - Related troubleshooting:

## Owner-reported verification — recorded 2026-12-13

The owner supplied the following build and runtime results for Shipwright `task-004-split-save` at `477696e33992be6fd1ae50c1c72e47cd55c8d488`. Exact CachyOS execution date/toolchain versions were not captured; the Intel macOS build output was shared on 2026-12-07. These are owner-reported local results, not CI artifacts.

### BH-001 — CachyOS x86_64 full-game build and save smoke tests

- **Execution date:** December 2026; exact date/time not captured. Results confirmed by owner by 2026-12-13.
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- **Source pins:** exact Shipwright commit above. libultraship/Anchor submodule SHAs and full dependency/toolchain manifest were not captured in this report.
- **Platform:** CachyOS Linux x86_64, owner's PC.
- **Toolchain:** build directory had already been configured as `build-cmake-task004`; exact CMake/Ninja/compiler versions not recorded.
- **Build command:** `cmake --build build-cmake-task004 -j4`.
- **Launch command:** `./build-cmake-task004/soh/soh.elf`.
- **Result:** PASS, owner-reported full-game build and launch.
- **Verified:** transferred vanilla legacy save loaded; a change was saved; game closed/reopened; saved state reloaded. A new save was created in a separate empty slot and the transferred old save remained intact.
- **Observation:** save operation subjectively seemed a little slower than normal but completed. No timings/repeated benchmark, so do not characterize as a regression.
- **Not verified:** copy, delete, Reset / Return to Spawn, intentional corrupt-save handling, split-save writes/migration, other OS/architectures.
- **Evidence:** owner report in conversation; see `TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md`. No build log artifact committed.

### BH-002 — Intel macOS x86_64 full-game build and launch

- **Execution date:** build output shared 2026-12-07; exact start/end time not captured.
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- **Platform:** 2019 16-inch Intel MacBook Pro, macOS x86_64.
- **Toolchain:** AppleClang 21.0.0.21000101; CMake 4.4.5; Ninja 1.13.2. Homebrew dependencies included SDL2 compatibility 2.32.74, SDL2_net 2.4.0, GLEW 2.3.1, libpng 1.6.59, libvorbis 1.3.7, libzip 1.12.1, nlohmann-json 3.12.0, opusfile 0.12_3 and tinyxml2 11.0.0.
- **Configure command:** `cmake -S . -B build-cmake-coop -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_OSX_ARCHITECTURES=x86_64 -DCMAKE_PREFIX_PATH="$(brew --prefix)"` (entered as a multiline command).
- **Build command:** `cmake --build build-cmake-coop -j4`.
- **Launch command:** `./build-cmake-coop/soh/soh-macos`.
- **Result:** PASS, owner-reported configure, full link/build and launch.
- **Warnings:** configure emitted `fatal: no tag exactly matches` during Git tag detection but still completed. Linker warned that the project targeted macOS 10.15 while Homebrew dylibs were built for newer macOS versions (14.0 and 26.0). Warnings did not block local launch.
- **Compatibility caveat:** local launch on this Mac passed; this does not establish that the executable or those dependencies work on macOS 10.15/older systems.
- **Not verified:** macOS Apple Silicon, older macOS versions, Windows, iOS/iPadOS.
- **Evidence:** owner-supplied build output and report; see `TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md`. No full build log artifact committed.

### BH-003 — Existing Anchor smoke test: CachyOS ↔ Intel macOS

- **Date:** owner report received by 2026-12-13; exact session date/time not captured.
- **Source identity:** both game builds at Shipwright `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- **Platforms:** CachyOS x86_64 and Intel macOS x86_64.
- **Result:** PASS at smoke-test level; owner reports “synchronization and Anchor seem to work fine.”
- **Verified:** a cross-platform Anchor connection and synchronization path was exercised according to the owner.
- **Not captured:** precise host/client direction, player count, reconnect behavior, duration, or synchronized event list. Do not infer exhaustive cross-platform or all matrix coverage.
- **Scope:** this is existing Anchor behavior only; it does not test D-039's multi-participant WorldState merge.

Full details and limitations: [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md).
## Release matrix

| Multiplayer build ID | Windows x64 | Linux x64 | macOS Intel | macOS Apple Silicon | iOS | iPadOS | Cross-platform session |
|---|---|---|---|---|---|---|---|
| No co-op release validated yet | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded |

Update this matrix only when evidence exists for the exact compatible source/protocol/save-schema identity.


### BH-004 — TASK-004 C5 targeted Linux syntax compilation

- **Execution date:** 2026-12-17 (CachyOS local time; exact minute not captured).
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`.
- **Source pins:** libultraship `3aef4880ed40ad6f5a080c78b41da2c957cd3cfd`; Torch `2ab12fe9660aec04e02ee89fe81baed304a1a1d6`.
- **Platform:** CachyOS Linux rolling, x86_64, owner's PC.
- **Toolchain:** GCC/G++ 16.2.1; CMake 4.5.1; Ninja 1.13.2; Python 3.12.16. Debug configuration generated from the repository's top-level CMake project. The actual per-translation-unit flags were taken from `build-c5-syntax/compile_commands.json`.
- **Configure command:** `cmake -S . -B build-c5-syntax -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++`.
- **Compile method:** selected every CMake-database translation unit directly including `SaveManager.h`, plus `SaveManager.cpp` and `AtomicSaveFile.cpp`; replaced object generation with `-fsyntax-only`. No objects or full-game executable were built.
- **Result:** **PASS — 28/28 translation units, 0 failures**.
- **Verified:** `SaveManager.cpp`, `AtomicSaveFile.cpp`, all 26 other selected C/C++ translation units including `SaveManager.h`, and the updated C/C++ header compatibility all pass GCC syntax compilation using the real project compile flags.
- **Not verified:** object generation, linking, full-game build, launch, runtime save/load, copy/erase behavior, platform durability/power-loss behavior, or other OS/architectures.
- **Logs / artifacts:** owner-provided terminal output in the TASK-004 C5 conversation; no log file artifact saved.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.


### BH-005 — TASK-004 C5 incremental Linux build/link after modal viewport fix

- **Execution date:** 2026-12-19 (CachyOS MacBook local time; terminal executable timestamp 21:30:34 -0800).
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Source pins:** existing configured checkout and pinned submodules in `~/Projects/Shipwright-C5-Stage2`; no submodule changes were made for this build.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Toolchain:** CMake 4.5.2; Ninja 1.13.2; GCC/G++ 16.2.1 as configured in the existing build.
- **Command:** `cmake --build "$BUILD" --parallel 2`, reusing `~/Projects/Shipwright-C5-Stage2/build-c5`.
- **Result:** **PASS — incremental build and link completed.**
- **Configuration notes:** the Ninja glob check found three generated custom-shader files and reran CMake. Configure printed a non-fatal exact-Git-tag lookup message and a non-fatal missing-ImageMagick warning; generation completed.
- **Verified:** updated `SohModals.cpp` compiled and the Linux executable linked at `ba54349`. Resulting executable: `build-c5/soh/soh.elf`, 912,567,688 bytes.
- **Not verified by this build:** iOS/iPadOS compilation/device behavior, M2 uncertain-write warning behavior, real save/load/copy/erase semantics, or platform durability/power-loss guarantees.
- **Logs / artifacts:** owner-provided terminal output in the TASK-004 C5 conversation; no full build log artifact saved.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.


### BH-006 — Owner-run M2 SaveManager uncertain-write runtime verification (no new build)

- **Execution date:** December 19, 2026 (CachyOS local time, UTC-08:00); injected failure logged at 22:59:55.263 and blocked follow-up save logged at 23:02:12.120.
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Source pins:** reused the existing checkout, configured build, and previously linked executable; no submodule or source changes.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Toolchain:** no compilation/build in this verification. Reused executable previously built with GCC/G++ 16.2.1, CMake 4.5.2, and Ninja 1.13.2.
- **Runtime command/environment:** launched `build-c5/soh/soh.elf` with `SHIP_HOME=build-c5/stage4-sandbox` and `LD_PRELOAD=/tmp/c5-m2-fsync-shim.so`.
- **Fixture:** disposable slot 2 copy of an iPad-originated vanilla legacy save. Original input SHA-256 and untouched reference-copy SHA-256: `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`. The save was confirmed legacy (`fileType: 0`, base section version 4, no world/player sections) and loaded into Kokiri Forest. Original and reference copies remained unchanged.
- **Failure injection:** a temporary one-shot `LD_PRELOAD` shim was independently tested. It allowed regular-file `fsync`, and injected `EIO` only for a directory descriptor resolving exactly to the disposable sandbox's `Save` directory. The trigger was armed immediately before one manual save; file-data sync and atomic replacement were not intercepted.
- **Result:** **PASS for Linux M2 runtime behavior.** At 22:59:55.263, SaveManager reported slot 1 / sequence 1 as `INDETERMINATE` after replacement because parent-directory sync confirmation failed; the owner observed the **Save Could Not Be Confirmed** popup.
- **Fail-closed follow-up:** at 23:02:12.120, a second same-session save attempt logged `SaveSection: refusing to write to slot 1 with non-OK status 4`. The save hash remained `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885`; no .temp file remained.
- **Disk state:** replacement file remained valid legacy JSON. It differed from the original input; untouched reference copy retained the original SHA-256. No .temp, .prev, or .pre-split.bak sidecars remained. The one-shot trigger was consumed.
- **Verified:** Linux SaveManager post-replacement INDETERMINATE result, visible warning, and subsequent same-session write refusal.
- **Not verified:** actual storage/hardware failure or power-loss durability; independent runtime observation of success-hook/metadata suppression; fresh-session reclassification and save after re-read; iOS/iPadOS compilation/device behavior; broad runtime save/load/copy/erase coverage.
- **Stage classification:** runtime verification only; **no build attempt** and no new executable produced. C5 remains IN PROGRESS / NOT ACCEPTED.
- **Logs/artifacts:** owner-provided terminal output in the TASK-004 C5 conversation; no complete log or shim source was committed. Temporary shim and trigger lived under `/tmp`.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.



### BH-007 — Owner-run M2 fresh-session reclassification and recovery runtime verification (no new build)

- **Execution date:** December 19, 2026 (CachyOS local time, UTC-08:00); successful manual-save log at 23:10:41.754.
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Source pins:** reused the existing checkout, configured `build-c5`, and already-linked executable; no source or submodule changes.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Build/toolchain:** no compilation or build attempt. Reused the executable previously built with GCC/G++ 16.2.1, CMake 4.5.2, and Ninja 1.13.2.
- **Runtime command/environment:** relaunched `build-c5/soh/soh.elf` with `SHIP_HOME=build-c5/stage4-sandbox` and `LD_PRELOAD=/tmp/c5-m2-fsync-shim.so`. The shim remained loaded but unarmed; `/tmp/shipwright-c5-m2-fsync-arm` was absent and no failure was injected.
- **Pre-relaunch state:** game process stopped normally; disposable slot 2 save SHA-256 was `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885`; untouched reference SHA-256 was `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`; no save sidecars or armed trigger remained.
- **Fixture and restart result:** reused the disposable slot 2 copy of the iPad-originated vanilla legacy save. After relaunch, the owner observed slot 2 displayed normally on the save-selection screen and confirmed it loaded into gameplay.
- **Write result:** one manual save completed. At 23:10:41.754, the runtime logged `[SaveManager.cpp:1831] [info] Save File Finish - fileNum: 1`.
- **Disk verification:** `Save/file2.sav` changed to SHA-256 `986c20bcf5dc49cf49a90266f336235911c75ee8ee9d0cc882d76df0e6454561`; JSON parsing passed. The untouched reference retained SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`. The failure trigger remained absent and no `.temp`, `.prev`, or `.pre-split.bak` sidecars existed.
- **Result:** **PASS for the focused fresh-session M2 reclassification/recovery check on Linux.** The slot was recognized and loaded after restart, and a new manual save completed successfully; the on-disk content changed.
- **Not verified:** iOS/iPadOS compilation/device behavior; actual storage/hardware failure or power-loss durability; independently instrumented metadata/success-hook suppression; broader runtime save/load/copy/erase coverage.
- **Stage classification:** runtime verification only; **no build attempt** and no new executable produced. This completes the fresh-session follow-up to BH-006, not overall C5 acceptance.
- **Logs/artifacts:** owner-provided terminal output in the TASK-004 C5 conversation; no complete runtime log artifact saved.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.



### BH-008 — Current-tip expanded C5 standalone host-test rerun

- **Execution date:** December 20, 2026 (CachyOS local date; exact execution time not separately captured).
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Source pins:** exact Shipwright SHA above; source checkout was clean before and after. Planning fixtures came from `PCMan369/oot-coop-planning` working checkout `~/Projects/oot-coop-planning-Stage1` at `9b8767a`.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Toolchain:** GNU/G++ 16.2.1; CMake configured the standalone project in Release mode. Exact CMake version was not captured in the supplied output.
- **Build directory:** reused `~/Projects/Shipwright-C5-Stage2/build-c5`; isolated host test build in `build-c5/host-tests`.
- **Configure command:** `cmake -S "$SRC/save_codec" -B "$HOST_BUILD" -DOOT_GOLDEN_DIR="$PLAN/tools/golden" -DCMAKE_BUILD_TYPE=Release`.
- **Build command:** `cmake --build "$HOST_BUILD" --parallel 2`.
- **Test command:** `ctest --test-dir "$HOST_BUILD" --output-on-failure`.
- **Fixtures:** `$PLAN/tools/golden`, 70 files present.
- **Result:** **PASS — 5/5 tests, 0 failures**, total CTest time 19.37 seconds. Passed: `ootsplit_codec_golden` (10.51 s), `ootsplit_slot_golden` (8.76 s), `save_file_storage_test` (0.04 s), `save_write_gate_test` (0.06 s), `atomic_save_file_test` (0.00 s).
- **CTest enumeration note:** `ctest -N` ran before compilation and printed expected executable-not-found notices while listing the five registered tests. All targets were then built successfully before the actual 5/5 CTest run.
- **Verified:** current-tip standalone codec/classifier golden tests, SaveFileStorage host tests, save-write gate test, and atomic-save test all pass with warnings-as-errors configured by the standalone CMake project.
- **Not verified:** game/SaveManager translation-unit compilation, full game build/link, launch, runtime save/load/copy/erase, iOS/iPadOS compile/device behavior, or platform durability/power-loss guarantees.
- **Stage classification:** D-075 Stage 1 current-tip host-test rerun; no game build, launch, save-file operation, or source modification. Stage 2 remains a separate owner-approval gate.
- **Logs/artifacts:** owner-supplied terminal output in the TASK-004 C5 conversation; no separate log artifact saved.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.



### BH-009 — Current-tip C5 targeted syntax-only compilation rerun

- **Execution date:** December 20, 2026 (CachyOS local date; exact execution time not separately captured).
- **Repository / branch / commit:** `PCMan369/Shipwright`, `task-004-split-save`, `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Source pins:** exact Shipwright SHA above; no source or submodule changes. Existing compile database came from `~/Projects/Shipwright-C5-Stage2/build-c5`.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Toolchain:** GCC/G++ 16.2.1. Existing project CMake configuration and real compiler commands/flags were reused.
- **Selection:** 29 translation units: `AtomicSaveFile.cpp`, `SaveFileStorage.cpp`, `SaveManager.cpp`, and 26 selected C/C++ consumers directly including `SaveManager.h`.
- **Method:** ran each selected compile command with object/dependency-output options removed and `-fsyntax-only` appended.
- **Result:** **PASS — 29/29 translation units, 0 failures.**
- **Verified:** the three SaveManager/storage implementation units and all 26 selected C/C++ consumers pass syntax checking at the current source tip.
- **Not verified:** object compilation, linking, full-game build, launch/runtime behavior, iOS/iPadOS target compilation or device behavior.
- **Stage classification:** D-075 Stage 2 current-tip syntax-only rerun; no object files, binary, build/link, runtime save operation, or source modification.
- **Logs/artifacts:** owner-supplied output in the TASK-004 C5 conversation; full compiler log preserved locally at `/tmp/c5-stage2-syntax-current.log`.
- **Related report:** `TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md`.


### BH-010 — Owner-run Stage 4 legacy-slot load, partial-save, and new-slot runtime checks

- **Execution date:** December 20, 2026 (CachyOS local date; exact execution time not captured).
- **Repository / branch / source SHA:** PCMan369/Shipwright, task-004-split-save, ba543490519985e9929ac0e6e6f8bb104ea96de8.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Executable:** reused ~/Projects/Shipwright-C5-Stage2/build-c5/soh/soh.elf; no rebuild or source modifications.
- **Runtime isolation:** separate SHIP_HOME sandboxes: stage4-multislot-sandbox, stage4-newslot-sandbox, and the prepared stage4-legacy-copyerase-sandbox. The earlier M2/M3b sandbox and known-good source fixture were not used as writable targets.

**Two-slot independent load and partial-save preservation — PASS**
- Slot 1 loaded into gameplay with **17 rupees**; Slot 2 independently loaded with **29 rupees**.
- Baseline hashes: Slot 1 84c267765386325ca3cea0b0296e1be4f7428650618aff20bbf4598fffd397b4; Slot 2 fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88.
- The owner triggered Instant Age Change → Change Age with Slot 1 active. The age change worked and invoked the entrance-discovery partial-save path.
- Post-save Slot 1 hash: 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc. Only sohStats changed according to the section-level hash comparison; all other sections remained the same.
- Slot 2 remained byte-identical to baseline: fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88.
- **Result:** PASS for the intended partial section write, sibling preservation, and independent slot isolation.

**New-slot creation/save/reload — PASS**
- Separate sandbox started with Slot 1 at 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc and no Slot 2 file.
- Owner created a new game in Slot 2, collected a rupee, saved normally, exited, and reloaded it; the rupee remained present.
- Slot 1 remained unchanged. New Slot 2 was valid JSON, 43,648 bytes, with all five expected legacy sections; SHA-256 3ea7d269c1daece1ef5a8e1205cb845a86242c92a208a6c05ba2f88a86681119.
- **Result:** PASS for new-slot creation, normal save persistence and reload.

**Legacy copy/erase preparation — pending**
- Third sandbox: stage4-legacy-copyerase-sandbox.
- Known-good source fixture: ~/Downloads/c5-m2-ipad-source.sav, SHA-256 f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869; disposable Slot 1 has the same hash; Slot 2 is absent.
- Six 27-byte sentinel sidecars were created for Slot 1 and Slot 2 (.temp, .prev, .pre-split.bak). These contain test text, not recovery data. No in-game copy/erase operation has yet run.
- **Not verified in BH-010:** copy behavior, erase behavior, destination/source sidecar semantics, split-format copy, concurrency, recovery, or actual durability.

- **Stage classification:** D-075 Stage 4 Linux runtime work; the load/partial/new-slot group passed, while legacy copy/erase remains the next owner-run check. No build, link, source modification, migration, or split-format runtime write occurred.
- **Related report:** TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md.


### BH-011 — Owner-run legacy copy runtime verification and C5 closeout

- **Execution date:** December 20, 2026 (CachyOS local date).
- **Repository / branch / source SHA:** PCMan369/Shipwright, task-004-split-save, ba543490519985e9929ac0e6e6f8bb104ea96de8.
- **Platform / executable:** CachyOS Linux x86_64; reused build-c5/soh/soh.elf; no rebuild or source edits.
- **Sandbox:** stage4-legacy-copyerase-sandbox, launched with SHIP_HOME. The original downloaded iPad save remained untouched.
- **Fixture:** Slot 1 was a disposable copy of the legacy fixture with SHA-256 f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869. Slot 2 was empty before the in-game copy.
- **Result:** PASS. After copying Slot 1 to Slot 2 in-game, both main files had the same SHA-256 as the original fixture. Slot 1 source content was unchanged. Destination Slot 2 .temp, .prev, and .pre-split.bak test sentinels were removed; Slot 1 source sentinels remained.
- **Not run:** the in-game legacy erase action was not performed. Slot 1's disposable main file and sidecar sentinels remained after copy verification. Do not report erase as a runtime pass.
- **Scope:** this verifies the legacy copy path and destination sidecar cleanup in this Linux runtime. It does not prove atomic split-copy replacement, erase concurrency, queued-save invalidation, crash recovery, or platform durability.
- **Stage classification:** final D-075 Stage 4 focused runtime evidence. No source changes, build, migration, or normal split-format runtime write occurred.
- **Disposition:** the owner accepted C5 with documented limitations under D-076. C6 testing is deferred until after core multiplayer and Enemy AI milestones.

## BH-012 — Owner-reported TASK-005 respawn-correction builds and runtime validation — 2026-12-24

| Field | Evidence |
|---|---|
| Repository | `PCMan369/Shipwright` |
| Branch | `task-005-respawn-reconciliation` |
| Commit SHA | `c080498eacfd201b0d4d0595dd9a1b12705dcdfa` |
| Base | `a0d80689a128a56cecef766b01969944a965ecfa` |
| Target OS / systems | Both CachyOS clients (owner-reported) |
| Build target | Both game builds; owner reported both games built and running |
| Toolchain / dependency pins | Not supplied in the owner report; do not infer |
| Build command / logs | Not supplied; owner-reported successful builds |
| Runtime result | Passed the focused two-client respawn matrix: Player 1 respawn, Player 2 respawn, other player retains Tektite visibility, Tektites continue attacking, and both players can damage Tektites |
| Host protocol suite | Not confirmed as run |
| Scope | Evidence applies to this exact SHA only. It does not verify descendant `adb53a4`. |
| Related report | [TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md](TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md) |



## BH-013 — Owner-run TASK-005 re-entry protocol host tests — 2026-12-26

| Field | Evidence |
|---|---|
| Repository | `PCMan369/Shipwright` |
| Branch | `task-005-reentry-handshake` |
| Commit SHA | `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` |
| Parent | `c080498eacfd201b0d4d0595dd9a1b12705dcdfa` |
| Target OS / machine | Owner's CachyOS environment; exact device/architecture not separately restated |
| Configure command | `cmake -S "$PWD/enemy_sync_tests" -B /tmp/oot-enemy-sync-tests` from repository root |
| Build command | `cmake --build /tmp/oot-enemy-sync-tests` |
| Test command | `ctest --test-dir /tmp/oot-enemy-sync-tests --output-on-failure` |
| Result | **Passed:** 100% tests passed, 0 tests failed out of 1 |
| Scope | One CTest executable runs the pure EnemySyncProtocol assertions, including snapshot retry conditions and retry budget. Does not verify full game compile/link or runtime networking. |
| Full game builds | Pending on both clients for this exact SHA |
| Runtime re-entry test | Pending on this exact SHA |
| Related report | [TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md](TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md) |



## BH-014 — Owner-reported TASK-005 two-client build and smoke test — 2026-12-26

| Field | Evidence |
|---|---|
| Repository | `PCMan369/Shipwright` |
| Branch / candidate | `task-005-reentry-handshake` |
| Candidate SHA | `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` (active task SHA; owner did not separately echo local HEAD after the smoke test) |
| Target OS / clients | Two CachyOS clients (owner-reported) |
| Build / launch | Owner reported both clients were built and launched successfully; exact commands, toolchain versions, and logs were not supplied |
| Shared enemy sync | Passed smoke check: both clients saw the same enemy and both players could attack it |
| Player departure | Passed quick check: synchronization remained functional when one player left |
| Death / respawn | Passed quick check: both clients saw the enemy after respawn |
| Overall result | **Owner-reported focused smoke-test pass**; not an exhaustive regression or production-readiness certification |
| Still unverified | Repeated/bidirectional area re-entry, solo-fallback runtime behavior, extended session stability |
| Prior host suite | BH-013: `enemy_sync_tests` passed 1/1 on this SHA |
| Review gate | Ready for the planned read-only Claude review after confirming local HEAD is the exact candidate SHA |
| Related report | [TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md](TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md) |

