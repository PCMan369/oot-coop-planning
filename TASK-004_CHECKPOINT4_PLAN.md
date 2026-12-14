# TASK-004 Checkpoint 4 plan — format-aware read path and startup metadata

**Status: DECISIONS D1–D7 APPROVED (D-040/D-041). Checkpoint 4 Steps 1–7 ACCEPTED by the owner (D-042/D-043/D-045/D-047/D-049/D-051/D-052; Shipwright `task-004-split-save` @ `477696e33992be6fd1ae50c1c72e47cd55c8d488`). The owner has since completed full-game builds, links and launches on CachyOS x86_64 and Intel macOS x86_64 at that exact revision. CachyOS vanilla legacy-save round-trip and new-save-preservation smoke tests passed; the owner also reports basic Anchor synchronization between CachyOS and Intel macOS working. Copy/delete/Reset / Return to Spawn remain untested/not reported; exact Anchor test scenarios were not captured. Reported host tests cover standalone `save_codec` only. Step 3 uses staged loading and status propagation, restores the pre-`InitFile(false)` `gSaveContext` snapshot on failure, and leaves refusal/failure files untouched. Step 4 checks all four `Sram_OpenSave()` callers. Step 5 protects unloadable saves from new-game creation and copy-destination selection. Step 6 tracks split form per slot and refuses legacy writes, with mutex coverage across classification/marker updates and physical copy/metadata transfer. Step 7 wires only the three production codec sources and include path into the `soh` target. See [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) for evidence, commands and limits.** Out of scope: D-039's multi-participant WorldState merge is a separate future feature and is not part of Checkpoint 4.
Prepared 2026-12-03 from the exact pinned source `ad4168a4e46be941e51965c6b9ad7ad891310030` (re-read for this plan, not only the Checkpoint 1 audit). Codec baseline: Shipwright `task-004-split-save` @ `e70479294e58a316c932003ba4df77c6b09c3596`, `save_codec/` (accepted, D-038). Scope is the six local read-path items only: no write path, migration, copy/erase, durability, Anchor or gameplay work; Checkpoint 5 is not started. **Separate design boundary (D-039):** session start/resume must merge all participating compatible WorldStates using field-specific rules. That multi-participant reconciliation is not implemented by this SaveManager read-path checkpoint and must not be added to its scope.

## 1. What the pinned source does today (verified, with consequences)

| Path | Pinned behavior | Consequence for split saves |
|---|---|---|
| `Sram_OpenSave` (`z_sram.c:77`) | Calls `Save_LoadFile()` (void), then post-processes `gSaveContext` unconditionally. | A refusal cannot be reported; the game starts on whatever state is in memory. |
| `Save_LoadFile` (`SaveManager.cpp:2886`) | **Before** `LoadFile`, destroys and recreates `gRandoContext`, resets rando settings. | Irreversible global side effect precedes any validation. Validation must run first. |
| `SaveManager::LoadFile` (`:1345`) | `InitFile(false)`, parse into global `saveBlock`, run loaders, `InitMeta`, `OnLoadFile` hooks, all in one `try`. Any exception (loader, **hook**, InitMeta) renames the file to `file<N>-<ts>.bak`, shows a popup, and **returns void**. | Version/validation refusals must precede this `try`. A validated split file must never be renamed. Hook exceptions currently quarantine a good save. |
| Unknown top-level `version` | `assert(false)` (no-op under `-DNDEBUG`, root `CMakeLists.txt:142`), then loads defaults; `InitMeta`, hooks run (F5). | A blank game opens, and a later save overwrites the file. |
| `FileChoose_LoadGame` (`z_file_choose.c:2704`) | Calls `Sram_OpenSave()` (2 sites), then unconditionally `SET_NEXT_GAMESTATE(Play_Init)` and rewrites many `gSaveContext` fields. | A failed load still starts the game. This is the F2 hole. |
| `BetterSaveMenu.cpp:126,135` | In-game "Reset / Return to spawn" calls `Sram_OpenSave()` mid-session, then advances the pause state. | Needs the same status handling; failure must not leave a half-loaded live game. |
| `StartupCheckAndInitMeta` (`:615`) | Reads `sections["base"]["data"]`; a missing `base` throws inside its `try`, so the slot becomes `valid=false` with an "Unreadable Save" popup. For a legacy vanilla file with an old `randomizer` section it **rewrites the file** (`:662`); for an outdated rando file it **renames** it. | Today every split file would look unreadable. The rewrite/rename branches must never touch a split-form file (they would write a legacy or edited block over it). |
| `valid` flag in file select | `!valid` means "empty slot": selecting it starts new-game creation (`z_file_choose.c:466`), and `Sram_InitSave` writes the slot. Copy/erase also treat `!valid` as empty (`z_file_copy_erase.c`). | An unloadable slot that still exists on disk can be overwritten by choosing it as a new game. Existing hazard, newly reachable for split files. |
| Loaders | `LoadBaseVersionN` write `gSaveContext.` directly (118 references in v4 alone); section loaders (`sohStats`, trackers, `speedrun`, `randomizer`) write other globals. | Shapes the staging-versus-restore decision (section 3). |
| `SaveFileThreaded` (`:1251`) | Legacy writer: rewrites `base` into global `saveBlock` and writes the file. | If a split file is loaded by the read path and then saved by this unchanged writer, `world`/`player` would be dropped (or `base` would coexist, which A5 refuses). Needs a guard until Checkpoint 5 (section 4, item 6). |

