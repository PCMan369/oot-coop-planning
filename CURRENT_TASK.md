# Current Task — Cross-Account Work Checkpoint

This file is the live status board for whichever AI-assisted task is currently active. It is the durable handoff point between Claude accounts. Update it as work progresses; do not rely on chat history.

## Active task

- **Task ID:** TASK-001
- **Title:** Audit Shipwright persistent save architecture for WorldState / PlayerState separation
- **Status:** COMPLETE
- **Assigned AI:** Claude account A or B (either may continue)
- **Task type:** Source investigation and report only
- **Last checkpoint:** 2026-11-28 01:40 UTC — checkpoint 4, final (see Checkpoint log). Task complete; no further action required for TASK-001.
- **Next recommended task:** TASK-002 — schema and ownership-mask design RFC with a read-only round-trip prover (see the end of the report). Not started.
- **Task report:** [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md)

## Fixed source references

- **Shipwright repository:** https://github.com/PCMan369/Shipwright
- **Branch:** `anchor-ios-networking`
- **Required commit:** `ad4168a4e46be941e51965c6b9ad7ad891310030`
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning (main)
- **Related repository audit:** [REPO_MAP.md](REPO_MAP.md)
- Re-check the pinned commit before starting; do not silently substitute another branch or commit.

## Task objective

Trace the persistent save/load pipeline and classify every relevant persisted field as:

1. Shared campaign WorldState.
2. Individual PlayerState.
3. Transient/runtime or device-specific state.
4. Mixed/uncertain state needing bit-level or special handling.

Trace the existing Anchor serialization and synchronization paths, then recommend a safe boundary for independent WorldState and PlayerState serialization. Include save migration, atomic persistence, backup, and recovery implications.

## Allowed changes

- The Shipwright, libultraship, HarkinianPad, and Anchor source repositories are **read-only** for this task.
- Claude may create/update only these planning-repository files for this task:
  - `CURRENT_TASK.md`
  - `SAVE_SYSTEM_AUDIT.md`
- Do not implement code, modify source files, change branches, change source pins, build binaries, or change any game saves.
- The report and checkpoint may include source paths, symbols, commit refs, and line references.

## Progress checklist

- [x] Confirm required Shipwright branch and commit. (head of `anchor-ios-networking` == `ad4168a4…`, 2026-11-27)
- [x] Trace SaveContext / Inventory / ShipSaveContextData definitions. (z64save.h)
- [x] Trace local save creation, load, and persistence calls. (`Save_*` bridge and call sites, `Init`, `LoadFile`, `SaveFile`, `LoadBaseVersion4`, copy/delete. Minor residuals, non-blocking: condition guarding `z_play.c` L2196 save; `InitMeta` L772 internals.)
- [x] Trace SaveManager and platform storage abstractions. (`WriteFileSafely`, `GetFileName`, section registry and all section owners, `LoadData` semantics, legacy `Ctx_*` path found unused. Minor residual: `Enhancements/savestates.cpp` not inspected.)
- [x] Trace Anchor JSON serialization/deserialization. (JsonConversions.hpp)
- [x] Trace Anchor team-state request/update and item/dungeon/flag packets. (UpdateTeamState, RequestTeamState, UpdateDungeonItems, HookHandlers, GiveItem, SetFlag, UnsetFlag, SetCheckStatus, UpdateBeansCount, EntranceDiscovered, version check; `Network.cpp`, `PlayerUpdate`, `DummyPlayer`, UI deliberately not inspected)
- [x] Build the field-by-field ownership table. (report §2.1 field matrix, §2.2 bit groups, §2.3 new required state; applied to D-001…D-023)
- [x] Identify mixed fields, bit-level state, and migration hazards. (§2.2, §5; unnamed/unclassified bits listed with a default-pending-audit rule)
- [x] Recommend the smallest safe independent serialization boundary. (§4: one file, two SaveManager sections, ownership-mask serializers shared by disk and wire)
- [x] Document atomic-write, checkpoint, backup, and recovery considerations. (§6)
- [x] Review report for unsupported assumptions and missing references. (unverified claims labeled **[U]**; one wrong line reference fixed; Anchor refs spot-checked against the pinned source)

## Checkpoint log

Add dated entries below at meaningful milestones. For each entry, say which source areas were inspected, what was established, what remains uncertain, and the next exact step.

