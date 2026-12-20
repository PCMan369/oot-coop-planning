# Current Task and Handoff State

> **Authority:** This is the sole live execution-state document. It records the active task, checkpoint, current evidence, blockers, and next action. Owner policy remains in [DECISIONS.md](DECISIONS.md); task scope and acceptance requirements remain in the applicable approved plan.

## Active task — TASK-004 Checkpoint 5: SaveManager split-save integration

**Status: IN PROGRESS — D-075 Stages 1–3 passed at exact source SHA ba543490519985e9929ac0e6e6f8bb104ea96de8; the current-tip expanded host suite passed 5/5, targeted syntax compilation passed 29/29, and the Linux full build/link passed. Stage 4 Linux runtime checks have verified the M3b startup warning, M2 INDETERMINATE warning/fail-closed behavior and fresh-session reclassification, independent loading of two legacy slots, partial-save sibling/slot preservation, and new-slot creation/save/reload. The disposable legacy copy/erase test is prepared but not yet run. iOS/iPadOS target validation, final C5 owner review/acceptance, and the remaining copy/erase runtime checks remain outstanding; C5 is not accepted.**

### Source identity and authorization

- Planning repository: `PCMan369/oot-coop-planning`, branch `main`.
- Source repository: [`PCMan369/Shipwright`](https://github.com/PCMan369/Shipwright), branch `task-004-split-save`.
- Accepted Checkpoint 4 baseline: `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- Current C5 source tip: `ba543490519985e9929ac0e6e6f8bb104ea96de8` (26 commits ahead, 0 behind the accepted baseline; 17 changed paths). The latest commit is a two-line modal viewport fix in `SohModals.cpp`, a direct child of `7a730c5`.
- C5 implementation was explicitly authorized by the owner on 2026-12-15. See [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) and D-036/D-040–D-052 in [DECISIONS.md](DECISIONS.md).

### Scope and hard boundaries

C5 remains limited to the approved SaveManager split-writer, synchronous commit/admission barrier, conservative developer-only migration, preservation of legacy sibling/partial-save sections, safe copy/erase semantics, host-only tests, and targeted syntax compilation where available.

- Ordinary runtime split-slot writes remain disabled. The newly added split-aware candidate builder is host-test-only and is not called by normal runtime paths.
- Migration remains developer-only and default OFF.
- Preserve the current schema/mask. Do not implement D-039 merge behavior or A9 fields.
- Do not modify Anchor relay/network/protocol, HarkinianPad, libultraship, gameplay hooks, or unrelated files.
- C6 recovery/durability and expanded recovery testing remain separately unauthorized.
- The separately approved Linux full build/link and Stage 4 runtime checks are recorded below. Any additional build, launch, or runtime scope remains subject to the D-075 stage gates; these completed checks are not blanket authorization.
- Do not create a PR or merge without explicit owner approval.

### Review resolution and acceptance checklist

- [x] Independent C5 review received and checked against exact reviewed source `5b0a22d` and the approved plan.
- [x] M1: cache slot identity is invalidated before load; a candidate block is installed only after successful parse/classification.
- [x] L2: save-handler mutations run transactionally and roll back the cached JSON if a handler throws.
- [x] L3: vanilla legacy and split candidates pass `ExtractSlotMetaFromContainer` before replacement.
- [x] M3a: split-aware full/partial candidate construction is implemented in `save_codec/SplitSaveTestWriter.cpp`, which is included only by the standalone host-test CMake target and not by the game CMake source list; runtime split writes remain gated.
- [x] M3b owner policy approved (D-074; not owner-verified): keep migration developer-only/default OFF; normal runtime split writes remain disabled.
- [x] M3b warning implementation published at `d0de560`: Dev Tools → General now has a default-OFF migration toggle with a read-only warning tooltip; successful migration and startup loading of split saves queue visible read-only popups.
- [x] Verify M3b split-save startup warning UI behavior on Linux at `ba54349`: warning appears in the main game window, OK dismisses it, and gameplay remains responsive. This confirms the narrow modal viewport mitigation.
- [x] M2 owner policy approved (D-074; not owner-verified): retain fail-closed behavior on INDETERMINATE writes; do not publish success/hooks or allow later writes in the same session.
- [x] M2 warning implementation published at `d0de560`: asynchronous and synchronous INDETERMINATE paths queue a user-visible warning on the game thread; no save policy was relaxed.
- [x] Verify M2 user-facing runtime behavior on CachyOS/Linux at `ba543490519985e9929ac0e6e6f8bb104ea96de8`: a one-shot sandbox-only parent-directory-`fsync` failure produced an INDETERMINATE result and visible warning; a subsequent same-session save was refused and the on-disk hash stayed unchanged. A fresh-session follow-up then confirmed slot 2 was reclassified as normal, loaded successfully, and accepted a manual save after restart. Separate SaveManager-level host policy coverage remains deferred per D-074.
- [x] L1 resolution recorded: reuse an existing backup only when it is independently valid, supported vanilla legacy data and passes startup metadata extraction; never overwrite it and do not require it to equal a newer current legacy snapshot.
- [x] L5 hardening: compile-time slot-count assertion and gate/saveMtx lock-order comment added.
- [x] Stage 1 expanded standalone host suite passed 5/5 on the owner’s CachyOS MacBook environment. The two reproducible test-source defects discovered during the run are fixed in source commit `7a730c5`.
- [x] Rerun expanded standalone host suite at exact current source tip `ba543490519985e9929ac0e6e6f8bb104ea96de8` on CachyOS/Linux: all five host tests built and passed (5/5) on 2026-12-20; see the current-tip Stage 1 record below.
- [x] Stage 2 targeted syntax-only compilation passed **29/29** at exact source tip `7a730c5fea21bfa60407a0f55adbcc38b3a88cb0` using the real CMake compile database and GCC 16.2.1 on CachyOS Linux. No object files or game binary were produced.
- [x] Rerun Stage 2 targeted syntax-only compilation at exact current source tip `ba543490519985e9929ac0e6e6f8bb104ea96de8` on CachyOS/Linux: 29/29 selected translation units passed using the real project compile commands and `-fsyntax-only`; no objects were generated and the source checkout remained clean. See the current-tip Stage 2 record below.
- [x] Stage 3 full Linux build and link passed at ba54349; the existing build-c5 checkout/build directory was reused.
- [x] Stage 4 Linux M3b startup-warning modal retest passed at ba54349; the warning stayed in the main game window, OK dismissed it, and gameplay remained responsive.
- [x] Stage 4 Linux M2 uncertain-write warning/fail-closed and fresh-session reclassification checks passed at ba54349 using a disposable legacy save and a one-shot sandbox-only directory-fsync failure.
- [x] Stage 4 Linux legacy runtime checks: two independent legacy slots loaded with expected rupee values; an entrance-discovery partial save changed only Slot 1 sohStats and left Slot 2 byte-identical; new Slot 2 creation, manual save, close, and reload succeeded with Slot 1 unchanged.
- [ ] Finish the isolated legacy copy and erase runtime checks; the dedicated disposable sandbox is prepared, but the in-game copy/erase actions and post-operation disk checks have not yet occurred.
- [ ] Record owner-run results and obtain owner acceptance before treating C5 as complete.

### Latest verified evidence

- **Previous standalone host tests:** 4/4 passed at source revision `63388ae9ebfad9a675e8691e772124c80cd6a794` (codec golden, slot golden, write gate, atomic file). These do not compile or exercise SaveManager integration.
- **Previous targeted syntax compile:** 28/28 selected translation units passed at earlier source revision `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, using generated project compile commands and GCC 16.2.1. This included `SaveManager.cpp`, `AtomicSaveFile.cpp`, and direct `SaveManager.h` consumers.
- **Stage 1 coverage executed:** `save_file_storage_test` covers M1/L2 cache failure and rollback, partial sibling preservation, L3 invalid metadata rejection for both legacy and split candidates before replacement, host-only full/partial split candidate construction and identity/sibling preservation, M2 typed INDETERMINATE behavior for a legacy replacement, and L1 valid older-backup reuse plus invalid-backup refusal. Together with codec golden, slot golden, save-write gate and atomic-save tests, all five passed.
- `SaveFileStorage.cpp` is included in both the standalone host target and the game source list. No object generation, linking, full-game build, or runtime integration was performed for the new source changes.
- Stage 1 host tests were run from the owner’s fresh sparse checkout at implementation base `d0de560` with the two test-source fixes published in `7a730c5`; CTest passed **5/5**. Stage 2 targeted syntax-only compilation then passed **29/29** at `7a730c5`. No full game build/link, launch, or runtime integration test has been performed.
- [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) and [BUILD_HISTORY.md](BUILD_HISTORY.md) contain detailed implementation and test evidence.

### Latest checkpoint — 2026-12-19

Claude's review was performed against `5b0a22d`, before the follow-up source commits. The source branch was still at that reviewed revision when the review was received; the later planning-document migration/cleanup did not alter Shipwright source.

Follow-up implementation commits:
- `80925eca0caa8a28bd71091965cfd663adece4be` — transactional cache operations, host-testable storage/migration validation, metadata validation and isolated split candidate writer/tests.
- `51fb1ebe18fd4be16d1ca844b3e679879a5f4553` — adds the storage source to the game target, removes an unused helper, adds the slot-count assertion and lock-order documentation.
- `73aa12b5ea9184121d2a2c57901544e66910e72c` — preserves split-only campaign metadata in the host writer and extends its regression tests.
- `d0de5602103cac1f884f7c0fd198e82e21bb34e4` — adds queued game-thread warnings for M2 INDETERMINATE outcomes, a default-OFF Dev Tools migration control with a pre-migration read-only tooltip, and post-migration/startup warnings for split-save read-only status.

### Priority and deferred work

**Immediate priority:** finish the in-progress disposable legacy copy/erase runtime check at ba54349. The Linux runtime checks have already demonstrated independent loading of two legacy slots (17 and 29 rupees), partial-save preservation (sohStats alone changed in Slot 1; Slot 2 remained byte-identical), and new-slot creation/manual-save/reload persistence. M2 and M3b Linux UI/fail-closed checks are also recorded as passed. After copy/erase, consolidate the evidence for final C5 owner review; keep iOS/iPadOS validation gaps and C5 acceptance explicit, and do not expand into C6.

**Deferred from Claude's re-review:** correct the host-only writer's `world.revision` increment semantics against RFC-001; add SaveManager-level M2 policy coverage; add split-copy identity and erase-versus-queued-save race tests; clarify/revisit migration backup-created-but-verification-failed retry handling; confirm update semantics for split-only `completion` and `gsConsumed`; and assess the cost of deep-copying the full JSON save block during mutation. These are recorded for later, not immediate blockers to the M2/M3b warning work unless implementation exposes a direct dependency.

**Next exact action:** complete the already-prepared stage4-legacy-copyerase-sandbox test using only its disposable files: copy Slot 1 to Slot 2 through the in-game file-select UI, then verify the source save is unchanged, the destination matches the copied legacy content, and destination sidecars are removed; after confirming Slot 2 matches the source and its destination sidecars are gone, erase the disposable Slot 1 source. Verify Slot 1's main file and its source sidecars are removed while the copied Slot 2 remains intact. Do not erase the original downloaded fixture or touch either earlier test sandbox. Migration has not been invoked and remains default-OFF; ordinary runtime split-format writes remain disabled. Once copy/erase is complete, perform the final C5 evidence/diff review and ask the owner for explicit C5 acceptance. iOS/iPadOS target compilation and device behavior remain unverified; C5 acceptance and PR/merge remain separate owner decisions. C6 remains unauthorized.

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


### M2/M3b implementation status — 2026-12-19

Source commit: [d0de5602103cac1f884f7c0fd198e82e21bb34e4](https://github.com/PCMan369/Shipwright/commit/d0de5602103cac1f884f7c0fd198e82e21bb34e4).

- M2: both asynchronous and synchronous INDETERMINATE outcomes enqueue a clear warning for game-thread display. The existing damaged-slot/fail-closed status, metadata suppression and successful-save hook suppression remain unchanged.
- M3b: Dev Tools → General now exposes Split Save Migration with default OFF and a tooltip warning before enabling it. Successful migration queues a read-only warning; startup scanning queues the same limitation when a split-format slot is found later.
- Warnings are queued under the existing save-hook mutex and dispatched from the existing game-frame/exit processing path; save workers do not call the UI directly.
- Static source review completed. No host tests, syntax-only compile, full-game build/link, launch or runtime testing has been performed at this source revision. The owner has not verified the behavior.
- Live comparison against accepted C4 baseline: 22 commits ahead, 0 behind, 15 changed paths. Recursive tree readback: 26,050 entries; truncated is false.


### Source-review caveat — platform-specific M2 scope (2026-12-19)

The M2 warning/fail-closed wiring covers the supported desktop atomic-write path used by the current CachyOS/Linux playable-build target: POSIX/Windows INDETERMINATE results publish damaged/non-OK slot status, suppress metadata/success-hook publication, and queue the warning for game-thread display.

**Known platform exception:** under the existing Switch/Wii U preprocessor path, a successful legacy WriteFileSafely operation is represented as INDETERMINATE for unverified durability, but legacyPlatformWriteSucceeded takes the special path that publishes metadata and suppresses the new M2 warning/fail-closed status. This retains the pre-existing D-006 platform writer and its explicit no-durability-claim boundary. Therefore M2 should be described as source-implemented for the current desktop path, not universal across Switch/Wii U. This is not a blocker to the current Linux playable target; revisit before claiming M2 parity on those platforms.

Stage 1 host tests were approved by the owner on 2026-12-19 for source SHA `d0de5602103cac1f884f7c0fd198e82e21bb34e4`, but have not yet been run. A push-triggered `generate-builds` GitHub Actions run (ID `50569234086`) started from the README-only commit and includes full platform builds; that workflow is outside Stage 1 and is not accepted as host-test evidence. The current connection does not expose a workflow-cancel action; the owner should cancel it manually.


### README platform limitation — 2026-12-19

The source branch README now prominently states that the experimental TASK-004 split-save work targets desktop (Windows/Linux/macOS) and Apple mobile (iOS/iPadOS). Nintendo Switch and Wii U are not supported by this work; those builds retain the legacy save-write path and do not receive the desktop/iOS fail-closed handling for indeterminate writes. iOS/iPadOS target compilation and device-level save behavior remain pending, and no platform durability certification is implied. The README correction commits are `6689507c9bc6b9e22cdd40403d5ca37475484a83` and `a4181d6747a9ae2a4cceae294d8532b35d3b9ff1`.

### Target platform clarification — 2026-12-19

The owner clarified that C5 is intended for desktop **and iOS/iPadOS**, not desktop-only. The code's desktop/POSIX atomic-write path is intended to cover the Apple mobile target, but iOS/iPadOS target compilation and device-level save behavior have not yet been verified. Switch and Wii U remain excluded because their platform-specific legacy writer does not use the M2 desktop/iOS fail-closed path. The README explicitly records both the intended target platforms and these validation/exclusion boundaries.


### Stage 1 host-test result — 2026-12-19

**Tested implementation base:** `d0de5602103cac1f884f7c0fd198e82e21bb34e4`  
**Published test-source correction/current branch tip:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

- Environment: CachyOS Linux running on the owner's MacBook; GCC/G++ 16.2.1; CMake; `nlohmann-json 3.12.0-3`; planning repository `tools/golden` fixtures.
- The standalone CMake project configured with all five tests registered. All five test targets compiled successfully after applying the two source fixes below.
- CTest result: **5/5 passed** (100%, total 20.35 seconds): `ootsplit_codec_golden`, `ootsplit_slot_golden`, `save_file_storage_test`, `save_write_gate_test`, and `atomic_save_file_test`.
- Two reproducible repository test-source defects were found and corrected: (1) `SaveFileStorageTest.cpp` called slot-classification and metadata-extraction APIs without directly including `SlotClassifier.h` and `SlotMeta.h`; (2) the test inserted an unclassified `hostMarker` into the player-local transient ownership tree, causing the split-save validator to correctly reject the fixture. The fixture now asserts preservation of the valid existing `local` section as a whole. These were not machine-specific issues and were published together in source commit `7a730c5`.
- No runtime/gameplay code was changed by the test corrections. The branch comparison against accepted C4 baseline is **25 commits ahead, 0 behind, 16 changed paths**.
- Scope limit: this run validates the standalone host-test targets only. It does **not** compile SaveManager/game translation units, perform a full game build/link, launch Shipwright, verify M2/M3b UI behavior, test runtime save/load/copy/erase, or validate iOS/iPadOS target compilation/device behavior. C5 remains unaccepted.


### Stage 2 targeted syntax-only compilation — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

- Environment: CachyOS Linux on the owner's MacBook; GCC/G++ 16.2.1, CMake 4.5.2, Ninja 1.13.2.
- CMake configured the full project with Ninja and generated `build-c5/compile_commands.json` successfully.
- Selected 29 translation units from the real compile database: `SaveManager.cpp`, `AtomicSaveFile.cpp`, `SaveFileStorage.cpp`, and 26 selected C/C++ translation units that directly include `SaveManager.h`.
- The syntax-check script retained the original compiler commands/flags, removed object/dependency-output options, and appended `-fsyntax-only`.
- Result: **29/29 PASS, 0 failures**. All three implementation files and all selected C/C++ consumers passed.
- The checkout was verified clean at the exact source SHA before compilation. No source modifications, object files, linked game binary, full build, launch, or runtime save operations were performed by this stage.
- This is Linux-host syntax verification only. It does not validate iOS/iPadOS compilation or device-level file behavior, full-game linkability, M2/M3b UI behavior, or runtime save/load/copy/erase.

**Stage 2 is complete under D-075.** The next gate is separate explicit owner approval for Stage 3 full game build/link. Reuse the existing `~/Projects/Shipwright-C5-Stage2/build-c5` configuration and checkout; do not duplicate the source tree or build directory. Launch/runtime checks remain separately gated.


### Stage 3 full Linux game build and link — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

- Owner approved Stage 3 separately under D-075.
- Reused the existing full source checkout `~/Projects/Shipwright-C5-Stage2` and existing Ninja build directory `build-c5`; no duplicate clone or build directory was created.
- Preflight: 37 GB free disk, 9.8 GB available RAM, 12 CPU threads; the build was run with `--parallel 2`.
- Full default CMake build completed successfully: **BUILD PASSED**.
- Linked Linux executable: `build-c5/soh/soh.elf`, reported size **912,567,656 bytes** (approximately 870 MiB).
- No game launch or runtime save interaction was performed during this stage.
- Build was a CachyOS/Linux desktop build only. It does not validate iOS/iPadOS compilation or device behavior. Successful linking is not C5 acceptance and does not verify M2/M3b UI behavior or runtime save/load/copy/erase.

**Stage 3 is complete under D-075.** The next gate is separate explicit owner approval for Stage 4 limited launch/runtime checks. Reuse the existing binary/build; do not rebuild or create another checkout unless a concrete blocker requires it.


### Owner-run Stage 4 limited launch/runtime checks — 2026-12-19

**Source revision:** [`7a730c5fea21bfa60407a0f55adbcc38b3a88cb0`](https://github.com/PCMan369/Shipwright/commit/7a730c5fea21bfa60407a0f55adbcc38b3a88cb0)

- Stage 4 was separately approved by the owner under D-075. The existing `Shipwright-C5-Stage2/build-c5` checkout/build and linked executable were reused; no duplicate clone or build directory was created.
- Preflight confirmed the expected clean source revision and executable, no unresolved shared libraries, and the Linux `SHIP_HOME` environment-variable behavior. The owner imported the legally held `.z64` through the normal first-start flow with `SHIP_HOME` set to `build-c5/stage4-sandbox`; the extracted ROM assets and test data remained in that sandbox.
- The game launched and reached the UI. Dev Tools → General contained `SplitSaveMigration`, unchecked by default. The tooltip described the migration and included an explicit warning not to use it on a normal save intended for continued play. Migration remained OFF throughout.
- A synthetic fixture from planning-repository `tools/golden/synthetic-early.split.json` was copied into sandbox `Save/file1.sav`. Its SHA-256 was `32a7b5c0c2c93490a62e38d2a942b535fbc4f472b3165e54c9871de580e08adc`. Startup displayed the split-save read-only warning, confirming that the startup scan recognized the split-format fixture.
- **Unresolved UI failure:** while that startup warning was present, the owner reported that the modal's OK button did nothing, normal game interaction was unavailable, and the window could not be dismissed with the expected window-manager shortcut. Killing/relaunching the process repeated the warning because the fixture remained in the sandbox. After the owner stopped the process, verified the fixture hash, removed only that synthetic file, and relaunched with the same sandbox, the game became responsive again.
- Source inspection confirms the warning is registered through the existing modal system, whose default button is `OK`; the modal draw code is intended to close and remove the current entry when that button is activated. No intentional "restart required" behavior was found in this path. The precise cause of the failed dismissal/input remains undiagnosed; the read-only warning's appearance is verified, but its dismissibility is **not** verified and should be treated as an M3b runtime issue.
- No real iPad save was copied or opened. No save slot was loaded or written. Migration was not enabled. No forced write failure was induced. The M2 "Save Could Not Be Confirmed" warning therefore remains untested.
- Result: Stage 4 is **partially complete, not a full pass**. Startup and default-OFF setting checks passed; the split warning appeared but failed the interaction/dismissal check. No iOS/iPadOS build/device verification was performed. C5 remains unaccepted.

**Next action:** diagnose the M3b modal/input dismissal failure before treating Stage 4 as passed. Any source edit and replacement build must be scoped to the approved C5 changes and reverified at a new exact source SHA. Do not enable migration, use real saves, run C6 recovery work, create a PR, or merge without the applicable separate approval.


### Stage 4 modal-window follow-up — 2026-12-19

**Updated source tip:** [`ba543490519985e9929ac0e6e6f8bb104ea96de8`](https://github.com/PCMan369/Shipwright/commit/ba543490519985e9929ac0e6e6f8bb104ea96de8)

The owner clarified that the split-save warning appeared as a separate window from the game. Inspection found that the Linux Fast3d GUI backend reports viewport support (except under Gamescope), and ImGui multi-viewports are enabled by default when supported. The save-warning modal set its center position but did not explicitly select the game’s main viewport.

A narrow mitigation was committed to `soh/soh/SohGui/SohModals.cpp`: before `BeginPopupModal`, it now calls `ImGui::SetNextWindowViewport(ImGui::GetMainViewport()->ID)`. This is intended to keep the modal in the game’s main native window. The commit changes only that file, adding two lines; no SaveManager, schema, save-format, or libultraship code was changed.

The branch now compares **26 commits ahead, 0 behind** the accepted C4 baseline, with **17 changed paths**. The new commit is a direct child of `7a730c5`.

**Verification boundary:** this is a source-level mitigation, not yet a confirmed fix. The new SHA has not been syntax-compiled, built, or launched. Stage 1–3 test/build results remain evidence for `7a730c5` only. Do not claim the popup issue is resolved until the updated build demonstrates that the warning appears in the game window and the OK button dismisses it. If the viewport pin does not resolve the issue, the next likely area to inspect is the shared GUI mouse-capture/input path in libultraship; changing that dependency would be a broader scope decision and must be brought back to the owner first.

**Next gate:** ask separately for targeted syntax compilation, a full incremental Linux rebuild, and limited Stage 4 retesting at exact source SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`. C5 remains unaccepted.


### Modal viewport fix — owner-run verification at ba54349 (2026-12-19)

**Exact source revision:** [`ba543490519985e9929ac0e6e6f8bb104ea96de8`](https://github.com/PCMan369/Shipwright/commit/ba543490519985e9929ac0e6e6f8bb104ea96de8)

- The checkout on the owner's CachyOS MacBook was initially detached at `7a730c5`, clean, with the existing `build-c5` directory. The approved commit was fetched and fast-forwarded; no new clone or build directory was created.
- Targeted syntax-only compilation of `soh/soh/SohGui/SohModals.cpp` passed using its actual command and flags from the existing CMake compile database. Log: `/tmp/c5-stage4-modal-syntax.log`.
- The incremental Linux build/link reused `~/Projects/Shipwright-C5-Stage2/build-c5` and completed successfully at `ba54349`. Tool versions: CMake 4.5.2, Ninja 1.13.2, GCC/G++ 16.2.1 from the existing configuration. The resulting `soh/soh.elf` was 912,567,688 bytes. CMake reconfigured after detecting three shader files in the generated custom-shader directory; non-fatal messages included no exact Git tag match and missing ImageMagick. The executable linked successfully.
- The owner reran the synthetic split-save startup-warning test using the updated executable and isolated `SHIP_HOME` sandbox. Owner confirmed the warning was in the game window, OK successfully dismissed it, and the game remained responsive/playable afterward. This verifies that the two-line main-viewport pin at `ba54349` resolves the previously observed modal dismissal/input blocker on this CachyOS Linux runtime.
- The test used only the synthetic fixture; no real save was loaded or written, and migration remained OFF. The runtime script used hash-guarded fixture cleanup; the owner did not paste the cleanup line from the terminal, so verify `stage4-sandbox/Save/file1.sav` is absent before reusing that sandbox.
- The successful syntax compile covers the changed `SohModals.cpp` translation unit at `ba54349`; the earlier 29/29 Stage 2 syntax result remains pinned to `7a730c5`, not the new SHA. The incremental full-game build/link does cover the updated source tip.
- M2's separate uncertain-write warning was not triggered or verified. No iOS/iPadOS compile/device test was run. Stage 4's modal-warning portion passes; overall C5 remains in progress and unaccepted.


## Owner-run M2 uncertain-write runtime verification — 2026-12-19

**Result: PASS for the tested CachyOS/Linux desktop runtime at Shipwright `ba543490519985e9929ac0e6e6f8bb104ea96de8`.** This verifies the SaveManager's user-facing INDETERMINATE warning and same-session fail-closed behavior using a disposable copy of an iPad-originated legacy save. C5 remains IN PROGRESS / NOT ACCEPTED.

### Test identity and isolation

- **Shipwright repository / branch / source:** `PCMan369/Shipwright`, `task-004-split-save`, exact SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`.
- **Executable:** `~/Projects/Shipwright-C5-Stage2/build-c5/soh/soh.elf` (912,567,688 bytes); no rebuild or source changes were made for this test.
- **Platform:** CachyOS Linux rolling, x86_64, owner's MacBook.
- **Runtime isolation:** `SHIP_HOME=~/Projects/Shipwright-C5-Stage2/build-c5/stage4-sandbox`; game launched with `LD_PRELOAD=/tmp/c5-m2-fsync-shim.so`.
- **Input save:** legacy vanilla save exported from the owner's iPad. Source copy at `~/Downloads/c5-m2-ipad-source.sav`; SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`. Its metadata check showed `fileType: 0`, container version 1, base section version 4, required startup metadata present, and no `world`/`player` sections.
- The source save, an untouched reference copy at `stage4-sandbox/file2.sav.untouched`, and the installed test copy at `stage4-sandbox/Save/file2.sav` were byte-identical before launch. The game loaded fileNum 1 (slot 2) into Kokiri Forest and reached normal gameplay. The save was early-game/low-progress, but was a valid playable fixture for this failure-path test.
- Slot 1's earlier synthetic golden fixture was not used for the M2 injection; its prior attract/title-screen behavior was not treated as evidence of a SaveManager load failure.

### Controlled failure injection

- A temporary Linux `LD_PRELOAD` shim was compiled outside the source checkout at `/tmp/c5-m2-fsync-shim.so`. Its self-test passed: unarmed directory `fsync` succeeded; regular-file `fsync` remained unaffected; a single armed `fsync` on the exact sandbox `Save` directory returned `EIO`; the trigger removed itself; and the next directory `fsync` succeeded.
- The one-shot trigger `/tmp/shipwright-c5-m2-fsync-arm` was armed only after slot 2 reached gameplay and immediately before one manual save. The shim allowed the temporary save file's own write/flush/`fsync` and atomic replacement to proceed, then injected `EIO` on the parent-directory `fsync` for the sandbox `Save` directory. No global filesystem or real-save failure was induced.
- At **22:59:55.263 -0800**, SaveManager logged:
  `Save File - slot 1 sequence 1 was not confirmed committed (INDETERMINATE): replacement occurred; parent-directory sync/close failed`.
- The owner confirmed the in-game **Save Could Not Be Confirmed** popup appeared.

### On-disk and fail-closed verification

- The replacement file remained valid JSON and legacy format (`base` present; no `world`/`player`). Its SHA-256 became `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885`, proving the disposable test copy changed during the replacement attempt.
- No `.temp`, `.prev`, or `.pre-split.bak` sidecars remained; the one-shot trigger was consumed.
- The untouched reference copy retained its original SHA-256 `f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869`.
- After dismissing the warning, the owner attempted another save in the same session. At **23:02:12.120 -0800**, SaveManager logged:
  `SaveSection: refusing to write to slot 1 with non-OK status 4`.
- The on-disk test save hash remained `b6e0eb4d385ef898bc0bb5e224e9e7ffd753be4e47608d0a9bbdccbef746a885` after that refused attempt. No temporary save file appeared. This confirms same-session write refusal after INDETERMINATE.

### Scope and limitations

- **M2 user-facing runtime behavior is verified on this Linux desktop path:** post-replacement INDETERMINATE detection, visible warning, and same-session fail-closed write refusal.
- This used a deliberately injected directory-`fsync` error, not an actual hardware/filesystem failure or power-loss test. It does not establish a durability guarantee.
- The test did not verify metadata/success-hook suppression by independently instrumenting the hook; those remain supported by source-path inspection, not a separate runtime assertion.
- Fresh-session startup reclassification and a subsequent successful save after re-read have **not yet been tested**; they are the next narrow follow-up.
- iOS/iPadOS compilation and device behavior remain unverified. Save/load/copy/erase coverage remains incomplete. Migration stayed OFF, ordinary split-format runtime writes stayed disabled, and no C6, PR, merge, or C5 acceptance occurred.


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



### Current-tip Stage 1 rerun — 2026-12-20

- **Exact Shipwright source SHA:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`; checkout was clean before and after the host test.
- Reused `~/Projects/Shipwright-C5-Stage2` and the existing `build-c5` directory, placing the standalone test build in `build-c5/host-tests`.
- Used the existing planning checkout `~/Projects/oot-coop-planning-Stage1` at `9b8767a`; its `tools/golden` directory contained 70 files.
- CMake configured the standalone `save_codec` project with `CMAKE_BUILD_TYPE=Release` and the planning golden-fixture path. GCC/G++ 16.2.1 was detected.
- All five targets built successfully: `ootsplit_codec_test`, `ootsplit_slot_test`, `save_file_storage_test`, `save_write_gate_test`, and `atomic_save_file_test`.
- CTest: **5/5 passed**, 0 failed, total 19.37 seconds. Individual results: codec golden 10.51 s; slot golden 8.76 s; storage 0.04 s; write gate 0.06 s; atomic save 0.00 s.
- `ctest -N` was run before building and therefore printed expected "Could not find executable" notices while enumerating the registered tests. All five executables were subsequently built, and the actual CTest run passed all five.
- **Scope:** standalone host tests only. No game build/link, launch, runtime SaveManager integration, save-file access, source modification, or iOS/iPadOS validation occurred.
- **Result:** PASS for the expanded standalone host-test suite at the current C5 source tip. This completes D-075 Stage 1; Stage 2 targeted syntax-only compilation still requires separate owner approval.



### Current-tip Stage 2 rerun — 2026-12-20

- **Exact Shipwright source SHA:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`; checkout was clean before and after.
- Reused `~/Projects/Shipwright-C5-Stage2/build-c5/compile_commands.json`, generated by the full project CMake configuration.
- Selection was exactly **29 translation units**: required `AtomicSaveFile.cpp`, `SaveFileStorage.cpp`, `SaveManager.cpp`, plus 26 direct C/C++ consumers of `SaveManager.h`.
- The script reused each compile-database entry's actual compiler command and flags, removed object/dependency-output options, and appended `-fsyntax-only`.
- Compiler: GCC/G++ 16.2.1 on CachyOS Linux x86_64.
- **Result: 29/29 PASS, 0 failures.** The implementation sources and all selected C/C++ consumers passed. Full compiler output is at `/tmp/c5-stage2-syntax-current.log`.
- **Scope:** syntax-only compilation. No object files, game binary, link, launch, save-file operations, or source changes.
- This completes the current-tip D-075 Stage 2 rerun. Runtime testing continues separately; iOS/iPadOS target compilation/device behavior remains unverified.


---

## Owner-run Stage 4 legacy-slot runtime verification — 2026-12-20

**Exact source revision:** ba543490519985e9929ac0e6e6f8bb104ea96de8  
**Platform / executable:** CachyOS Linux x86_64; reused ~/Projects/Shipwright-C5-Stage2/build-c5/soh/soh.elf. No rebuild or source edits were made for these tests. All runtime save files were disposable copies under separate SHIP_HOME sandboxes.

### Two-slot independent load and partial-save preservation — PASS

- The owner loaded Slot 1 and Slot 2 independently from the isolated stage4-multislot-sandbox. Both reached gameplay and displayed their distinctive expected rupee values: Slot 1 = **17**, Slot 2 = **29**.
- Baseline Slot 1 SHA-256: 84c267765386325ca3cea0b0296e1be4f7428650618aff20bbf4598fffd397b4.
- Baseline Slot 2 SHA-256: fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88.
- With Slot 1 active, the owner used the Instant Age Change → Change Age enhancement, which triggered the entrance-discovery partial-save path. The owner confirmed the age change worked in-game.
- After normal shutdown, Slot 1's SHA-256 was 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc. Section-level comparison showed **only sohStats changed**; no section was added or removed.
- Slot 2 retained its original SHA-256 fda375055aab2127a241fd71ccc516015af1438c40c7cbf9d105b51f00761c88, byte-for-byte unchanged.
- **Result:** PASS for independent legacy-slot loading, intended partial section update, sibling-section preservation, and cross-slot isolation on this Linux runtime.

### New-slot creation, save and reload — PASS

- A separate stage4-newslot-sandbox was created from the prior disposable sandbox. Slot 1 was retained at SHA-256 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc; Slot 2 was deliberately absent before launch.
- The owner selected Slot 2, started a new game, collected a rupee, used the normal in-game save, exited, then loaded Slot 2 again. The owner confirmed the collected rupee remained present after reload.
- Post-test Slot 1 remained unchanged at SHA-256 576c75b43ee0e59fe706d96469155d72f1cafaf9908275e99619448ef52d79cc.
- New Slot 2 exists as valid JSON, 43,648 bytes, with the expected five sections: base, hintTrackerData, itemTrackerData, sohStats, and trackerData. SHA-256: 3ea7d269c1daece1ef5a8e1205cb845a86242c92a208a6c05ba2f88a86681119.
- The save directory contained file1.sav, file2.sav, and global.sav.
- **Result:** PASS for legacy new-slot creation, save persistence, reload, and preservation of the other slot on this Linux runtime.

### Legacy copy/erase test preparation — NOT YET EXECUTED

- The owner created a fresh stage4-legacy-copyerase-sandbox; no previous sandbox was reused or overwritten.
- The known-good iPad-originated legacy fixture at ~/Downloads/c5-m2-ipad-source.sav was verified at SHA-256 f51e2d664438aaccce70d383822488ec92304eeabfb75a5ff0e72970a3ac9869 and copied to disposable Slot 1 with the same SHA-256.
- Slot 2 was absent. Six disposable 27-byte sidecar sentinels were created: .temp, .prev, and .pre-split.bak for each slot. These are test sentinels, not valid recovery saves.
- No in-game copy or erase action has been performed yet. Copy verification and erase verification remain pending.
- The copied legacy fixture is used only in this sandbox. The original under ~/Downloads is not a test target and must remain untouched.

### Scope and limitations

- These tests exercised **legacy-format** runtime slots. They do not enable or exercise ordinary split-format runtime writes.
- Migration was not invoked; the migration control remains default-OFF. The setup grep found no explicit SplitSaveMigration key in this sandbox's config.
- The tests do not establish actual power-loss or hardware durability, iOS/iPadOS target compilation/device behavior, or C6 copy/erase concurrency and recovery guarantees.
- The game executable and source checkout were not rebuilt or modified for this runtime group. C5 remains IN PROGRESS / NOT ACCEPTED until the remaining runtime work and final owner review are complete.