## 2. Design

**Pure, host-testable layer (in `save_codec/`, no game types):**
- `ClassifySlot(json) -> {class, recombinedLegacy?}`: `Legacy` (has `base`, no `world`/`player`; every `fileType`, loaded exactly as today), `Split` (valid world+player; recombined in memory), `Damaged` (exactly one of world/player, or ownership/baseSection failure), `Incompatible` (schema/mask/section/base-loader version not supported), `Inconsistent` (A5: `base` beside `world`/`player`), `Unsupported` (split form with a present nonzero/malformed `fileType`, or `fileType` absent beside a `randomizer` section, per D-041; an explicit integer `fileType` 0 stays vanilla whatever sections it has). Pure over parsed JSON; no file IO, no `gSaveContext`.
- `ExtractSlotMeta(base data, sohStats data, fileType)`: the 23 `META_KEYS` read set (Python P9 is the reference). Used by **both** legacy-vanilla and split startup scans so they are identical by construction. Rando/speedrun slots keep the existing inline extraction unchanged (minimum diff).
- A small generic `StagedLoad<Context>(live, snapshotFn, restoreFn, steps)` so the restore-on-failure logic is unit-testable without the game.

**Game side (`SaveManager`):**
- `PrepareLoad(fileNum) -> LoadPlan{status, json}` runs under `saveMtx`: read, parse, classify, recombine. **No `gSaveContext`, rando-context, `saveBlock` or file mutation.** It is called at the top of `Save_LoadFile`, before the rando-context reset.
- Status enum visible to C (`SaveManager.h`): `SAVE_LOAD_OK, _INCOMPATIBLE, _INCONSISTENT, _UNSUPPORTED, _DAMAGED, _LOADER_FAILED`. `Save_LoadFile`, `SaveManager::LoadFile` and `Sram_OpenSave` return it. `SaveFileMetaInfo` gains `slotStatus` (and keeps `valid`, so existing drawing code is unchanged).
- Refusals (`Incompatible/Inconsistent/Unsupported`, and a `Damaged` split file) return before anything is touched: no rename, no `.bak`, distinct popup text ("requires a compatible build" versus "unreadable"), file left as is. Step 3 leaves every refusal/failure file untouched: parse failures, classification/validation refusals, and staged-loader failures for both Legacy and Split saves are not renamed or quarantined. A parse failure cannot reliably identify the original save form, so it is preserved rather than guessed to be Legacy. The `.prev` / `.pre-split.bak` recovery chain and any quarantine after its exhaustion are deferred to Checkpoint 6. `OnLoadFile` hooks and `InitMeta` run only after a successful staged load; a post-load hook/metadata exception is logged and does not rename the save.

## 3. Staging context versus restore-on-failure (recommendation: validate first, then restore on failure)