### 2026-11-27 20:41 UTC — checkpoint 1
- Claude account/session label: Claude Code session (cloud), account unspecified by owner
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (verified: shallow clone of `anchor-ios-networking` has this HEAD)
- Areas inspected: `soh/include/z64save.h` (structs), `soh/src/code/z_ss_sram.c`, `soh/src/code/z_sram.c` (grep of Save_/Sram_ symbols only), `soh/soh/SaveManager.cpp` (WriteFileSafely, GetFileName, ctor, SaveFileThreaded, SaveSection, SaveFile, SaveGlobal, LoadFile, SaveBase), `soh/soh/Network/Anchor/JsonConversions.hpp`, `Packets/UpdateTeamState.cpp`, `Packets/RequestTeamState.cpp`, `Packets/UpdateDungeonItems.cpp`.
- Verified findings (details and line numbers in SAVE_SYSTEM_AUDIT.md): one JSON file per slot with named versioned sections and a single `base` section holding both personal and world data; atomic temp+fsync+rename write exists but no last-good backup; failed load renames file to `.bak` with no restore; saves are snapshot-copied and serialized on a 1-thread pool; Anchor `UPDATE_TEAM_STATE` receiver assigns the sender's whole `Inventory` and overwrites health/magic capacity, sword health, `bgsFlag`, `ship.quest`; OR-merges event/item/inf tables and gsFlags; Anchor `UPDATE_DUNGEON_ITEMS` overwrites dungeon item byte and key count last-writer-wins; Anchor JSON requires every key (`j.at`) and has no schema version.
- Open questions / blockers: see report §9. `OnSaveFile` → `UPDATE_TEAM_STATE` link is from REPO_MAP.md, not yet verified in HookHandlers.cpp. Release-build behavior of `assert(false)` in LoadFile is unverified.
- Progress checklist updated: items 1, 2, 5 complete; items 3, 4, 6 partial (notes on each line above).
- Report sections updated: header, executive summary (preliminary), §1 (partial), §2, §3 (preliminary matrix), §4 (partial), §5 (partial), §6 (hypothesis only), §7 and §8 (partial), §9 (draft), §10.
- Exact next action: (a) read `soh/soh/Network/Anchor/HookHandlers.cpp` — find the `OnSaveFile`, `OnLoadFile`, item-get, flag, dungeon-key hooks and confirm what triggers UPDATE_TEAM_STATE / UPDATE_DUNGEON_ITEMS; (b) read `Packets/GiveItem.cpp`, `SetFlag.cpp`, `UnsetFlag.cpp`, `SetCheckStatus.cpp`, `UpdateBeansCount.cpp`, `EntranceDiscovered.cpp` and `Anchor.cpp` (handshake/version); (c) read `SaveManager.cpp` `LoadBaseVersion4` (L2072–2247), `Init` (L551), `InitMeta` (L772), `AddSaveFunction` (L1461), `CopyZeldaFile`/`DeleteZeldaFile` (L2489–2510); (d) find `Save_SaveFile`/`Save_LoadFile`/`Save_InitFile` definitions and their callers; (e) then complete the ownership table (bit-level for eventChkInf/itemGetInf/infTable/questItems/dungeonItems), §6, §7, §8, §9.
- Any source files changed: NO (must remain NO)

