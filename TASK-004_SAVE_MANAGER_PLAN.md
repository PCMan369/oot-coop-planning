# TASK-004 — SaveManager split-save integration

**Status: PLAN APPROVED (D-036, 2026-12-01), revision 4. Checkpoint 4 Steps 1–6 are ACCEPTED under D-042/D-043/D-045/D-047/D-049/D-051 (2026-12-04/05) at Shipwright `task-004-split-save` head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. Step 5 was authorized under D-048 and accepted under D-049. Step 6 was authorized under D-050 and source-reviewed/accepted under D-051, including per-slot split-format protection, the two mutex-scope corrections, and deletion status cleanup. Steps 2–6 game-side code remain uncompiled, unlinked and unrun; reported g++ host tests cover only `save_codec`. Checkpoint 4 Step 7, Checkpoint 5, all full-game/platform builds, merge and PR remain unauthorized pending separate owner approval.

**Planning base:** planning repo `main` at `655060d` (plan revision 2); TASK-003 code at `43bb73b` (speedrun/rando refusal by `fileType`). Checkpoint 1 findings: `TASK-004_CHECKPOINT1_AUDIT.md`. A1 proposal: `RFC-001_AMENDMENT_PROPOSAL_A1.md`.

**Target source:** `PCMan369/Shipwright`, branch `anchor-ios-networking`, exact commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only; this revision read it at exactly that commit). Do not substitute another branch or commit. HarkinianPad and libultraship remain untouched.

**This revision (4)** records the owner's 2026-12-01 approvals (DECISIONS.md D-036), the applied RFC-001 amendments A1, A3, A4, A5 (A2 deferred), and tightens the plan for F4 (immutable save requests), synchronous-commit ordering and F2 (failed load must not leave a playable partial `gSaveContext`). Checkpoint 2 results will be recorded in `CURRENT_TASK.md` and `tools/README.md`. Earlier revisions: rev 3 added the Checkpoint 1 audit (`TASK-004_CHECKPOINT1_AUDIT.md`); rev 2 incorporated the plan review.

**Owner decisions:** all 18 rows of section 9 are approved as recommended (D-036), with these refinements: A1 `index` uses canonical lexicographically sorted section-key order; A5 refuses `base` beside `world`/`player` and leaves the file untouched; F4, synchronous-commit ordering and F2 are tightened in 5.B; platform durability verification stays outstanding and **no durability claim is made**.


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

### 4.3 RFC-001 amendments (approved and applied in D-036; see RFC-001 Amendment log)

- **A1 — APPLIED.** `player.baseSection { index, meta }`: `index` = position of `base` in the canonical lexicographically sorted section-key order (UTF-8 byte order; the container always writes sections sorted); `meta` = every key of the original base section except `data`, verbatim. Recombine requires `index` to equal the number of other non-split section keys sorting before `base`, else damaged; a `meta.version` without a registered loader is incompatible.
- **A2 — DEFERRED** (world-replacement task). Copying a slot keeps `campaign.id` but gives the copy a new `playerId`, so two files can share `campaign.id` and `revision` with diverging worlds; the RFC s5.5 "revision <= current is a no-op" rule needs a fork/digest rule later. TASK-004 only preserves `campaign.id` on copy.
- **A3 — APPLIED.** `campaign.createdAt` is Unix milliseconds; migration uses `sohStats.fileCreatedAt` if a positive integer, else migration time (ms).
- **A5 — APPLIED.** A file containing `base` together with `world` and/or `player` is refused as inconsistent and left untouched (no `.bak` rename, no `.prev` fallback, no overwrite). Reason: audit finding F1.
- **A4 — APPLIED.** `playerId` is a random 128-bit id (32 lowercase hex) per save file, generated at migration and regenerated on copy.

## 5. Proposed implementation scope

### A. C++ ownership codec
- Port the Python split/recombine and validation (overlap, malformed trees, version and `maskVersion` mismatch, inconsistent sections) to a pure, framework-light C++ unit with no `gSaveContext` dependency.
- Mask table v1 comes from a **generated header** (4.2). `claim_list_v1` has only flag entries already present in the table, so C++ v1 reads no scene claims; an unknown claim-list or mask version is refused. No new classifications, no `maskVersion` change.
- Preserve U/T data and unknown JSON fields exactly. Never mutate inputs.