- **Staging context** means running loaders against a separate `SaveContext`. The loaders reference `gSaveContext` directly (hundreds of sites across four base versions) and the section loaders write other globals, so staging needs a large refactor of unrelated code and still would not cover those globals. High regression risk, no real gain.
- **Restore-on-failure only** is simple but, taken alone, lets validation failures still run `InitFile`, the rando-context reset and partial loaders first.
- **Recommended hybrid:** (1) all classification, version, ownership and recombine checks happen in the side-effect-free `PrepareLoad`, so every *refusal* leaves nothing to undo; (2) only a loader exception after successful validation needs recovery: copy `gSaveContext` **before `InitFile`**, restore it on failure, mark the slot not loaded, return `LOADER_FAILED`, do not quarantine a validated split file. This is a refinement of plan revision 4 (which restored to the post-`InitFile` clean state): restoring the pre-call state also keeps an in-game reload (BetterSaveMenu) intact. Residual risk: non-`gSaveContext` globals reset by `InitFile` (trackers, stats) are not restored; every load or new file re-inits them, file select never reads them, and the in-game reload failure case is listed as a risk below.

## 4. Implementation order (each step reviewed and tested before the next)

1. `save_codec`: `ClassifySlot`, `ExtractSlotMeta`, `StagedLoad` plus host tests. No game files touched.
2. `SaveManager.h/.cpp`: status enum, `slotStatus`, `PrepareLoad`; startup scan uses classifier plus pure meta; split-form files are never rewritten or renamed by the scan.
3. `LoadFile` staged with snapshot/restore; `Save_LoadFile` returns status; `Sram_OpenSave` returns it.
4. Callers — ACCEPTED under D-047: check all `Sram_OpenSave()` call sites in `z_file_choose.c` and `BetterSaveMenu.cpp`; on non-OK, file select returns to its main menu without entering `Select_Init`/`Play_Init`, while pause-menu reloads remain on the choice prompt without advancing or applying success-only mutations.
5. File-select guard — ACCEPTED under D-049 (authorized by D-048): an on-disk slot with `slotStatus != SAVE_LOAD_OK` cannot be chosen as a new game or copy destination. Empty slots with `slotStatus == SAVE_LOAD_OK` retain normal behavior. The new-game guard is in `z_file_choose.c` (`FileChoose_UpdateMainMenu`); the sole copy/erase-file exception is the copy-destination eligibility guard in `z_file_copy_erase.c` (`FileChoose_SelectCopyDest`). Copy-source, actual copy, erase, and other copy/erase behavior are unchanged. Erase of an unloadable slot remains as-is (Checkpoint 5). Unloadable slots still look like empty slots in the UI; status drawing was out of scope, while selection is refused with existing error-sound feedback.
6. Split-save write protection — ACCEPTED under D-051 (authorized by D-050): track physical split form per slot using `LoadPlan.splitForm`; refuse in `SaveManager::SaveSection` before snapshot/queue and recheck in `SaveFileThreaded` under the mutex to stop queued-write races. Preserve split markers through slot metadata copy, clear them on legacy classification and deletion, and reset `slotStatus` to `SAVE_LOAD_OK` when deleting a file so Step 5's guards recognize the deleted slot as empty. This is read-only protection only; no split writer until Checkpoint 5.
7. Wire `save_codec` sources into the game target — ACCEPTED under D-052: add only the three production `.cpp` files to `ALL_FILES` and the top-level codec include path in `soh/CMakeLists.txt`. The CMake change has not been configured or built.

## 5. Files likely to change (in Shipwright, on `task-004-split-save` only)

`save_codec/` (new `SlotClassifier.*`, `SlotMeta.*`, tests, `CMakeLists.txt`), `soh/soh/SaveManager.h`, `soh/soh/SaveManager.cpp`, `soh/src/code/z_sram.c`, `soh/include/functions.h`, `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c`, `soh/src/overlays/gamestates/ovl_file_choose/z_file_copy_erase.c` (Step 5 copy-destination guard only), `soh/soh/Enhancements/QoL/BetterSaveMenu.cpp`, `soh/CMakeLists.txt`. Not touched: loaders' logic, `SaveBase`, copy-source, actual copy, erase, other copy/erase behavior, Anchor, `libultraship`.

## 6. Host-test coverage (Linux x86_64, g++, clang++, ASan+UBSan; no game build)

