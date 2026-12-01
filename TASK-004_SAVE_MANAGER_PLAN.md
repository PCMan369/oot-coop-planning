# TASK-004 — SaveManager split-save integration

**Status: PROPOSED PLAN, revision 2 (2026-11-30) — not approved for source implementation.** RFC-001 approval (D-035) authorized TASK-003 only. The owner must separately approve this task (checklist in section 9) before any Shipwright source edits or builds. Shipwright remains read-only until that approval is recorded.

**Planning base:** planning repo `main` at `43bb73b` (TASK-003 speedrun/rando refusal by `fileType`); earlier base `dd6421118c907a1856d3c1cb75a5e32054524bad` (TASK-003 complete).

**Target source:** `PCMan369/Shipwright`, branch `anchor-ios-networking`, exact commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only; this revision read it at exactly that commit). Do not substitute another branch or commit. HarkinianPad and libultraship remain untouched.

**This revision** incorporates the 2026-11-30 plan review. RFC-001 and DECISIONS.md are **not** edited; items that need an RFC change are recorded as amendment requests in section 4.3 and require owner approval.

## 1. TASK-003 evidence (current)

- Offline tooling lives in `tools/` (Python stdlib only). Current results: 35 unit tests OK; synthetic validator PASS 52 / FAIL 0 / NOT RUN 10; the two supplied real vanilla saves PASS 70 / FAIL 0 / NOT RUN 1 combined (52 synthetic + 18 real-save PASS rows; the one real P1 row is NOT RUN because P1 is table-only and covered synthetically). The 70 is not 70 real-save passes.
- Review issues found in TASK-003 are fixed: the real-save runner now omits the explicit quest so `isMasterQuest` detection is exercised (`a7ede03`, with the mixed-quest P5 refusal check isolated so a failed `Split()` cannot pose as a verified refusal); speedrun, rando and every other non-vanilla `fileType` are refused (`43bb73b`), and `isMasterQuest` is never used alone to classify a file.
- Not tested: any real MQ, speedrun, mid/late-game or Anchor-era save; the actual C++ `WriteFileSafely` on a device. P8 is a Python scratch-directory model, not a durability test. P9 in Python is **incomplete**: its field list omits `health`, `inventory.gsTokens`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired`, `filenameLanguage`, `isMasterQuest`, top-level `fileType` and the `sohStats` build-version fields that the pinned `StartupCheckAndInitMeta` actually reads (section 2). It is updated in checkpoint 2 and re-verified in C++.
- The two real saves stay local and are never committed (section 5.H).

## 2. Verified pinned-source baseline

Read read-only from `ad4168a` (`soh/soh/SaveManager.cpp`, `soh/soh/util.h`, `soh/include/z64save.h`). Line numbers are approximate.

**File types and quest.**
- `FileType` (`util.h`): `VANILLA=0, RANDO=1, PRESET=2, SPOILER=3, SPEEDRUN=4`. Top-level integer `fileType` is written in `SaveFileThreaded` (about L1255–1261) from `IS_RANDO` / `IS_SPEEDRUN`; `LoadFile` reads it with a vanilla default (about L1362), so a missing key means vanilla.
- `isMasterQuest` is written for `QUEST_MASTER` **or** `QUEST_SPEEDRUN_MASTER` (about L2391) and read by the v2–v4 base loaders (about L1823/2050/2224). It therefore cannot identify a quest on its own; `fileType` is the discriminator.
- `SaveSection` returns early for `fileNum == 0xFF / 0xFE` ("Don't save in Boss rush"), so Boss Rush has no persistent slot file.

**Startup scan and metadata** (`StartupCheckAndInitMeta`, about L615–775). The exact read set from `sections` is:
- base: `deaths`, `playerName[]`, `healthCapacity`, `health`, `inventory.questItems`, `inventory.items[]`, `inventory.equipment`, `inventory.upgrades`, `inventory.gsTokens`, `inventory.defenseHearts`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired` (v1–2 name `doubleDefense`), `rupees`, `filenameLanguage` (default 0), `isMasterQuest` (default false); rando files also read `randomizerInf` bits and the `randomizer` section (rando is never split).
- top level: `fileType`.
- `sohStats`: `buildVersionMajor`, `buildVersionMinor`, `buildVersionPatch`, `buildVersion`.
- Anything missing in base throws inside the `try`, marks the slot invalid and shows an "unreadable save" popup while leaving the file on disk. A split file (no `base`) would be hidden this way unless the scan is changed. (The live `InitMeta(fileNum)` reads `gSaveContext` instead; it is also called from the save worker thread after the write.)

