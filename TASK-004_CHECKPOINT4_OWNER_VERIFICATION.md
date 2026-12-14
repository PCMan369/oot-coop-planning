# TASK-004 Checkpoint 4 — Owner Build and Runtime Verification

**Recorded:** 2026-12-13  
**Shipwright branch:** `task-004-split-save`  
**Exact source revision tested:** `477696e33992be6fd1ae50c1c72e47cd55c8d488`  
**Scope:** owner-run full-game builds, legacy/new-save smoke tests, and a cross-platform Anchor smoke test after Checkpoint 4 Steps 1–7 were accepted by source review.

This record supplements (and supersedes the earlier pending-build statements in) the Step 7 acceptance record D-052. It does not change the source branch, authorize Checkpoint 5, or implement D-039.

## 1. CachyOS x86_64 — full-game build and save smoke tests

**Environment:** owner's CachyOS PC, Linux x86_64. Exact CMake/Ninja/compiler versions and build execution timestamp were not captured in the chat record.

**Build directory:** `build-cmake-task004`  
**Build command:**

```bash
cmake --build build-cmake-task004 -j4
```

**Launch command:**

```bash
./build-cmake-task004/soh/soh.elf
```

**Result:** owner reported the full-game build completed, asset/ROM extraction proceeded, and the executable launched. The owner then performed these manual tests:

| Test | Result | Notes |
|---|---|---|
| Load transferred vanilla legacy save | PASS | Save appeared and loaded. |
| Modify, save, close game, reopen, and reload | PASS | Changes persisted across a complete restart. |
| Create a new save in a separate empty slot | PASS | New save succeeded; transferred old save remained intact. |
| Saving latency | Observation only | Owner felt saving took slightly longer than normal, but it completed. No timing measurements or repeated benchmark were taken; cause is unknown. |
| Copy a save | NOT TESTED / NOT REPORTED | Keep outstanding. |
| Delete a disposable save | NOT TESTED / NOT REPORTED | Keep outstanding. |
| Pause-menu Reset / Return to Spawn | NOT TESTED / NOT REPORTED | Keep outstanding. |
| Existing damaged/incompatible-slot guards | NOT TESTED MANUALLY | Source-reviewed in Checkpoint 4; no intentional corrupt-file test was performed. |

The save used for the legacy test was vanilla, not Randomizer or Speedrun, per the test plan. The owner transferred a copy and did not overwrite the only original.

### global.sav clarification

The owner initially noticed that other transferred application settings were not applied. Inspection of `SaveManager.cpp` at the tested commit showed that `Save/global.sav` stores only `audioSetting`, `zTargetSetting`, and `language`. Other application settings are maintained separately. The observed behavior was therefore expected, not a Checkpoint 4 regression.

## 2. Intel macOS x86_64 — native full-game build and launch

**Machine:** 2019 16-inch Intel MacBook Pro, x86_64.  
**Repository directory:** `~/Projects/Shipwright-coop`  
**Exact revision:** `477696e33992be6fd1ae50c1c72e47cd55c8d488`

**Toolchain reported:**
- AppleClang 21.0.0.21000101
- CMake 4.4.5
- Ninja 1.13.2
- Homebrew dependencies included `sdl2-compat 2.32.74`, `sdl2_net 2.4.0`, `glew 2.3.1`, `libpng 1.6.59`, `libvorbis 1.3.7`, `libzip 1.12.1`, `nlohmann-json 3.12.0`, `opusfile 0.12_3`, and `tinyxml2 11.0.0`.

CMake configuration command:

```bash
cmake -S . -B build-cmake-coop -G Ninja \
  -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_OSX_ARCHITECTURES=x86_64 \
  -DCMAKE_PREFIX_PATH="$(brew --prefix)"
```

Configuration completed and generated build files successfully. The message `fatal: no tag exactly matches` appeared during version/tag detection but did not stop configuration.

Build command:

```bash
cmake --build build-cmake-coop -j4
```

