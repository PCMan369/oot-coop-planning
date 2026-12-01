# TASK-004 Checkpoint 1 — read-only preflight audit

**Date:** 2026-11-30. **Scope:** read-only audit of `PCMan369/Shipwright` at the exact pin `ad4168a4e46be941e51965c6b9ad7ad891310030` (branch `anchor-ios-networking`; `git rev-parse HEAD` in the scratch checkout confirmed that SHA). No Shipwright edits, builds, C++ implementation or migration work. RFC-001 and DECISIONS.md are unchanged. Line numbers refer to the pin and are approximate (`SaveManager.cpp` unless stated).

**Verdict:** Checkpoint 1 is finished. Nothing found invalidates the JSON-level codec approach. Four findings (F1–F4, section 8) need owner decisions or plan changes before any source work. **Stopped for owner review.**

## 1. Exact `InitMeta` read set

Two code paths fill `fileMetaInfo[fileNum]`.

**Startup scan** `StartupCheckAndInitMeta` (L615–770) reads the file from disk. This is the path a split file must satisfy.

| Source | Keys read |
|---|---|
| top level | `version` (missing: `assert(false)` then return, slot stays invalid), `fileType` (default 0), `sections` |
| `sections.base.data` | `deaths`, `playerName[]`, `healthCapacity`, `health`, `inventory.{questItems, items[], equipment, upgrades, gsTokens, defenseHearts}`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired` (v1–2 spell it `doubleDefense`), `rupees`, `filenameLanguage` (default 0), `isMasterQuest` (default false) |
| `sections.sohStats.data` | `buildVersionMajor/Minor/Patch` (rando files only, L~640), `buildVersion` (legacy rando inference only) |
| `sections.randomizer` | presence and `data` contents, only to detect old files |
| rando files only | `randomizerInf` bits (Greg, wallet, fishing rod), `randomizer` section data |

**Live `InitMeta`** (L772–) reads `gSaveContext` after load and after every save: the same fields plus `Flags_GetRandomizerInf` (Greg/wallet/fishing rod, vanilla gets `true` defaults) and `quest.id`.

Side effects of the scan to know about:
- A missing or malformed `base` throws inside the `try`; the slot is marked invalid and an "unreadable save" popup is shown; the file is left on disk. A split-only file would be hidden unless the scan is changed.
- A file with a `randomizer` section and `fileType == 0` has the section **erased and the file rewritten** (L~658–668). That is a pre-existing silent rewrite on startup; it would also strip a `randomizer` section from a split file. Recorded as F6 (low).
- A rando file whose version does not match the running build is **renamed** to `file<N>-<ts>.bak` (L~672). Not reachable for vanilla.

`fileMetaInfo` consumers outside `SaveManager.cpp`: `z_file_choose.c` (`FileChoose_IsSaveCompatible`), `Save_GetSaveMetaInfo` users and `FileSelectMoreInfo.cpp` (cosmetic display), and the copy/erase UI. None read the file itself.

**Required for checkpoint 2:** the pure metadata function takes `(base block, sohStats block, fileType)`; the Python P9 field list is extended to the table above (missing today: `health`, `inventory.gsTokens`, the magic/defense flags, `filenameLanguage`, `isMasterQuest`, `fileType`, the `sohStats` version fields).

## 2. Consumers of `sections["base"]`

Searched the whole pinned tree (`git grep` for `"base"`, `sections`, `SECTION_ID_BASE`, `saveBlock`, `ReadSaveFile`, plus Anchor).

| Consumer | Behavior | Split impact |
|---|---|---|
| `StartupCheckAndInitMeta` (L615) | reads `sections.base.data` directly | must read recombined base in memory |
| `LoadFile` (L1345) | iterates all sections; `base` goes to `LoadBaseVersion1–4` | recombine to base block before the loop |
| `SaveFileThreaded` (L1251) | writes `saveBlock["sections"]["base"]` via the `SaveBase` handler | transform after `SaveBase`, remove `base` |
| `SaveManager::ReadSaveFile` / `Ctx_ReadSaveFile` | reads the old binary `oot_save.sav` (v0), converts with `CopyV0Save`, then `SaveSection(fileNum, SECTION_ID_BASE, false)` (L2854) | unchanged; produces legacy files; migration happens later |
| Anchor (`soh/soh/Network/Anchor/*`) | **no** reference to `SaveManager`, save files or `sections` | none today |
| Presets, trackers, stats | use their own sections; do not read `base` | none |
| External readers (save editors, scripts) | none in the pin (no `.py/.js/.ts/.cs/.rs/.go/.lua` save tooling found); outside the pin unknown | split files are unreadable by external legacy tools — document |

Result: **exactly three production readers/writers of `base`** (scan, load, save) plus the v0 conversion writer. This makes the "recombine in memory, keep every existing loader" design tractable.

## 3. Partial saves and thread safety

**Single shared block.** `saveBlock` is one member (L605 initialized at startup, L1355 replaced on each `LoadFile`). It is **not keyed by slot**. `SaveFileThreaded` (L1251) always starts from whatever it holds:
- A full save (`SECTION_ID_BASE`) overwrites every section registered with `saveWithBase == true` and then writes the whole block.
- A partial save rewrites one section into the same block and writes the whole block.

Consequences, all verified in source:
1. **Slot leakage on creation.** New-file creation (`z_sram.c` L~276: `Save_SaveFile()` right after `InitFile`) does not reset `saveBlock`. If slot A was loaded earlier in the session, creating slot B writes B with any section A had that is not re-registered by the full save (unknown/mod sections and `randomizer`/`speedrun` when not applicable). With split saves the same leak would copy A's `campaign`/`playerId` into B unless the new-slot path resets the block. **Plan change:** reset `saveBlock` at file creation and after erase, as part of the split work (new finding F3).
2. **Erase of the loaded slot** does not clear `saveBlock`, so a later partial save can recreate the erased file from the stale block.
3. **Partial-save callers** (grep of the pin): `randomizer_entrance.c` L760/802 (rando), `randomizer_check_tracker.cpp` (6 call sites), `randomizer_hint_tracker.cpp` L128, `hook_handlers.cpp` L507 (rando), and `randomizer_item_tracker.cpp` L1371, which saves tracker notes. The item tracker window also works in vanilla (it guards rando features with `IS_RANDO`), so **a vanilla split slot can receive partial saves**. Required behavior: a partial save must write the block as the last full save/load left it, in split form, and must never write a `base` section next to `world`/`player`.

**Threading.**
- `smThreadPool = BS::thread_pool(1)` (L197): one worker; saves run in FIFO order. `ThreadPoolWait()` is called on exit and after creation, and before copy/erase **only** through the OnExitGame hook, not in `CopyZeldaFile`/`DeleteZeldaFile`.
- `SaveSection` (L1308) copies `gSaveContext` into a heap snapshot on the caller thread, then `detach_task`s `SaveFileThreaded`, which takes `saveMtx` (L1252). `LoadFile` and the startup scan also take `saveMtx`; **copy and erase do not**.
- `SaveFileThreaded` still reads **live global state on the worker** for `fileType` (`IS_RANDO`/`IS_SPEEDRUN`, L1256–1261) and for the post-write `InitMeta` (L772). A quest/slot change between enqueue and execution can produce a snapshot/fileType mismatch. The split work must take both from the snapshot.
- Detached saves can finish after an erase and recreate the file.

**Result:** the synchronous `CommitSnapshotSync` and the lock/reset rules in the plan (5.B, 5.F) are justified by source. Added to the plan: block reset on create/erase, snapshot-derived `fileType`/metadata.

## 4. `LoadFile` quarantine and recovery implications

Behavior (L1345–1426), with `saveMtx` held:
1. `InitFile(false)` resets `gSaveContext`; `saveBlock` is replaced from disk.
2. Missing `version`: `assert(false)` (no-op in release) and execution continues; `saveBlock["version"]` then throws `nlohmann::json::type_error` or access error → falls into the catch.
3. Unknown top-level `version`: logged, `assert(false)`, **no exception**, nothing loaded, then `InitMeta` runs and the game starts with the `InitFile` defaults.
4. Unloadable section (no handler): logged and skipped. Unknown section **version**: logged, `assert(false)`, skipped (release builds continue). Neither throws.
5. **Any exception** anywhere in 1–4, including a throw from a base loader: the catch renames the file to `file<N>-<unix-ts>.bak` and shows "save file corruption is suspected". There is no distinction between a corrupt file and a file this build merely cannot read.

Implications for RFC-001:
- **§5.4 conflict (confirmed).** A split file with an unsupported `schemaVersion`/`maskVersion` must be left untouched. The classification and version checks therefore have to run **before** this `try`, and nothing inside the `try` may throw for a split-format reason.
- **Old build opens a split file (new finding F1, high).** A build without split support finds `world`/`player` as unloadable sections (skipped), no `base` section, loads defaults, and starts with a **blank game**. The next save writes a new `base` into the block, which still contains `world`/`player`. The result is a file with both: new progress in `base`, old progress in `world`/`player`. The RFC's "base ignored when split" rule would then silently discard the old build's progress. A pure downgrade cannot be prevented by the new code. Mitigations to decide: migration stays developer-only and default OFF; `.pre-split.bak` is the recovery path; a documented "no downgrade" rule; optionally a top-level key (not `version`, which old builds do not refuse on) that a future-compatible reader uses to detect `base` written after split and refuse. Recommendation: document and keep the default OFF; add the detection rule as an RFC clarification (section 7).
- **Unknown top-level `version`** loads defaults without quarantine and the next save overwrites the file (item 3). Not a split issue today, but it shows the app has no "refuse" path; the new refuse path is new behavior and needs its own UI message.
- **Recovery chain.** The existing quarantine rename is the only recovery today. The planned chain (current → `.prev` → `.pre-split.bak`, RFC §5.4–5.5) must run on a parse or in-file validation failure **before** the quarantine rename; the rename is reached only when the chain is exhausted. A thrown exception from a base loader after a successful split validation is a different case (the file is valid, the loader failed): it should **not** quarantine a file that validated, because the original file is the only copy. Needs an owner decision (checklist 7, refined).
- The startup scan has its own quarantine (`.bak` rename, rando version mismatch only) and its own rewrite (F6).

## 5. Mask-table verification against the pin

Checked against `ad4168a`:

| Item | Finding | Action |
|---|---|---|
| Forest Temple scene index 3 | **Verified.** `scene_table.h`: `0x03 Bmori1_scene SCENE_FOREST_TEMPLE`. Water Temple is `0x05`. | status → Traced |
| `swch` bit 0x1B (Forest Temple) = T | **Verified as transient.** `z_en_po_sisters.c` L572 `Flags_SetSwitch(play, 0x1B)` and L823 `Flags_UnsetSwitch` (same actor, poe sisters sequence); `z_bg_po_syokudai.c` L107 reads it. Other readers (`En_Go2`, `En_Siofuki` using 0x1B/0x1C/0x1E) are in other scenes. Whether the poe actor appears in scenes other than 3 was not checked (placement data is not in the tree). | keep T; note scene-3 scope as a residual |
| Water Temple `swch` 0x1C–0x1E = W | **Verified.** `z_bg_mizu_water.c` header: water level set by switches 0x1C, 0x1D, 0x1E; set/unset by `WATER_TEMPLE_WATER_F1/F2/F3_FLAG`. | no change |
| `eventChkInf` 0xA9 and 0xAC | **Verified names:** `LEARNED_SONG_OF_TIME` (0xA9), `LEARNED_REQUIEM_OF_SPIRIT` (0xAC). Both are song learns, so P (song-a). They sit inside the RFC's U range 0xA0–0xBA like 0xAA. | keep P; add an override note (O-2) |
| `eventChkInf` 0xAA | **Verified name:** `BONGO_BONGO_ESCAPED_FROM_WELL`. The table classifies it **W** (D-001) and already carries an OWNER REVIEW note because it sits inside the RFC's U range 0xA0–0xBA. Consumers found: timesaver hook (sets it), rando (reads it). The source confirms it is a story-completion bit, not an area-entry bit; it supports W. | keep W; owner to confirm the override of the RFC range (O-2) |
| Songs 0x50–0x5B | **Partially verified:** named bits 0x50–0x52, 0x54, 0x55, 0x57, 0x59, 0x5A, 0x5B. Bits 0x53, 0x56, 0x58 have no named constant in `z64save.h`. | table keeps them; flag 3 unnamed bits |
| Trial bits 0xAD, 0xBB–0xBF | `z_demo.c` L1224–1259 sets each after the trial cutscene, **and the same case immediately clears the same bit** (`eventChkInf[11] &= ~0x800`, L1225, for 0xBB, the arithmetic matches `0xBB = word 11, bit 11`). Reads: the all-six check in case 113 (barrier cutscene, `z_demo.c` L1263), timesaver, rando. Net persistence of these bits is therefore **unclear** from this source alone. | **keep U** (matches the table and the RFC); do not move to W until traced; open item O-1 |
| `questItems` bit 23 / 24–27 | `QUEST_SKULL_TOKEN = 0x17` (bit 23) confirmed in `z64item.h`. | bit 23 stays U (gold skulltula count is separate, D-027/029); 24–27 not re-checked |
| `infTable[26]` all W | not re-verified this pass | unchanged |
| Key names | `SaveBase` v4 writes these top-level keys (mask `wholeFields` checked against that list): all present **except** `healthAccumulator`, `magicCapacity`, `rupeeAccumulator`, `respawn`, and a top-level `defenseHearts` (only `inventory.defenseHearts` exists). `inventory.dungeonItems` **is** written (real save has it). `cutsceneIndex`, `unk_54`, `randomizerInf`, `isMasterQuest`, `filenameLanguage` are written and unlisted, so U. | the five entries are dead (match nothing): harmless for correctness; correct the evidence strings (below) |

`questItems` appears in the table as field name `questItems` (nested path `inventory.questItems`); `masks.py` locates it by address, which is why P1+ passes on real saves.

**Recommended corrections (planning repo only, not made in this checkpoint):** (a) set the Forest/Water Temple scene-index evidence to "Traced: scene_table.h"; (b) mark the five dead entries `Named, not persisted by SaveBase v4 (pin ad4168a)` or remove them in a `maskVersion` 2 if the owner prefers a tight table; (c) add the 0xAA/0xA9/0xAC override-of-RFC-range note. None changes any real classification, so v1 can stay immutable. The table has not been edited.

## 6. Other preflight items (from plan section 6)

- **New-slot creation** (item 5): `Sram_OpenSave` calls `Save_LoadFile` (`z_sram.c` L82) to load; creation goes `InitFile` then `Save_SaveFile` (L276) with `threaded == true` followed by `ThreadPoolWait` — see F3 for the block-reuse issue.
- **Section behavior** (item 6): `base` loaders v1–4 and `SaveBase` v4 registered (L177–187); `randomizer` (saveWithBase) and `speedrun` sections exist only when applicable; unknown section versions are logged and skipped, not fatal, in release builds.
- **Platform sync APIs** (item 7): not verified; needs on-device testing, no claims.
- **Source builds:** none run; no build was needed.

## 7. Recommended plan corrections (made in `TASK-004_SAVE_MANAGER_PLAN.md` revision 3)

1. Block reset on creation and erase; snapshot-derived `fileType`/metadata on the worker (F3, F4).
2. Old-build downgrade hazard documented as a limitation with developer-only/default-OFF as mitigation (F1).
3. Refine decision 7: quarantine only when parse or in-file validation fails after the recovery chain; never for a file that validated.
4. Mask table: no reclassification; three documentation corrections; trial bits stay U pending O-1.
5. A1 proposal prepared separately (`RFC-001_AMENDMENT_PROPOSAL_A1.md`); RFC-001 and DECISIONS untouched.

## 8. Unresolved issues for the owner

| ID | Severity | Issue | Recommended default |
|---|---|---|---|
| F1 | High | Old builds open split files as blank games and a later save writes `base` beside `world`/`player` (silent progress loss on downgrade) | Keep migration developer-only, default OFF; document "no downgrade"; ask whether the RFC should define behavior for `base` present beside split sections (refuse, not ignore) |
| F2 | Medium | `LoadFile` quarantines any file that throws, including a validated split file whose base loader throws | Do not quarantine a file that passed split validation; surface a distinct error; keep the file |
| F3 | Medium | `saveBlock` is global and not reset on new-file creation or erase: slot leakage, stale-block recreation | Reset the block at create and erase in the split work |
| F4 | Medium | The save worker reads live `gSaveContext` for `fileType` and `InitMeta` | Derive both from the snapshot; synchronous commit path does it by construction |
| F5 | Low | Pre-existing: unknown top-level `version` loads defaults and the next save overwrites the file | Out of scope; note only |
| F6 | Low | Pre-existing: startup scan erases a `randomizer` section from a `fileType 0` file and rewrites it | Out of scope; note; make sure the split path never trips it |
| O-1 | Low | Trial bits: set then cleared in `z_demo.c`; net persistence unknown | Keep U; trace Ganon's Castle trial actors in a later audit |
| O-2 | Low | 0xAA (W), 0xA9/0xAC (P) classified individually inside the RFC's U range 0xA0–0xBA | Confirm the specific entries override the range; unlisted bits in the range stay U |

Not verified in this checkpoint: runtime behavior (nothing was built or run); `eventChkInf` 0xA2, 0xAB, 0xAE, 0xAF (unnamed, left U); `questItems` bits 24–27 and `infTable[26]`; whether Poe sister actors appear outside scene 3; external save tools outside the pin.