### 2026-11-27 20:44 UTC — checkpoint 2
- Claude account/session label: same Claude Code session as checkpoint 1
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (unchanged; local clone at that HEAD)
- Areas inspected: all of `soh/soh/Network/Anchor/HookHandlers.cpp` (hook→packet map and actor-reaction hooks), `Packets/GiveItem.cpp`, `SetFlag.cpp`, `UnsetFlag.cpp`, `UpdateBeansCount.cpp`, `SetCheckStatus.cpp`, `EntranceDiscovered.cpp`, `Anchor.cpp` (version check L94–109, `IsSaveLoaded` L231–249), `Anchor.h` L116; `SaveManager.cpp` `AddLoadFunction`/`AddSaveFunction`/`GetSaveSectionID` (L1447–1498), `LoadBaseVersion4` (L2072–2246), `CopyZeldaFile`/`DeleteZeldaFile` (L2489–2509).
- Verified findings (details and line numbers in SAVE_SYSTEM_AUDIT.md §1, §4, §5, §6, §7, §8): `OnSaveFile` sends `UPDATE_TEAM_STATE` only for `sectionID == 0`; every load while connected sends `REQUEST_TEAM_STATE` and applies any teammate's full snapshot; `GIVE_ITEM` runs `Item_Give` on all teammates and adds heart containers/pieces to the receiver's `healthCapacity`/`health`; consumed pickups and unlocked doors already propagate as scene `collect`/`chest`/`swch` flags (SET_FLAG + actor hooks), so the D-004 gap is the overwritten key count, not the claim/door; beans are shared team ammo today (conflicts with D-001 wording); snapshot and event paths use different collapse-timer exclusion bits (0x17 vs 0x36); version mismatch is a silent packet drop on commit-hash compare, no protocol/schema version; `AddSaveFunction` supports extra named sections written with base (`saveWithBase`), so `world`/`player` as sections is feasible; `CopyZeldaFile` is delete-then-copy (not atomic).
- Open questions / blockers: report §9 items 1–9. `LoadData` missing-key semantics not yet read. Where the `sohStats`/`entrances`/`scenes`/`trackerData` sections are registered not yet found. `Save_*` C wrappers and callers not yet found. No GitHub write problems: checkpoint 1 pushed as `abf9469`.
- Progress checklist updated: item 6 complete. Items 3 and 4 remain partial.
- Report sections updated: header, §1, §4 (complete for Anchor), §5, §6 (evidence for hypothesis), §7, §8, §9, §10.
- Exact next action: (a) read `LoadData`/`SaveData` templates and `InitMeta`/`StartupCheckAndInitMeta`/`Init` (`SaveManager.h`, `SaveManager.cpp` L551–825); (b) grep `AddSaveFunction(` across `soh/` to find the stats/entrances/scenes/trackerData section owners and read them; (c) find `Save_SaveFile`/`Save_LoadFile`/`Save_InitFile`/`Save_Init` definitions and callers (grep `soh/src` and `soh/soh`) and `Ctx_WriteSaveFile`/`Ctx_ReadSaveFile` callers; (d) bit-level audit of `eventChkInf`, `itemGetInf`, `infTable`, `inventory.questItems`, `inventory.dungeonItems` using the `EVENTCHKINF_*`, `ITEMGETINF_*`, `INFTABLE_*`, `QUEST_*`, `DUNGEON_*` definitions (grep `soh/include/`) and the `FLAG_*` types used by SET_FLAG; (e) finish §3 matrix with rows for stats/entrances/scenes/tracker sections, then §6 recommendation, §7, §8, executive summary; (f) final review pass for unsupported assumptions, mark COMPLETE.
- Any source files changed: NO (must remain NO)

### 2026-11-27 20:47 UTC — checkpoint 3 (PAUSED — HANDOFF READY)
- Claude account/session label: same Claude Code session as checkpoints 1–2
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (unchanged)
- Areas inspected: `soh/soh/SaveManager.h` (`SaveData`/`LoadData` templates, `MaxFiles`), `SaveManager.cpp` (`Init` L551–607, `StartupCheckAndInitMeta` L615–650, C bridge L2866–2904), `OTRGlobals.cpp` L2090–2096, `gameplaystats.cpp` L975–987, grep of `AddSaveFunction(` / `Save_*` / `Ctx_*` / `SsSram_ReadWrite` callers, context of `z_play.c` L2196 and `z_kaleido_scope_PAL.c` L4686.
- Verified findings (SAVE_SYSTEM_AUDIT.md §1, §3, §7, §10): `Save_*` bridge and all in-tree save call sites; section owners are `base`, `randomizer`, `sohStats`(+`entrances`,`scenes` subsections), `trackerData`, `itemTrackerData`, `hintTrackerData`, `speedrun`; entrance/scene discovery saves are partial-section saves that do not trigger Anchor's `UPDATE_TEAM_STATE` (only `sectionID == 0` does); `LoadData` assigns the default (zero unless given) when a key is missing; startup scan treats an unparseable file as an unreadable slot left on disk while `LoadFile` renames it to `.bak`; legacy `SsSram_ReadWrite`/`Ctx_*` path has no callers; `MaxFiles == 3`.
- Open questions / blockers: report §9 items 1–9 (owner-level design questions, not blockers to investigation). No GitHub write problems (checkpoints 1–2 pushed as `abf9469`, `9fbcef4`).
- Progress checklist updated: items 3 and 4 marked complete (residuals noted on each line). Items 7–11 remain.
- Report sections updated: §1 (bridge/call sites/section owners), §3 (section rows), §7 (LoadData, startup conversion, corruption-path mismatch), §10.
- Exact next action: **Item 7, the field-by-field bit-level ownership table.** (1) Grep `soh/include/` and `soh/src/` for the `EVENTCHKINF_*`, `ITEMGETINF_*`, `INFTABLE_*`, `RAND_INF_*`, `QUEST_*`, `DUNGEON_*`/`ITEM_KEY_*` and `FLAG_*` (flag type enum used by `OnFlagSet`) definitions; (2) classify each `eventChkInf`/`itemGetInf`/`infTable`/`questItems`/`dungeonItems` bit as World / Player / Mixed with the evidence (which Anchor handlers already treat it as shared, which are known per-player such as the swordless `infTable` row); (3) add the table as a new §3.1 (compact: one row per contiguous bit group, not per bit, where behavior is uniform); (4) then do items 8–11: mixed-field/migration-hazard list (§3.1/§7), §6 recommended boundary (section-based hypothesis in §6 is the starting point; resolve single-file vs two-file commit ordering), §8 backup/recovery design (backup before `world` replacement, no delete-then-copy), executive summary, then a final review pass for unsupported assumptions and set COMPLETE. Keep source repos read-only; clone is at `/home/claude/pcman369/shipwright` only in the previous session — re-clone with `git clone --depth 1 --branch anchor-ios-networking https://github.com/PCMan369/Shipwright` and verify `git rev-parse HEAD` equals the pinned commit.
- Any source files changed: NO (must remain NO)