### B. Format-aware read/write
- A pure `ClassifySlotFile(json)` returns Legacy / Split / Damaged (exactly one of world/player) / Incompatible (valid JSON, unsupported or mismatched versions) / Unsupported (non-vanilla `fileType`), so the decision can be tested on the host.
- **Supported file type: top-level `fileType == 0` (or absent, as the pinned loader treats it) only.** Rando, speedrun and every other `fileType` are never split and keep today's behavior; `isMasterQuest` alone never classifies a file (speedrun-master also sets it). Quest for the campaign is `mq` iff `isMasterQuest == true` on a supported file, else `vanilla`.
- Never load legacy `base` and split sections together. `base` beside `world`/`player` is inconsistent (RFC-001 s4, A5): refuse and leave the file untouched. It is never ignored, never quarantine-renamed, and there is no `.prev` fallback. A write of a split slot removes `base` from `saveBlock` so both cannot coexist on disk.
- **Version and validation failures happen before the existing `LoadFile` try/catch** so the catch-all rename-to-`.bak` cannot fire for them (file untouched, "requires a compatible build, or explicit recovery"). A demonstrably corrupt split file follows the recovery chain (E); only if it is exhausted may the existing quarantine rename apply (decision 7).
- Save world and player together in one atomic snapshot; preserve every sibling section (`sohStats`, trackers, `speedrun`, others) byte-for-byte; a partial save (stats, trackers) must not drop or rewrite the core split sections and must write the right slot's `saveBlock`.
- **Synchronous durable commit.** Provide a `CommitSnapshotSync(fileNum)` that runs on the caller thread under `saveMtx` (the existing `threaded=false` path), builds the snapshot, verifies it (re-parse + identity check), writes via the durable path, and returns success **only after** the file and directory sync steps complete, so a later task can "save before broadcast" (D-034). Metadata for the slot is derived from the same snapshot, not from live `gSaveContext` on a worker thread. Existing asynchronous saves are unchanged in when they happen; the 30-second batching for noncritical changes is a later task.
- **Immutable save requests (F4, approved).** Every save is an immutable request built on the **caller** thread and handed to the worker: a copy of `SaveContext`, the `fileType` derived from that copy's quest, the slot number and section ID, a **metadata-input struct** holding everything `InitMeta`/the startup-scan read set needs (including the randomizer-inf lookups and quest), a per-slot generation number and a global sequence number. Workers must not read `gSaveContext`, `IS_RANDO`/`IS_SPEEDRUN` or any other live game state for these. Slot metadata after a save comes from the request, not from a live `InitMeta`. (Hooks that currently run on the worker, such as `OnSaveFile`, are an open item for checkpoint 3 design: fire from the request data or marshal to the game thread.)
- **Ordering of synchronous commits against queued asynchronous saves.** The existing pool has one worker, so asynchronous saves run in FIFO order. `CommitSnapshotSync(fileNum)` first **drains** every queued and in-flight request (the existing `ThreadPoolWait`), then takes `saveMtx`, then writes its snapshot, so no older request can run after it. Defense in depth: each slot records the highest committed sequence number; a request with a lower sequence for that slot is discarded, never written. Requests enqueued after the commit started get higher sequence numbers and a fresh snapshot. Erase and copy use the same drain-and-lock and bump the slot generation, so a request queued for the erased generation is dropped instead of recreating the file. Rules: never call the synchronous commit from the worker thread or while holding `saveMtx` (deadlock); it returns success only after the durable-write steps complete; on failure it writes nothing and reports the error.
- **Failed load must not be playable (F2, approved).** Load runs in stages: classify (legacy/split/inconsistent/incompatible/damaged/unsupported), validate and recombine in memory, then run the existing base loaders. Before `InitFile(false)`, snapshot the current `gSaveContext`; if snapshot creation, `InitFile`, or a section loader fails, restore the pre-`InitFile` state, mark the slot not loaded, and return a non-OK `SaveLoadStatus`. Callers must refuse to start the game on any non-OK status. `InitMeta` and `OnLoadFile` hooks run only after successful staged loading; post-load exceptions are logged and must not rename a good save. **Current Step 3 read-path policy (D-045): no refusal/failure path quarantines or renames any file.** This includes validation/classification refusals, parse failures, and staged-loader failures for both Legacy and Split files. Parse-damaged files remain untouched because their original form cannot be reliably identified. Loader failures never quarantine a validated file. The `.prev` / `.pre-split.bak` recovery chain and any quarantine after an exhausted recovery chain are deferred to Checkpoint 6; no recovery chain is implemented by Step 3. A known residual is that non-`gSaveContext` globals reset before loading are not restored if staged loading fails.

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