- Classification of all 57 golden vectors plus new classification vectors for each of the six classes (including legacy rando/speedrun staying `Legacy`, `base` beside split sections, one-of-two sections, version skew, split with `fileType != 0`).
- `ExtractSlotMeta` equals the manifest `expectedMeta` for the 11 accepted vectors, legacy form versus recombined split form (both sanitized-real pairs included), and unreadable-field cases.
- Property tests: refusals are side-effect-free (inputs unchanged, no "quarantine" outcome); recombined output is byte-identical to the legacy file.
- `StagedLoad`: failure at each step restores the snapshot exactly, returns non-OK, and success leaves the new state.
- **Not host-testable (needs the owner's full build):** `SaveManager`, file-select and `BetterSaveMenu` wiring, popups, the CMake integration. I will provide a manual checklist (copies of the two real saves, hand-made split fixtures, each status, in-game reload failure) and will not claim game-level verification.

## 7. Risks

1. **Game integration is unbuilt by me.** Step 7 and every game-side edit need the owner's build and device checks; a full-game build needs separate approval (D-008).
2. Behavior changes for legacy files: a failed load no longer starts the game (this is the F2 fix); an unknown top-level `version` is refused instead of opening a blank game that later overwrites the file (decision D3).
3. A split slot is read-only until Checkpoint 5 (decision D5). No writer exists yet, so a split file can only come from tests or hand edits; F1 (old builds open a split file as a blank game) still applies and needs the "no downgrade" documentation.
4. In-game reload failure: `Save_LoadFile` already recreated the rando context before the failure, and tracker globals are not restored. Prepared validation makes this unlikely; the fallback is to return to file select.
5. Startup scan side effects (rewrite/rename) are legacy-only today; any new branch that touches a split file would be a data-loss bug, so tests assert byte equality of the on-disk file after every scan outcome.
6. File-select edits touch C overlay code that compiles only in the full game.

## 8. Owner decisions — APPROVED 2026-12-03 (D-040)

- **D1 (approved):** restore the pre-`InitFile` `gSaveContext` snapshot (section 3) instead of the post-`InitFile` clean state.
- **D2 (approved; AMENDED by D-041, 2026-12-04):** `Unsupported` = split form with a present nonzero/malformed `fileType`, or `fileType` absent beside a `randomizer` section. An explicit integer `fileType` 0 is authoritative: a `randomizer`/`speedrun` section beside it does not make the file Unsupported and is preserved. Original wording (superseded): non-vanilla `fileType` or a `randomizer`/`speedrun` section; legacy rando/speedrun files stay `Legacy` and load as today.
- **D3 (approved):** an unknown top-level `version` is `Incompatible` (refused, untouched) rather than loading defaults.
- **D4 (approved):** the file-select guard against choosing an existing-but-unloadable slot as a new game or copy target (step 5).
- **D5 (approved):** split slots are read-only for saving until Checkpoint 5 (step 6).
- **D6 (approved):** a corrupt split file is refused untouched in this checkpoint (no quarantine); the recovery chain is Checkpoint 6.
- **D7 (approved, revised):** the owner runs the full-game build and the manual game-side verification (steps 2–7 game files, checklist in section 6). Claude runs only the Linux host tests of `save_codec` (g++, clang++, ASan+UBSan) and no full-game or other-platform build. Game-side changes are therefore delivered unbuilt and unverified by Claude, and reported that way.

## 9. Boundaries carried into implementation

- Work only on Shipwright branch `task-004-split-save`, cut from the exact pinned source; never change `anchor-ios-networking`. No merge or PR without separate owner approval.
- Each Checkpoint 4 step requires its own owner authorization. An accepted/authorized step does not authorize later steps.
- Checkpoint 5 (write path, migration, copy/erase and durability) is out of scope.
- **D-039 is out of scope.** Session start/resume must merge all compatible participant WorldStates with field-specific rules. Checkpoint 4 only validates and loads one participant's own save; it adds no multi-file reconciliation, merge rules, Anchor or networking code.

## 10. Owner acceptance — Step 1 (D-042, 2026-12-04)

The owner accepts Step 1 only at Shipwright `task-004-split-save` head `a1bc60ad1941a31059c9d5ee7d9fe9394db6f1d3`. Accepted deliverables are `ClassifySlot`, `ExtractSlotMeta`, `StagedLoad`, and their `save_codec` host tests/documentation.

Reported final Linux g++ results: existing codec suite 2,396 checks and slot suite 12,719 checks, both with 0 failures. The final test-only additions were not rerun with clang++ or sanitizers.

This acceptance does not authorize Step 2 or any later step. D-039 remains outside Checkpoint 4.

## 11. Owner acceptance — Step 2 (D-043, 2026-12-04)

The owner accepts Step 2 only at Shipwright `task-004-split-save` head `2c6a7f31adc794f1fd68b7d45dc82134a8ba6119`. Accepted scope: `SaveLoadStatus` and `slotStatus`; side-effect-free `PrepareLoad`; startup scanning through `ClassifySlot`; vanilla metadata extraction through `ExtractSlotMetaFromContainer`; and protection of split-form files from startup-scan rewrites/renames. Legacy Randomizer and Speedrun metadata handling remains inline.

The accepted head includes these review corrections:
- Legacy `sections.base.version`: integer versions 1–4 supported; missing/malformed is Damaged; other integers are Incompatible.
- `isMasterQuest`: absent defaults to false; only JSON booleans accepted.
- `sohStats.data`: required and must be an object; missing individual build-version fields inside a valid object retain defaults.

Reported final g++ host tests: 2,396 existing codec checks and 12,923 slot checks, 0 failures. clang++ and sanitizers were not rerun after the final Step 2 fixes.

**Not verified:** `SaveManager.h/.cpp` has not been compiled, linked or run. Host tests cover the pure `save_codec` layer only. This acceptance records source review, not game-build/runtime verification. The owner performs the full-game build and manual game-side verification under D-040 D7; codec sources are wired into the game target in Step 7.

## 12. Step 3 authorization and acceptance — D-044 / D-045 (2026-12-04)

D-044 authorized Step 3 only, starting from accepted Step 2 head `2c6a7f31adc794f1fd68b7d45dc82134a8ba6119`. The owner accepted the completed Step 3 source review under D-045 at Shipwright `task-004-split-save` head `cc4572361d36b6abca4ca599650742e272a4518a` (implementation `63e4f2e157c6ad609d503c4379334215dac5d9de`, followed by a comment-only correction in `soh/include/z64save.h`).

Accepted scope and behavior:
- Stage `SaveManager::LoadFile` with the existing `StagedLoad` helper and the exact `LoadPlan` produced by `PrepareLoad`.
- Return `SaveLoadStatus` from `SaveManager::LoadFile`, `Save_LoadFile` and `Sram_OpenSave`.
- Run validation before load-side effects; snapshot `gSaveContext` before `InitFile(false)` and restore it if snapshot creation, `InitFile`, or a section loader fails. Report `SAVE_LOAD_LOADER_FAILED` for a staged-pipeline failure.
- **No quarantine in Step 3:** leave every file untouched on refusal/failure, including parse-damaged files and Legacy/Split loader failures. The form of a parse-damaged file cannot be reliably identified. The recovery chain and any quarantine after its exhaustion are deferred to Checkpoint 6.
- The Step 3 file boundary was `SaveManager.h/.cpp`, `z_sram.c`, and required C-compatible declarations in `z64save.h` and `functions.h`. Step 4 callers `z_file_choose.c` and `BetterSaveMenu.cpp` were not touched.

**Verification boundary:** this is source-review acceptance only. Step 2 and Step 3 game-side code remain uncompiled, unlinked and unrun. The previously reported g++ host tests (2,396 codec checks and 12,923 slot checks, 0 failures) cover `save_codec` only; clang++/sanitizers were not rerun after the final Step 2 fixes. No build/test was run for the final comment-only correction. The owner performs the full-game build and manual verification. No merge or PR.

A known residual is that non-`gSaveContext` global state reset before loading (including Randomizer/tracker state) is not restored on staged-load failure. At the time of Step 3 acceptance, Steps 4–7 and Checkpoint 5 remained unauthorized; Step 4 was subsequently authorized under D-046 and accepted under D-047, Step 5 was authorized under D-048 and accepted under D-049, and Step 6 was authorized under D-050. Step 7 and Checkpoint 5 still require separate owner approval. D-039 remains out of scope.


## 13. Step 4 authorization — D-046 (2026-12-04)

The owner authorized Step 4 only, based on accepted Step 3 Shipwright head `cc4572361d36b6abca4ca599650742e272a4518a` on `task-004-split-save`.

Scope:
- Integrate the `SaveLoadStatus` returned by `Sram_OpenSave()` at every existing call site in `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c` and `soh/soh/Enhancements/QoL/BetterSaveMenu.cpp`.
- In `FileChoose_LoadGame`, check every branch that calls `Sram_OpenSave()`. On non-OK, do not enter `Play_Init` or `Select_Init`; return to a usable file-select state and preserve the Step 3 error popup. Keep independent `Sram_InitDebugSave` and `Sram_InitBossRushSave` paths unchanged.
- In both BetterSaveMenu reload/reset paths, on non-OK do not advance the pause flow or perform success-only mutations (including setting `gSaveContext.ship.resetToSpawn`). Leave the current gameplay/pause state usable, relying on Step 3's context restoration and error popup.
- Only those two caller files are in scope. No SaveManager, `z_sram.c`, status API, Step 5 slot-overwrite/copy-target guard, save UI, write path, migration, copy/erase, durability, gameplay/network or unrelated changes.
- The return type is already declared in `functions.h`; no declaration change is expected. Claude may run only approved Linux host tests. No full-game or other-platform build. The owner performs full-game build and manual UI/game verification. No merge or PR.

Stop for owner review after Step 4. Steps 5–7 and Checkpoint 5 remain unauthorized; D-039 remains out of scope.

## 14. Step 4 acceptance — D-047 (2026-12-04)

The owner accepts Step 4 only at Shipwright `task-004-split-save` head `98a7db007930f2fd8c03d6a0a9c7857960056e11`, directly on accepted Step 3 head `cc4572361d36b6abca4ca599650742e272a4518a`.

Accepted implementation and behavior:
- Exactly two files changed: `z_file_choose.c` and `BetterSaveMenu.cpp` (39 insertions, 8 deletions). All four `Sram_OpenSave()` callers in those files check the returned status.
- In file select, any non-OK result avoids `Select_Init`/`Play_Init` and all normal post-load setup. The code restores the prior `fileNum` and `gameMode`, clears the black fill, and takes the established file-info fade-out/move-to-slot path to the main menu. It leaves `SM_LOAD_GAME`, so it does not retry on subsequent frames, and restarts the file-select music. Debug-save and boss-rush initialization paths retain their behavior.
- In the pause menu, a non-OK result leaves the existing choice state in place and skips the success sound, pause-flow advance, and `resetToSpawn` mutation. The success sound now follows a successful reload rather than preceding it.
- The Step 3 error popup is neither duplicated nor replaced.

**Verification boundary:** source/diff review only for the caller changes. They have not been compiled, linked or run. Reported g++ host executables pass (2,396 codec checks and 12,923 slot checks, 0 failures), but exercise only `save_codec`; they do not compile/test C/C++ caller integration or UI behavior. No full-game build or runtime verification has occurred. No merge or PR. Steps 5–7 and Checkpoint 5 remain unauthorized and require separate owner approval. D-039 remains out of scope.


## 15. Step 5 authorization — D-048 (2026-12-04)

The owner authorizes Step 5 only, starting from accepted Step 4 Shipwright head `98a7db007930f2fd8c03d6a0a9c7857960056e11` on `task-004-split-save`.

Scope:
- In `z_file_choose.c` / `FileChoose_UpdateMainMenu`, refuse the new-game path when the slot has an on-disk file and `slotStatus != SAVE_LOAD_OK`. Preserve normal empty-slot and valid-save behavior.
- In `z_file_copy_erase.c` / `FileChoose_SelectCopyDest`, refuse a copy destination when its on-disk file exists and `slotStatus != SAVE_LOAD_OK`. Preserve normal empty destination behavior.
- **Explicit narrow exception:** `z_file_copy_erase.c` is in scope only for the copy-destination eligibility guard. Copy-source selection, actual copying, copy animations, erase selection/execution, and all other copy/erase behavior remain untouched.
- An absent save file has `slotStatus == SAVE_LOAD_OK`; do not accidentally block truly empty slots. Confirm this against the accepted `SaveFileMetaInfo` and startup scan implementation.
- No save-slot UI/status drawing, new popups, SaveManager/status API changes, write path, migration, Step 6/7 work, Checkpoint 5, gameplay/network or unrelated cleanup.

**Verification boundary:** Claude may run only approved Linux host test executables. No full-game or other-platform build. Host tests cover `save_codec` only and do not verify the changed C/UI paths. No merge or PR. Stop for owner review after Step 5.

Steps 6–7 and Checkpoint 5 remain unauthorized. D-039 remains out of scope.


## 16. Step 5 acceptance — D-049 (2026-12-04)

The owner accepts Step 5 only at Shipwright `task-004-split-save` head `5c39f2cd04acd3300b60974112d7b03a9460223e`, directly on accepted Step 4 head `98a7db007930f2fd8c03d6a0a9c7857960056e11`.

Accepted implementation and behavior:
- Exactly two files changed: `z_file_choose.c` and `z_file_copy_erase.c` (12 insertions, 2 deletions).
- `FileChoose_UpdateMainMenu` rejects new-game creation when the slot is invalid but its `slotStatus` is non-OK, without entering the new-game flow or replacing its player name. A genuinely absent slot has `slotStatus == SAVE_LOAD_OK` and continues through the original empty-slot path.
- `FileChoose_SelectCopyDest` advances to copy confirmation only for an invalid slot with `slotStatus == SAVE_LOAD_OK`. Existing unloadable files are rejected and not assigned to `copyDestFileIndex`.
- The only authorized change in `z_file_copy_erase.c` is this copy-destination eligibility guard. Copy-source, copy execution/animations and erase behavior are unchanged.
- Accepted SaveManager status semantics: the constructor initializes statuses to OK and startup metadata scanning is called only for files that exist. Existing refused/damaged files receive non-OK status; absent slots remain OK. Failed runtime loads record a non-OK status and mark the slot invalid.
- **UI limitation:** unloadable slots are still drawn/labeled like empty slots, including the copy-destination hover label. Selection is rejected with existing error-sound feedback; no status UI/new popup was added.

**Verification boundary:** source/diff review only. The game UI changes have not been compiled, linked or run. Reported g++ host executables pass (2,396 codec checks and 12,923 slot checks, 0 failures), but exercise only `save_codec`; they do not compile/test the file-select UI paths. No full-game build or runtime verification. No merge or PR. Steps 6–7 and Checkpoint 5 remain unauthorized and require separate owner approval. D-039 remains out of scope.


## 17. Step 6 authorization — D-050 (2026-12-04)

The owner authorizes Step 6 only, starting from accepted Step 5 Shipwright head `5c39f2cd04acd3300b60974112d7b03a9460223e` on `task-004-split-save`.

Scope:
- **Only** `soh/soh/SaveManager.h` and `soh/soh/SaveManager.cpp`. Stop/report before changing another file or declaration.
- Add a per-slot marker for **physical split form**, driven by `LoadPlan.splitForm` rather than only `LoadPlan.isSplit`, so unsupported/inconsistent/damaged split-shaped files are also identified. Update it during startup scan and on every fresh runtime `PrepareLoad` classification, including early validation refusals. Keep it associated with the file slot, not a stale global active-save flag. Preserve prior marker on parse/loader paths only where the fresh classification cannot reliably identify a new form; do not clear it merely because staged `InitFile(false)` runs.
- Legacy classification clears the slot marker. Per-slot metadata copying naturally carries the marker on copy; deletion must clear it. A new or genuinely empty slot starts unmarked.
- Reject a marked split-form slot in `SaveManager::SaveSection` before snapshot creation or worker queueing. Log the refusal; no disk write. Preserve ordinary legacy and new-empty-slot saves.
- Repeat the split-marker check inside `SaveFileThreaded` under `saveMtx` before touching `saveBlock` or writing, to prevent already queued work from overwriting a slot after its split marker becomes active.
- **Required Step 5 lifecycle fix:** in `DeleteZeldaFile`, after deletion, clear the split marker and set `slotStatus = SAVE_LOAD_OK`. Without this, the Step 5 new-game/copy-destination guards keep a deleted unreadable slot blocked. Do not change unrelated delete behavior.
- No split writer, migration, save UI, Step 7/CMake integration, durability/recovery, broader copy/erase, gameplay/network or unrelated cleanup.

**Verification boundary:** Claude may run only approved Linux host test executables. No full-game or other-platform build. The existing host tests exercise `save_codec` only and do not compile/verify the SaveManager changes. No merge or PR. Stop for owner review after Step 6.

Step 7 and Checkpoint 5 remain unauthorized. D-039 remains out of scope.


## 18. Step 6 acceptance — D-051 (2026-12-05)

The owner accepts Step 6 only at Shipwright `task-004-split-save` head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. The initial implementation is `387d61d27b28546da4ded0def1003f976c8cb70a`; the final concurrency correction is `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. Cumulative changes are limited to `SaveManager.cpp` and `SaveManager.h`.

Accepted behavior:
- Track the physical on-disk split form in per-slot `splitFormat`, using `LoadPlan.splitForm`. Set it for split-shaped files even when refused; clear it for classified Legacy, absent and deleted files; preserve it when the file form is unidentifiable; do not clear it during staged `InitFile`. Metadata copy carries the marker.
- Hold `saveMtx` continuously across `PrepareLoad` existence check, read/parse, classification and marker update, preventing a legacy worker from slipping between classification and marker assignment.
- Refuse marked split slots in `SaveSection` before snapshot/queue and recheck under the mutex in `SaveFileThreaded` before touching `saveBlock` or writing.
- Hold `saveMtx` across the physical file copy and metadata transfer in `CopyZeldaFile`, after `DeleteZeldaFile(to)` has completed and released its own lock. Deletion clears `splitFormat` and resets `slotStatus = SAVE_LOAD_OK`.
- Current hook audit found no recursive save calls: the `OnLoadFile` tracker refresh does not save, and the Anchor `OnSaveFile` handler sends team state without calling `SaveSection`. These callbacks execute while `saveMtx` is held, so future hooks must not call save functions that acquire the same mutex.

**Verification boundary:** source/diff review only. Step 6 game-side code has not been compiled, linked or run. The reported g++ host tests pass 2,396 codec checks and 12,923 slot checks with 0 failures, but exercise `save_codec` only; they do not compile/test `SaveManager` integration. No full-game/platform build, merge or PR. The owner handles the full-game build and manual game-side verification.

Step 7 and Checkpoint 5 remain unauthorized. D-039 remains out of scope.


## 19. Step 7 acceptance — D-052 (2026-12-05)

The owner accepts Step 7 only at Shipwright `task-004-split-save` head `477696e33992be6fd1ae50c1c72e47cd55c8d488`, directly on accepted Step 6 head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`.

- **File boundary:** exactly `soh/CMakeLists.txt` (10 insertions, 0 deletions).
- Register `save_codec/OwnershipCodec.cpp`, `save_codec/SlotClassifier.cpp`, and `save_codec/SlotMeta.cpp` in the `soh` target through `ALL_FILES`; add `${CMAKE_CURRENT_SOURCE_DIR}/../save_codec` to the target's private include directories.
- Do not add the standalone `save_codec/CMakeLists.txt`, tests, or an `add_subdirectory(save_codec)` call. The top-level codec files are outside the existing `soh/soh` source glob, so the new registration does not duplicate them.
- Reported standalone Linux host tests: 2,396 codec checks and 12,923 slot checks, 0 failures. They do not exercise the game's CMake target, SaveManager integration, or UI changes.
- **Verification limit:** this CMake change has not been configured or built. No full-game/platform build, link, or runtime verification has occurred. The owner remains responsible for the full-game build and manual game-side verification.
- No merge or PR. Checkpoint 5 and D-039's separate multi-participant WorldState merge remain out of scope.

## 20. Owner build and runtime verification — recorded 2026-12-13

The initial Step 7 acceptance record above correctly stated that no game build had been run as of 2026-12-05. That verification boundary has since changed:

- Owner-reported full-game builds and launches passed on CachyOS x86_64 and Intel macOS x86_64 at `477696e33992be6fd1ae50c1c72e47cd55c8d488`.
- CachyOS manual legacy-save load/modify/save/close/reopen/reload passed. A new save was created in a separate empty slot and did not damage the transferred old save.
- The owner reports a basic Anchor connection/synchronization smoke test between CachyOS and Intel macOS passed. The exact host direction, reconnect behavior and synchronized events were not captured.
- The Intel macOS linker emitted warnings because the app's 10.15 deployment target was linked to Homebrew libraries built for macOS 14.0/26.0. The executable launched locally; support for older macOS versions is not established.
- Copy, delete and Reset / Return to Spawn remain untested/not reported. D-039 remains unimplemented; this smoke test validates only existing Anchor behavior, not the planned multi-participant WorldState merge.

Full evidence, commands, tool versions and outstanding tests are in [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md). No merge/PR or Checkpoint 5 authorization is implied.