**Load** (`LoadFile`, about L1346–1420). Takes `saveMtx`; for each serialized section calls the registered loader for its version; unknown section **versions** hit `assert(false)` (a no-op in release builds); and **any exception** in the whole block renames the file to `file<N>-<unix-time>.bak` and shows "save file corruption is suspected". That catch-all is incompatible with RFC-001 s5.4 (version failures must leave the file untouched) and must not be reachable for split-file version or validation failures.

**Save** (`SaveSection` / `SaveFileThreaded`, about L1251–1330).
- `SaveFile` = `SaveSection(fileNum, SECTION_ID_BASE, threaded=true)`: it copies `gSaveContext` and runs the write on a thread-pool task (`detach_task`), under `saveMtx`. `threaded=false` exists "except during file creation".
- A full save runs every handler marked `saveWithBase` into the member `saveBlock`; a partial save (non-base section ID) rewrites only that section **into the same `saveBlock`** and then writes the whole block. `saveBlock` is the content last loaded/saved, so partial saves depend on it still holding the sibling sections of the right slot.
- After the write, `InitMeta(fileNum)` and the `OnSaveFile` hook run on the worker thread.

**Durability** (`WriteFileSafely`, about L63–100). Temp file is `<name>.temp` (not `.tmp`); `fflush` then `_commit` (Windows) or `fsync` (elsewhere, except Switch/Wii U); `std::filesystem::rename`. No parent-directory sync, no `F_FULLFSYNC` on Apple platforms, no backup rotation. Switch/Wii U use a non-atomic remove-then-copy (out of scope, D-006). The output is `dump(1)` (pretty-printed).

**Copy / erase** (`CopyZeldaFile`, `DeleteZeldaFile`, about L2487–2510). Copy = `DeleteZeldaFile(to)`, then `std::filesystem::copy_file(main only)`, then copy `fileMetaInfo`. Erase removes the main file only, resets `fileMetaInfo`, fires `OnDeleteFile`. Neither takes `saveMtx` nor waits for the thread pool, and neither knows about `.prev`, `.pre-split.bak` or `.temp` sidecars.

**Other.** `base` is registered with loaders v1–v4 and `SaveBase` v4 (about L177–187); the only `sections["base"]` read found in `SaveManager.cpp` is the startup scan (full-tree audit is a preflight item, section 6). `gSaveContext` stays the single runtime state.

Pinned source links:
- SaveManager.cpp: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/SaveManager.cpp
- SaveManager.h: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/SaveManager.h
- z64save.h: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/include/z64save.h
- util.h (`FileType`): https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/util.h

## 3. Goal

Add local SaveManager persistence for versioned world and player sections in one `file<N>.sav` container while keeping the single `gSaveContext` runtime model. This is a local persistence foundation only. It does not complete multiplayer synchronization, the D-034 persist-before-broadcast requirement (it supplies the synchronous durable-commit primitive that requirement needs), world replacement, or campaign authority; those need later tasks.

## 4. Design decisions (recommended defaults; owner approval needed — section 9)

### 4.1 JSON-level codec over existing SaveBase output and loaders

- **Write:** run the existing `SaveBase` handler into the base JSON exactly as today, then (for a split slot) transform that base JSON into `world` + `player` sections with the ownership masks, remove `base` from the block, and write all sections together. No field-by-field C++ serializer is written.
- **Read:** detect split format, validate both sections, recombine `world ⊕ player ⊕ local` into a base JSON block **in memory**, then feed it to the existing v1–v4 base loaders. `gSaveContext` is not touched until validation has passed.
- The C++ transform is a 1:1 port of the Python `split_data` / `recombine_data` (U-by-default, verbatim unknown keys, word-level masks), so parity is testable. Migration runs at a full-save boundary, which always writes base v4, so only v4-shaped data is ever split; the recorded base section version (4.3) must have a registered loader or the file is refused as incompatible.
- Rejected alternative: "view serializers" that re-implement each field; they risk drift from the loaders and silent loss of fields the mask table does not name.