## 6. Checkpoint 1 results (read-only audit of the pin, 2026-11-30)

Full evidence and line references: `TASK-004_CHECKPOINT1_AUDIT.md`. Summary:

| Audit | Result |
|---|---|
| 1. Exact `InitMeta` read set | Done. Startup scan reads top-level `version`/`fileType`, `base` fields (deaths, name, health, healthCapacity, questItems, items, equipment, upgrades, gsTokens, defenseHearts, magic flags, rupees, `filenameLanguage`, `isMasterQuest`) and `sohStats.buildVersion*`. The list in section 2 stands. Python P9 must be extended to the full list (checkpoint 2). |
| 2. All `base` consumers | Done. Only three production users: startup scan, `LoadFile`, `SaveFileThreaded`, plus the v0 conversion writer. Anchor never touches saves; no external save tooling in the pin. |
| 3. Partial saves and thread safety | Done. Findings F3/F4: one global `saveBlock` not keyed by slot and not reset on creation/erase; worker thread reads live `gSaveContext`. Partial saves are reachable in vanilla (item tracker notes). Single-worker pool; copy/erase take no lock. |
| 4. Mask-table verification | Done. Forest Temple scene 3 and Water Temple scene 5 **verified**; `swch` 0x1B transient confirmed; 0xA9/0xAC/0xAA names confirmed; trial bits stay U (set-then-cleared in `z_demo.c`, open item O-1); five table entries name keys `SaveBase` v4 never writes (harmless, documentation fix). No real classification changes. |
| 5. New-slot creation | Done. Creation does `InitFile` then a full threaded save then a wait; `saveBlock` is not reset, so a previously loaded slot can leak into the new one (F3). |
| 6. Section and loader behavior | Done. Unknown top-level `version` loads defaults without quarantine (F5); unknown section versions are logged and skipped in release builds. |
| 7. Platform sync APIs | **Not done.** Needs on-device verification; no claims made. |
| `LoadFile` quarantine | Done. Any exception renames the file to `.bak`; version/validation checks must run before that `try`; a validated split file must not be quarantined if only a base loader fails (F2). |

**Open findings** (details and defaults in the audit, section 8): F1 old build opens a split file as a blank game and later writes `base` beside the split sections (high; mitigated by developer-only default-OFF migration, documented "no downgrade", and A5); F2 quarantine of a validated file; F3 stale/global `saveBlock`; F4 live-context reads on the worker; F5/F6 pre-existing behaviors (low); O-1 trial bits; O-2 individual overrides inside the RFC's U range.

**Plan corrections adopted by this revision (proposals until the owner approves the plan):**
- Reset `saveBlock` on new-file creation and after erase; never reuse a block across slots.
- Derive `fileType` and slot metadata from the save snapshot, not live `gSaveContext`, on the worker (the synchronous commit path does so by construction).
- A split write removes `base` and any partial save writes the split form; the split read path must never run the base loader on an unvalidated file.
- During Checkpoint 4 Step 3, do not quarantine any read-path refusal/failure: preserve parse failures (their Legacy/Split form is unknown), classification/validation refusals, and Legacy/Split loader failures. Any future quarantine is deferred until Checkpoint 6 implements and exhausts the approved recovery chain; validated loader failures are never quarantine candidates.
- Mask table: documentation corrections only (scene-index evidence, dead entries, override note); v1 stays immutable; no reclassification.