### 2026-11-28 01:40 UTC — checkpoint 4 (COMPLETE)
- Claude account/session label: same Claude Code session lineage as checkpoints 1–3 (resumed after a long pause)
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (local clone HEAD re-verified equal to pin)
- Planning repo: pulled 10 new commits since `4bed798` (owner decisions D-012…D-023, `SESSION_STATE_MODEL.md`, `OPEN_QUESTIONS.md`, roadmap). Report re-based on them; `bc589d8` was the head at review.
- Areas inspected this checkpoint: `z64save.h` L400–910 (flag definitions), `z64item.h` L80–115 (quest/dungeon bit layouts), `z_map_exp.c` / `z_kaleido_map_PAL.c` (rooms/floors use), `HookHandlers.cpp` L115–137 (flag hook filtering), Anchor `Packets/` listing and grep for clock/age/horse/scarecrow, `gSaveContext` footprint grep.
- Verified findings: Anchor does not sync clock/world age (D-012/D-013 gap) and not `rooms`/`floors` (D-016 gap); `OnFlagSet` forwards every global flag unfiltered (swordless and scarecrow flags propagate on the event path); vanilla great-fairy rewards use `randomizerInf` bits; dungeon item bits are boss key=0, compass=1, map=2; `gSaveContext` is referenced on 5,824 lines in 306 files, so the recommended boundary uses ownership-mask serializers over `gSaveContext` rather than an in-memory split; one-file/two-section layout commits both components in a single atomic rename.
- Report: fully rewritten and condensed (183 lines), decisions referenced by ID. One incorrect line reference found and fixed during review.
- Open items (all recorded in report §7, none blocking): owner questions on songs/heart pieces/collectibles/area-arrival/local-only puzzle bits/beans/checkpoint triggers; engineering unknowns labeled **[U]**.
- Any source files changed: NO. Only `CURRENT_TASK.md` and `SAVE_SYSTEM_AUDIT.md` edited.
- Exact next action: none for TASK-001. Owner to confirm TASK-002 (or another task) before it is started.

### Checkpoint template

```text
### YYYY-MM-DD HH:MM UTC — checkpoint N
- Claude account/session label:
- Source commit:
- Areas inspected:
- Verified findings:
- Open questions / blockers:
- Progress checklist updated:
- Report sections updated:
- Exact next action:
- Any source files changed: NO (must remain NO)
```

## Handoff instructions

When usage is running low or work must stop:

1. Update the checklist and checkpoint log.
2. Update [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) with all findings that are sufficiently verified.
3. Set status to **PAUSED — HANDOFF READY**.
4. Write the exact next action and any unresolved blockers.
5. Tell the owner what was saved and provide a short handoff summary.

The next Claude account must read this file and the report first, compare the latest checkpoint to the source commit, then continue from the first unchecked item. It should not redo completed work unless it finds a specific reason the earlier work is unreliable.

If GitHub write access is unavailable, output the complete proposed checkpoint and report additions in the chat so the owner can save them. Never claim that a checkpoint was saved when it was only written in a private chat.

## Completion

When every checklist item is complete and the report has been reviewed:
- Set status to **COMPLETE**.
- Record the final source commit and completion date.
- Link the final report.
- List any recommended follow-up tasks separately; do not begin them automatically.