### 4.2 RFC-layout mapper and golden vectors **before** any C++

The Python library's trees mirror `base.data` paths for validator purposes; the physical schema is RFC-001 s2 (`clock`, `flags`, `scenes`, `claims`/`progress`, `local`). Before C++ starts (checkpoint 2):
- add a Python mapper to and from the RFC s2 layout with round-trip tests (P2/P3/P5 re-run through it);
- define one canonical JSON form (compact, keys sorted) and generate **golden vectors**: sanitized synthetic and sanitized real-derived `legacy -> split` pairs;
- generate the C++ mask header from `mask_table_v1.json` with a script, and add a staleness check so the header cannot drift from the JSON;
- update the Python P9 to the exact metadata read set (section 2) and add a speedrun/rando refusal vector set.
The C++ codec must reproduce the golden vectors byte-for-byte; the unit tests consume them by path.

### 4.3 RFC amendment requests (**owner approval required**; RFC-001 and DECISIONS are not edited by this plan)

- **A1 — base section metadata (blocking).** RFC s2.3 has no place for what `Recombine` needs to rebuild the legacy file: the base section's own `version` and its position among the sections. Proposed addition to `player`: `baseSection { version: int, index: int }` (extra non-`data` keys of the base section, if any, are carried verbatim in a `meta` object). The Python library already stores `baseSection { index, meta }` in `player`; `schemaVersion` stays 1 because nothing has shipped.
- **A2 — fork semantics (deferred, not needed for TASK-004).** Copying a slot keeps `campaign.id` but gives the copy a new `playerId`, so two files can share `campaign.id` and `revision` with diverging worlds, and the RFC s5.5 rule "revision <= current is a no-op" would then misjudge them. Needs a rule (for example a world content digest or fork marker) in the later world-replacement task. TASK-004 only preserves `campaign.id` on copy and does not implement replacement.
- **A3 — `createdAt` units.** RFC says `int64`. Proposal: Unix **milliseconds**, matching `sohStats.fileCreatedAt` (real saves hold values like 1795565964546); at migration use `fileCreatedAt` if positive, else migration time.
- **A4 — `playerId` scope.** RFC says "local, random, stable". Proposal: one random 128-bit id **per save file**, generated at migration, regenerated on copy.

## 5. Proposed implementation scope

### A. C++ ownership codec
- Port the Python split/recombine and validation (overlap, malformed trees, version and `maskVersion` mismatch, inconsistent sections) to a pure, framework-light C++ unit with no `gSaveContext` dependency.
- Mask table v1 comes from a **generated header** (4.2). `claim_list_v1` has only flag entries already present in the table, so C++ v1 reads no scene claims; an unknown claim-list or mask version is refused. No new classifications, no `maskVersion` change.
- Preserve U/T data and unknown JSON fields exactly. Never mutate inputs.

### B. Format-aware read/write
- A pure `ClassifySlotFile(json)` returns Legacy / Split / Damaged (exactly one of world/player) / Incompatible (valid JSON, unsupported or mismatched versions) / Unsupported (non-vanilla `fileType`), so the decision can be tested on the host.
- **Supported file type: top-level `fileType == 0` (or absent, as the pinned loader treats it) only.** Rando, speedrun and every other `fileType` are never split and keep today's behavior; `isMasterQuest` alone never classifies a file (speedrun-master also sets it). Quest for the campaign is `mq` iff `isMasterQuest == true` on a supported file, else `vanilla`.
- Never load legacy `base` and split sections together; a split file's `base` is ignored per RFC s4, and a write of a split slot removes `base` from `saveBlock` so both cannot coexist on disk.
- **Version and validation failures happen before the existing `LoadFile` try/catch** so the catch-all rename-to-`.bak` cannot fire for them (file untouched, "requires a compatible build, or explicit recovery"). A demonstrably corrupt split file follows the recovery chain (E); only if it is exhausted may the existing quarantine rename apply (decision 7).
- Save world and player together in one atomic snapshot; preserve every sibling section (`sohStats`, trackers, `speedrun`, others) byte-for-byte; a partial save (stats, trackers) must not drop or rewrite the core split sections and must write the right slot's `saveBlock`.
- **Synchronous durable commit.** Provide a `CommitSnapshotSync(fileNum)` that runs on the caller thread under `saveMtx` (the existing `threaded=false` path), builds the snapshot, verifies it (re-parse + identity check), writes via the durable path, and returns success **only after** the file and directory sync steps complete, so a later task can "save before broadcast" (D-034). Metadata for the slot is derived from the same snapshot, not from live `gSaveContext` on a worker thread. Existing asynchronous saves are unchanged in when they happen; the 30-second batching for noncritical changes is a later task.