**Remaining preflight item:** platform sync APIs (audit 7), to be settled with on-device testing or owner-provided results.

## 7. Checkpoint order

1. **Preflight and design (read-only) — COMPLETE (2026-11-30), awaiting owner review:** the section 6 audits were run (platform sync APIs excluded) and the report is `TASK-004_CHECKPOINT1_AUDIT.md`. Still open for the owner: migration-setting location, test harness choice, amendment wording (A1 proposal written). **No source edits were made.** Stopped for the owner.
2. **Planning-repo Python work — COMPLETE (2026-12-01), awaiting owner review:** RFC-layout mapper with round-trip tests, exact-metadata P9, sanitizer, synthetic golden vectors (accepted and refusal, including speedrun/rando/preset/spoiler), generated mask header with staleness checks, A1/A5 enforcement. **Held for owner review (not committed):** the first sanitized real-derived fixture. No Shipwright edits. Details: `CURRENT_TASK.md`, `tools/README.md`, `tools/golden/README.md`.
3. **Pure C++ codec:** on the feature branch; host tests against the golden vectors; SaveManager not wired.
4. **Read path and metadata:** classification, version-before-catch ordering, staged application, split-aware startup scan. **Steps 1–4 accepted** under D-042/D-043/D-045/D-047 (2026-12-04); latest Shipwright head `98a7db007930f2fd8c03d6a0a9c7857960056e11`. Step 3 stages loading, propagates status through `SaveManager::LoadFile`, `Save_LoadFile` and `Sram_OpenSave`, and restores the pre-`InitFile` `gSaveContext` snapshot on failure. The Step 3 read path leaves all refusals/failures untouched, including parse failures and Legacy/Split loader failures. Step 4 checks all four `Sram_OpenSave()` callers in `z_file_choose.c` and `BetterSaveMenu.cpp`; file-select failures return to the main menu, while pause-menu failures remain on the choice prompt without success-only changes. Steps 2–4 game-side code remain uncompiled/unverified; the owner handles the full-game build and manual game-side verification. **Checkpoint 4 Step 5 is separately accepted under D-049 (authorized by D-048) for the new-game and copy-destination guards. Checkpoint 4 Step 6 was accepted under D-051 at Shipwright head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`, including per-slot split-form tracking, legacy-write refusal, mutex-protected classification/marker updates and copy/metadata transfer, and deletion marker/status reset. Step 7 remains unauthorized.**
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

## 9. Owner approval checklist — APPROVED 2026-12-01 (D-036)

All 18 rows are approved as recommended (D-036). Refinements: A1 `index` uses canonical lexicographically sorted section-key order; A5 refuses `base` beside `world`/`player`; F4, synchronous-commit ordering and F2 are tightened in 5.B; row 18 (platform durability verification) stays **outstanding** and no durability claim is made.

| # | Decision | Approved (D-036) |
|---|---|---|
| 1 | Implementation scope and checkpoint sequence (sections 5 and 7) | Approve as written; implementation starts only after checkpoint 1 and 2 results are reviewed |
| 2 | Codec approach | JSON-level over existing `SaveBase` output and v1–v4 loaders (4.1) |
| 3 | RFC amendments | **Approved and applied:** A1 (`player.baseSection { index, meta }`, canonical sorted-key index), A3, A4, A5. A2 deferred to the world-replacement task |
| 4 | Supported file types | `fileType == 0` (or absent) only; speedrun/rando refused and left legacy; new slots created legacy and migrated at first full save when the setting is ON |
| 5 | Migration setting | Developer-only, default OFF, runtime-checked; already-split slots always supported |
| 6 | Copy/erase behavior (5.F) | As written: new `playerId`, retained `campaign.id`, no sidecars copied, erase removes `.temp`/`.prev`/`.pre-split.bak`, quarantine `.bak` kept, locking added |
| 7 | Existing quarantine rename (audit F2) | Quarantine only after parse/in-file-validation failure and an exhausted recovery chain (current, `.prev`, `.pre-split.bak`); never for version/validation refusal; never for a validated file whose base loader fails (keep the file, distinct error) |
| 8 | Durability APIs (5.E) | As proposed; claims only after on-device verification |
| 9 | Synchronous durable-commit primitive in this task | Yes (5.B); scheduling/batching is a later task |
| 10 | Mask-table corrections (audit 4) | Documentation-only corrections in the planning repo (scene-index evidence, five dead entries, override note); no reclassification; v1 stays immutable. Trial bits stay U (O-1). Confirm 0xAA (W) and 0xA9/0xAC (P) override the RFC's U range (O-2) |
| 11 | Builds and tests Claude may run | Host-only Linux x86_64 test executables; no full-game, macOS, Windows, iOS/iPadOS or CI builds without separate approval |
| 12 | Branch workflow | `task-004-split-save` cut from the pin; no merge/PR without approval; push access requested only after approval |
| 13 | Fixtures and real saves | Real saves local only; sanitized fixtures and golden vectors only; owner reviews the first sanitized fixture |
| 14 | Test mechanism | Assert-based host executables; no new framework unless the preflight finds an existing harness |
| 15 | `createdAt` units | Milliseconds (A3) |
| 16 | Old-build downgrade hazard (F1) | Accept as a documented limitation: migration developer-only and default OFF, `.pre-split.bak` as recovery, "no downgrade" rule, plus A5 (refuse `base` beside split sections) |
| 17 | Stale global `saveBlock` and worker-thread live reads (F3, F4) | Reset the block on create/erase; derive `fileType` and metadata from the snapshot; in scope of the split work |
| 18 | Remaining preflight: platform sync APIs (audit 7) | Approved as outstanding: verify on device (owner-provided results) before any durability claim; **no claim is made**; not blocking checkpoint 2 |

**Checkpoint 3 (D-037) ACCEPTED by the owner (D-038, 2026-12-03): implemented on `task-004-split-save`, head `e70479294e58a316c932003ba4df77c6b09c3596` (base `ad4168a4e46be941e51965c6b9ad7ad891310030`), codec in top-level `save_codec/`. Checkpoint 4 Steps 1–5 are accepted under D-042/D-043/D-045/D-047/D-049 (2026-12-04; latest Shipwright head `5c39f2cd04acd3300b60974112d7b03a9460223e`); Steps 2–5 game-side changes remain uncompiled/unlinked/unrun; Step 4 caller integration was authorized under D-046 and accepted under D-047; Step 5 new-game/copy-destination guards were authorized under D-048 and accepted under D-049; Steps 6–7 remain unauthorized; the plan `TASK-004_CHECKPOINT4_PLAN.md` has decisions D1–D7 approved (D-040, amended by D-041); D-039's multi-participant merge is out of its scope:** pure C++ ownership codec on feature branch `task-004-split-save` (cut from the pin), host-only Linux x86_64 tests against the 57 golden vectors. Step 2 SaveManager status/classification/startup-metadata integration and Step 3 staged-load/status propagation have been accepted by source review, but neither has been compiled, linked or run in the game. Step 3's read path does not quarantine parse failures or loader failures for Legacy or Split files. Step 4 caller integration checks all four `Sram_OpenSave()` callers in `z_file_choose.c` and `BetterSaveMenu.cpp` and is source-review accepted, but remains uncompiled/unrun. Step 5 is source-review accepted but uncompiled/unrun: it blocks new-game creation for invalid slots with non-OK `slotStatus` in `z_file_choose.c` and blocks copy-destination selection for those slots in `z_file_copy_erase.c`. Unloadable slots still look empty because status UI was out of scope. Step 6 was accepted under D-051 at Shipwright head `73821d01f81bb0f603f3c8d3155e0d47ff295c02` for per-slot split-form tracking and central legacy-write refusal in `SaveManager.h/.cpp`, including mutex coverage for classification and copy/metadata transfer plus deletion marker/status reset. Step 7 and later write, migration, broader copy/erase and durability work remain unauthorized until separately approved; the planning repo's pinned-source audit stays read-only against the pin.
