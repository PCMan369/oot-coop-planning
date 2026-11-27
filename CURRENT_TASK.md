# Current Task — Cross-Account Work Checkpoint

This file is the live status board for whichever AI-assisted task is currently active. It is the durable handoff point between Claude accounts. Update it as work progresses; do not rely on chat history.

## Active task

- **Task ID:** TASK-001
- **Title:** Audit Shipwright persistent save architecture for WorldState / PlayerState separation
- **Status:** IN PROGRESS
- **Assigned AI:** Claude account A or B (either may continue)
- **Task type:** Source investigation and report only
- **Last checkpoint:** 2026-11-27 20:41 UTC — checkpoint 1 (see Checkpoint log)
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
- [ ] Trace local save creation, load, and persistence calls. **PARTIAL** — SaveManager save/load/write done; C wrappers `Save_*`, `Save_InitFile` callers, `LoadBaseVersion4`, `Init`/`InitMeta`, copy/delete still open.
- [ ] Trace SaveManager and platform storage abstractions. **PARTIAL** — `WriteFileSafely`, `GetFileName`, sections done; `Ctx_Write/ReadSaveFile` callers and other registered sections (stats, entrances, scenes, trackerData) open.
- [x] Trace Anchor JSON serialization/deserialization. (JsonConversions.hpp)
- [ ] Trace Anchor team-state request/update and item/dungeon/flag packets. **PARTIAL** — UpdateTeamState, RequestTeamState, UpdateDungeonItems done; HookHandlers.cpp, GiveItem, SetFlag, UnsetFlag, SetCheckStatus, UpdateBeansCount, EntranceDiscovered, Anchor.cpp handshake/version open.
- [ ] Build the field-by-field ownership table.
- [ ] Identify mixed fields, bit-level state, and migration hazards.
- [ ] Recommend the smallest safe independent serialization boundary.
- [ ] Document atomic-write, checkpoint, backup, and recovery considerations.
- [ ] Review report for unsupported assumptions and missing references.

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