### C. Conservative legacy migration
- Developer-only setting, default OFF, runtime-checked (location/name settled in checkpoint 1). While OFF, legacy load and save are unchanged. Already-split slots keep loading and saving as split regardless of the setting.
- When ON, at a successful full-save boundary of a supported (`fileType == 0`) legacy slot: create and verify `file<N>.pre-split.bak` (safe-write + re-parse; never overwrite an existing one), split the snapshot, recombine and compare to the serialized legacy image, then commit atomically. On any failure keep the legacy file and continue in legacy mode.
- **New/empty slots** are created exactly as today (legacy) and are migrated at their first full save only when the setting is ON. Splitting at creation is out of scope. Speedrun and rando slots are never migrated. Boss Rush has no slot file.
- Generated at migration: random 128-bit `campaign.id`, random 128-bit `playerId`, `revision = 0`, `skulltulaMode = individual` (D-027), `gsConsumed` empty (shared-mode seeding is D-029 and only if the group chose shared).

### D. Startup slot metadata
- Refactor the metadata extraction into a pure function over `(base block, sohStats block, fileType)` that both legacy and split paths call, so the split path is identical by construction (for split files the base block is the in-memory recombined one). Test **every** field in the section 2 read set, including the derived quest and `requiresOriginal` / `requiresMasterQuest`, legacy versus split, on the two supplied saves (copies only) and on sanitized fixtures.
- A valid split save stays visible and selectable. An unsupported version is reported as incompatible (distinct message, never "corruption"), left untouched, not renamed.

### E. Backup, recovery, durability, sidecars
- Sidecars of `file<N>.sav` are: `.temp` (existing suffix), `.prev`, `.pre-split.bak`. The existing user-visible quarantine files `file<N>-<unix-time>.bak` are separate evidence files and are left alone by erase.
- Recovery chain current -> `.prev` -> `.pre-split.bak` applies only to demonstrably corrupt or truncated files (parse failure, failed in-file checks). Sidecars are never consulted when the main file is absent, and a stale `.temp` is never promoted.
- Verify the backup contents before relying on it and the serialized output before rename. A `.prev` rotation failure must not destroy the current file.
- **Proposed durability APIs (to be verified on device before any claim):**
  - Linux: `fsync(file)` before rename (as today), `fsync(parent directory)` after.
  - macOS, iOS, iPadOS: `fcntl(F_FULLFSYNC)` on the file, falling back to `fsync` where it is unsupported; `fsync` on the parent directory after rename.
  - Windows: `_commit` (as today); replace with `MoveFileExW(MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)` instead of `std::filesystem::rename`; no directory flush is available through the normal API, documented as a limitation.
  - Switch / Wii U: out of scope (D-006); existing path unchanged and migration disabled there.
- Document per-platform behavior and limits accurately; no absolute power-loss guarantee. P8's Python model is not evidence for any of this.

### F. Copy and erase (new)
- **Erase** (`DeleteZeldaFile`): take `saveMtx` and wait for in-flight saves first (the current code does neither, so a detached save could recreate an erased file); remove `.temp`, `.prev`, `.pre-split.bak`, then the main file; leave `file<N>-<ts>.bak` quarantine files. Startup removes orphan sidecars that have no main file.
- **Copy** of a legacy slot: unchanged behavior, plus removal of the target's sidecars. Copy of a **split** slot: read only the source main file, parse and validate it, **regenerate `player.playerId`**, **retain `campaign.id`** (the copy is a fork; see A2), keep `world`, `local` and all other sections, and write the target through the verified atomic path rather than a raw `copy_file`. No source sidecar is copied, including the source's one-time `.pre-split.bak`. The target's old file and sidecars are replaced only after the new file is committed (the current delete-first order can lose the target if the copy fails).
- `fileMetaInfo[to]` copy semantics are unchanged; `playerId` is not part of it.