The build reached the final link step (`[1602/1605] Linking CXX executable soh/soh-macos`) and completed sufficiently for the owner to launch the executable. The owner reported that the Checkpoint 4 changes appeared to work on the Mac as well.

Launch command:

```bash
./build-cmake-coop/soh/soh-macos
```

**Linker warning:** the target was configured for macOS 10.15 while Homebrew dynamic libraries were built for newer macOS versions (some reported 14.0 and others 26.0). The warnings did not prevent linking or local launch on this Intel Mac. This test does **not** prove compatibility with macOS 10.15 or other older macOS versions; revisit the deployment target/dependency compatibility before claiming older-OS support.

Exact build execution time was not captured; the build output was shared on 2026-12-07.

## 3. CachyOS ↔ Intel macOS Anchor smoke test

Both machines used the same Shipwright revision, `477696e33992be6fd1ae50c1c72e47cd55c8d488`.

**Owner report:** “synchronization and Anchor seem to work fine.”

Record this as a **successful owner-reported cross-platform smoke test** for the existing Anchor implementation between CachyOS x86_64 and Intel macOS x86_64.

The conversation did not capture an exact scenario checklist (host direction, reconnect behavior, duration, player count, or specific synchronized game events). Do not infer that every cross-platform matrix scenario passed. This verifies a basic existing Anchor connection/synchronization path only.

**Important scope distinction:** this does not test or implement D-039's session-start/resume merge of every participant's WorldState while preserving each participant's PlayerState. That design remains separate and unimplemented.

## 4. Overall verification status

| Area | Status |
|---|---|
| Checkpoint 4 Steps 1–7 source review/acceptance | ACCEPTED (D-042 through D-052) |
| Standalone `save_codec` host tests | PASS: 2,396 codec checks + 12,923 slot checks, 0 failures (reported before owner builds) |
| Full-game compile/link on CachyOS x86_64 | PASS, owner-reported |
| Full-game launch on CachyOS x86_64 | PASS, owner-reported |
| Vanilla legacy save load/save/restart/reload on CachyOS | PASS |
| New save creation without damaging transferred legacy save | PASS |
| Full-game compile/link on Intel macOS x86_64 | PASS, owner-reported |
| Full-game launch on Intel macOS x86_64 | PASS, owner-reported |
| Existing Anchor synchronization smoke test, CachyOS ↔ Intel macOS | PASS, owner-reported; exact scenario details not captured |
| Copy/delete/Reset / Return to Spawn paths | NOT TESTED / NOT REPORTED |
| Windows, Apple Silicon macOS, iOS/iPadOS builds or sessions | NOT TESTED in this record |
| D-039 multi-participant WorldState merge | NOT IMPLEMENTED / NOT TESTED |
| Checkpoint 5 split-aware writer/migration | NOT AUTHORIZED / NOT IMPLEMENTED |

## 5. Current boundaries and next work

- Keep Shipwright on `task-004-split-save` at `477696e33992be6fd1ae50c1c72e47cd55c8d488` for reproducing these results.
- No merge or PR has been authorized or performed.
- Checkpoint 5 remains unauthorized. Do not implement split-save writing or migration.
- D-039 remains a separate requirement and is not satisfied by this baseline Anchor smoke test.
- Before the next implementation checkpoint, optionally finish the remaining owner UI smoke tests: copy, delete a disposable save, and Reset / Return to Spawn.
- The next major design/implementation work should explicitly plan D-039's all-participant WorldState merge, including field-specific conflict rules and preservation of each participant's PlayerState. Do not use blanket numeric maximum or bitwise OR for all fields.
- The CachyOS repository directory was not captured in this record. To locate its existing build from a CachyOS terminal, use:

```bash
find ~ -type f -path '*/build-cmake-task004/soh/soh.elf' -print 2>/dev/null
```

- The MacBook repository is `~/Projects/Shipwright-coop`; its build directory is `build-cmake-coop`.