### G. Tests and builds
- Lightest mechanism: assert-based host test executables with no new framework, unless the preflight finds an existing test harness. The nlohmann JSON header already used by SaveManager is the only dependency.
- **Builds Claude may run (proposed): host-only Linux x86_64 test executables** (standalone, no game build, ROM, assets, libultraship or HarkinianPad), plus a syntax/compile check of touched translation units only if a toolchain is available. Full-game, macOS, Windows, iOS/iPadOS and CI builds are the owner's call and need separate approval (D-008: no paid services; no ARM64 runner dependence). Record exact source SHA, compiler and flags, result, and what the build does and does not verify.
- Tests: golden-vector parity with Python; split/recombine identity (P2/P3); U/T preservation; world/player isolation; sibling and partial-save preservation; **`fileType` gate** (speedrun/rando refused, quest never inferred from `isMasterQuest` alone); full metadata equivalence; migration backup handling; version refusal with no fallback and no rename; corruption-only recovery; **copy** (new `playerId`, same `campaign.id`, no sidecar copied) and **erase** (all sidecars removed, quarantine files kept, orphan cleanup); concurrent save-versus-erase; injected write failures (temp write, flush, backup creation, rename, directory sync).
- Run the two supplied saves through the C++ path using local copies. Add MQ and mid/late-game samples when available; report missing coverage honestly.

### H. Data hygiene
- **Real saves stay local.** They are never committed to the planning repo or to Shipwright and never uploaded. Only **sanitized** fixtures and golden vectors may enter GitHub.
- Sanitizer (planning repo tool, checkpoint 2): replaces `playerName`, timestamps and statistics that identify a session with fixed values while keeping structure and the flag words the tests need; deterministic output. The owner reviews the first sanitized fixture before anything is committed; a test scans committed fixtures for the real files' distinctive values (name bytes, `fileCreatedAt`, `firstInput`) and fails if any appear.
- `git ls-files` currently shows no `.sav` / `.bak` files in the planning repo.

## 6. Preflight audits (checkpoint 1; read-only on the pin)

1. **Exact metadata read set.** Re-verify the section 2 list against the complete `StartupCheckAndInitMeta` and live `InitMeta`, and find every consumer of `fileMetaInfo` (file-select UI, copy, hooks).
2. **All `base` consumers.** Full-tree search for `sections["base"]`, `SECTION_ID_BASE`, `"base"` loaders, Anchor, save editor, trackers and any external readers. So far only the startup scan reads it in `SaveManager.cpp`.
3. **Partial-save and thread safety.** Every `SaveSection` caller with a non-base ID; `saveBlock` lifetime and slot association; `saveMtx` coverage (held by load, startup scan and save; **not** by copy/erase); thread-pool task lifetime; `InitMeta`/hook calls on the worker thread; behavior if a detached save finishes after an erase.
4. **Mask-table verification (read-only against the pin).** Confirm: Forest Temple scene index 3 (`swch` bit 0x1B = T); `eventChkInf` 0xAA, 0xA9, 0xAC versus the RFC "entered area 0xA0–0xBA" U range; trial bits 0xAD and 0xBB–0xBF (RFC: U); `questItems` bit 23 and 24–27 (left U); the top-level names inferred for fields absent from the sample saves (`defenseHearts`, `healthAccumulator`, `magicCapacity`, `respawn`, `rupeeAccumulator`); all hex bit numbers copied from the RFC/Audit. Findings go to the owner; corrections are made in the planning repo (data + Python tests) only.
5. **New-slot creation and empty slots.** Trace `InitFile`/file creation, first-save timing, and how an empty slot is represented.
6. **Section and loader behavior.** Which sections are registered/saved with base (`speedrun` only when `IS_SPEEDRUN`, `randomizer` only when `IS_RANDO`), release-build effect of `assert(false)` on unknown section versions, and Anchor's use of `SaveManager`.
7. **Platform sync APIs.** Confirm `F_FULLFSYNC` availability and behavior under the iOS/iPadOS sandbox and `MoveFileExW` write-through semantics; no claims until verified on device.

## 7. Checkpoint order

1. **Preflight and design (read-only):** run the section 6 audits, settle the migration-setting location, test harness, and any amendment wording; deliver an audit report to the planning repo. **No source edits.** Stop for the owner.
2. **Planning-repo Python work:** RFC-layout mapper, exact-metadata P9, sanitizer, golden vectors, mask header generator, speedrun/rando vectors, and any owner-approved mask corrections. Tests pass; no Shipwright edits.
3. **Pure C++ codec:** on the feature branch; host tests against the golden vectors; SaveManager not wired.
4. **Read path and metadata:** classification, version-before-catch ordering, staged application, split-aware startup scan. Test before enabling writes.
5. **Write path, migration, copy/erase:** paired snapshots, synchronous commit, gated migration, backup verification, sibling and partial-save preservation, copy and erase rules.
6. **Durability and failure tests:** `.prev`, corruption-only recovery, platform sync, injected failures.
7. **Owner review gate:** exact diff, tests, platform results and remaining limitations. Do not enable migration by default; no Anchor or gameplay work.

**Feature-branch workflow.** Work on a new branch cut from the pin (proposed `task-004-split-save`), never directly on `anchor-ios-networking`; no merge or pull request without owner approval. Pushing to `PCMan369/Shipwright` needs the repository attached with push access, which is requested only after approval.

## 8. Explicit non-goals

- No Anchor packet, protocol, relay, server, `HookHandlers`, or network synchronization changes.
- No gameplay hooks, pickup/claim behavior, small-key logic, songs, boss/enemy sync, age/time-travel runtime, or shared clock runtime.
- No world replacement or session-join flow, no campaign authority or handoff logic, no 30-second batching scheduler.
- No Randomizer or speedrun co-op, no new ownership classifications, no `maskVersion` change.
- No HarkinianPad or libultraship changes. No release-default enablement.

## 9. Owner approval checklist

Each row is an unresolved choice. "Default" is the recommendation; approve it or state a different choice.

| # | Decision | Recommended default |
|---|---|---|
| 1 | Implementation scope and checkpoint sequence (sections 5 and 7) | Approve as written; implementation starts only after checkpoint 1 and 2 results are reviewed |
| 2 | Codec approach | JSON-level over existing `SaveBase` output and v1–v4 loaders (4.1) |
| 3 | RFC amendments A1 (blocking), A3, A4; A2 deferred | Approve A1, A3, A4 now; record A2 for the world-replacement task |
| 4 | Supported file types | `fileType == 0` (or absent) only; speedrun/rando refused and left legacy; new slots created legacy and migrated at first full save when the setting is ON |
| 5 | Migration setting | Developer-only, default OFF, runtime-checked; already-split slots always supported |
| 6 | Copy/erase behavior (5.F) | As written: new `playerId`, retained `campaign.id`, no sidecars copied, erase removes `.temp`/`.prev`/`.pre-split.bak`, quarantine `.bak` kept, locking added |
| 7 | Existing quarantine rename for a corrupt split file | Keep, but only after `.prev` and `.pre-split.bak` fail; never for version or validation failures |
| 8 | Durability APIs (5.E) | As proposed; claims only after on-device verification |
| 9 | Synchronous durable-commit primitive in this task | Yes (5.B); scheduling/batching is a later task |
| 10 | Mask-table corrections found in audit 4 | Claude may correct v1 in the planning repo with owner notification until any family save is migrated; v1 is immutable afterward |
| 11 | Builds and tests Claude may run | Host-only Linux x86_64 test executables; no full-game, macOS, Windows, iOS/iPadOS or CI builds without separate approval |
| 12 | Branch workflow | `task-004-split-save` cut from the pin; no merge/PR without approval; push access requested only after approval |
| 13 | Fixtures and real saves | Real saves local only; sanitized fixtures and golden vectors only; owner reviews the first sanitized fixture |
| 14 | Test mechanism | Assert-based host executables; no new framework unless the preflight finds an existing harness |
| 15 | `createdAt` units | Milliseconds (A3) |

Until approval is recorded, Shipwright remains read-only.
