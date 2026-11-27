# Shipwright Save Architecture Audit

**Task:** TASK-001  
**Status:** IN PROGRESS (checkpoint 1, 2026-11-27 20:41 UTC) — partial findings only; see CURRENT_TASK.md for what remains  
**Source:** `PCMan369/Shipwright` — `anchor-ios-networking` — `ad4168a4e46be941e51965c6b9ad7ad891310030` (head confirmed equal to pin on 2026-11-27)

> Investigation only. No game source changes are authorized. Treat this report as the evidence-backed deliverable for the first save-system investigation.
> Paths below are relative to `soh/` in the Shipwright repo. Line numbers are at the pinned commit. Items marked **[unverified]** come from REPO_MAP.md or general OoT knowledge and have not yet been confirmed in the pinned source.

## Executive summary

_To be completed after the investigation finishes. Preliminary conclusions (checkpoint 1):_

1. There is **no WorldState/PlayerState separation anywhere in the persisted format**. One JSON file per slot (`Save/file<N>.sav`) holds a `base` section that serializes nearly all of `SaveContext` — personal and world data interleaved (`SaveBase`, `soh/SaveManager.cpp` L2248–2410).
2. SaveManager already has a **section mechanism** (named, versioned sections inside one file; `sectionSaveHandlers` / `sectionLoadHandlers`). This is the lowest-risk place to introduce separate world and player components without a new container format. Whether a section is the right physical boundary is not yet decided.
3. SaveManager already has **atomic replace** (`WriteFileSafely`: temp file, fsync/_commit, rename) but **no rolling backup of a last-known-good file**; a failed load renames the file to `.bak` and does not restore anything.
4. Anchor's `UPDATE_TEAM_STATE` receiver **assigns the sender's whole `Inventory` into the local save** (after a partial local restore of bottles and ammo) and overwrites several personal fields. This directly violates D-001/D-010 and must not be reused as the WorldState transport.
5. Anchor's `UPDATE_DUNGEON_ITEMS` receiver **overwrites the local dungeon item byte and key count with the sender's value**, which conflicts with D-004 (keys are personal; only the pickup claim and the unlocked door are shared).

## 1. Save/load call flow

Status: **partially traced.** Verified so far:

| Step | Function | Location | Notes |
|---|---|---|---|
| Storage shim | `SsSram_ReadWrite` → `Ctx_WriteSaveFile` / `Ctx_ReadSaveFile` | `src/code/z_ss_sram.c` L60–73 | Legacy N64-style offset read/write; dispatches on `OS_WRITE`/`OS_READ`. Its backing `SaveManager::WriteSaveFile`/`ReadSaveFile` (`soh/SaveManager.cpp` L104–124) seek into the file by address and are **not** the atomic path. Whether anything still calls this path for real saves is **[unverified]**. |
| New file | `Sram_InitSram` → `Save_Init`; `Sram_InitSave` → `Sram_InitNewSave`/`Sram_InitDebugSave` → `Save_InitFile`; ends with `Save_SaveFile()` then `SaveManager_ThreadPoolWait()` | `src/code/z_sram.c` L26–44, L227–281 | New-file path writes synchronously-waited. |
| Open file | `Sram_OpenSave` → `Save_LoadFile` | `src/code/z_sram.c` L77–82 | Wrapper definitions of `Save_*` C functions not yet located. |
| Save (runtime) | `SaveManager::SaveFile` → `SaveSection(fileNum, SECTION_ID_BASE, threaded=true)` | `soh/SaveManager.cpp` L1328–1330 | |
| Snapshot + queue | `SaveSection` copies `gSaveContext` into a `shared_ptr<SaveContext>` then `detach_task` on a **single-thread** pool (`BS::thread_pool(1)`, L197) | L1308–1326 | Prevents mid-save mutation; saves are serialized in order. `fileNum` 0xFF/0xFE (Boss Rush) are not saved. |
| Serialize | `SaveFileThreaded` takes `saveMtx`, sets `saveBlock["version"]=1`, sets `fileType` (vanilla/rando/speedrun), then for `SECTION_ID_BASE` runs every section registered with `saveWithBase`; for any other id runs only that section | L1251–1304 | `saveBlock` is a **persistent member**; a partial-section save re-dumps the whole file with the other sections as last loaded/saved. |
| Write | `WriteFileSafely(GetFileName(fileNum), saveBlock.dump(1))` | L1297; impl L63–102 | See §8. |
| Post-save | `InitMeta(fileNum)` then `OnSaveFile(fileNum, sectionID)` hook | L1301–1302 | Anchor hooks here. |
| Load | `SaveManager::LoadFile`: `assert(exists)`, `InitFile(false)` (defaults), parse JSON, dispatch each section to its versioned loader, `InitMeta`, `OnLoadFile` hook | L1345–1426 | See §7 and §8. |
| Global (non-campaign) settings | `SaveGlobal` writes `Save/global.sav` (`audioSetting`, `zTargetSetting`, `language`) via `WriteFileSafely` | L1332–1343 | Device/user settings → Runtime/device. |

Still to trace: where `Save_SaveFile/Save_LoadFile/Save_InitFile` C wrappers live and who calls them (file select, save points, game-over, scene transitions); `SaveManager::Init` (L551), `StartupCheckAndInitMeta` (L615), `InitMeta` (L772), `LoadBaseVersion4` (L2072–2247), `CopyZeldaFile`/`DeleteZeldaFile` (L2489–2510), registration of the `sohStats`, `entrances`, `scenes`, `trackerData` sections, and `Enhancements/savestates.cpp` (runtime save states, believed separate from persistence **[unverified]**).

## 2. Persisted data structures

Verified in `include/z64save.h` (line numbers there):

- `ItemEquips` (L64–68), `Inventory` (L70–80: `items[24]`, `ammo[16]`, `equipment` u16, `upgrades` u32, `questItems` u32, `dungeonItems[20]`, `dungeonKeys[19]`, `defenseHearts`, `gsTokens`).
- `SohStats` (L100–124) including a **second** `dungeonKeys[19]` for statistics, `heartPieces`, `heartContainers`, timers, `sceneTimestamps[8191]`, `entrancesDiscovered`, `scenesDiscovered`, `fileCreatedAt`, `firstInput`.
- `SavedSceneFlags` (L126–134): `chest, swch, clear, collect, unk, rooms, floors` per scene, 124 scenes.
- `ShipSaveContextData` (L269–281): `pendingSale`, `pendingSaleMod`, `pendingIceTrapCount`, `stats`, `backupFW`, `quest` (id + union of randomizer/bossRush data), `maskMemory`, `filenameLanguage`, `randomizerInf[]`, `resetToSpawn`.
- `SaveContext` (L285–399): vanilla fields, then `ShipSaveContextData ship`.
- Save sections registered in the enum `SaveFuncIDs` (L90–98): base, randomizer, stats, entrances, scenes, trackerData.

## 3. Field ownership matrix

Preliminary, based on the `SaveBase` serializer (`soh/SaveManager.cpp` L2248–2410) and struct definitions. **Proposals only**; D-001 gives the categories, not the field mapping. Confidence is about the classification, not about the existence of the field.

| Structure / field | Source location | Proposed ownership | Confidence | Reason / notes |
|---|---|---|---|---|
| `entranceIndex`, `savedSceneNum`, `respawn*`, `fw`, `ship.backupFW` | z64save.h L286, L314, L317 area; SaveBase L2249, L2290, L2330, L2393 | PlayerState (position/respawn) | Medium | Where a player is, not campaign progress. Farore's Wind point is per player. |
| `linkAge`, `cutsceneIndex` | L287–288; SaveBase L2250–2251 | Mixed / special | Low | Age is per player, but cutscene index and the time-travel/Master Sword state interact with world progress. Needs rule. |
| `dayTime`, `nightFlag`, `totalDays`, `bgsDayCount` | SaveBase L2252–2255 | Mixed / special | Low | World clock vs per-player clock is a design question; not yet in OPEN_QUESTIONS. |
| `deaths`, `playerName`, `naviTimer`, `ocarinaGameRoundNum` | SaveBase L2256–2270 | PlayerState | High (deaths, name) / Medium | |
| `healthCapacity`, `health`, `healthAccumulator` | SaveBase L2259–2260 | PlayerState | High | D-001 names health. **Anchor currently overwrites `healthCapacity`** (UpdateTeamState L137). |
| `magicLevel`, `magic`, `magicCapacity`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired` | SaveBase L2261–2268 | PlayerState | High | **Anchor overwrites these and refills `magic`** (UpdateTeamState L139–143). |
| `rupees`, `rupeeAccumulator` | SaveBase L2263 | PlayerState | High | D-001. Not in Anchor's JSON mapping today. |
| `swordHealth`, `bgsFlag` | SaveBase L2264, L2269 | PlayerState | Medium | Anchor copies both (L144–145). |
| `childEquips`, `adultEquips`, `equips` | SaveBase L2271–2299 | PlayerState | High | Button assignments. |
| `inventory.items`, `inventory.ammo`, `inventory.equipment`, `inventory.upgrades`, `inventory.defenseHearts` | SaveBase L2301–2316 | PlayerState | High | D-001. Anchor assigns whole `Inventory` (UpdateTeamState L232). |
| `inventory.questItems` | SaveBase L2309 | Mixed / special | Low | Bitfield: medallions/stones/songs/Gold Skulltula-related and heart-piece bits. Per-bit audit required. |
| `inventory.dungeonItems[20]` | SaveBase L2310–2312 | Mixed / special | Low | Per-dungeon bitfield (boss key / compass / map — **[unverified]** bit layout). Personal ownership vs shared collection is undecided. |
| `inventory.dungeonKeys[19]` | SaveBase L2313–2315 | PlayerState (count) | High per D-004 | Count is personal; the pickup claim (a world flag) and door state (swch) are WorldState. |
| `inventory.gsTokens` | SaveBase L2317 | Mixed / special | Low | Token count vs per-location `gsFlags`. Rule undecided. |
| `sceneFlags[124].chest/.swch/.clear/.collect` | SaveBase L2319–2329 | WorldState (default) | Medium | Opened chests, switches, cleared rooms, collected pickups. Contains bits that must stay local (Anchor keeps Water Temple 0x1C–0x1E, Forest Temple 0x1B, Collapse 0x17 — UpdateTeamState L149–168) → treat those as Mixed. |
| `sceneFlags[124].unk/.rooms/.floors` | SaveBase L2325–2327 | Mixed / special | Low | Map exploration. Not in Anchor's mapping (only four words per scene are sent). Decision needed. |
| `gsFlags[6]` | SaveBase L2344 | WorldState | Medium | Per-location Skulltula collection. |
| `highScores[7]` | SaveBase L2346 | PlayerState | Medium | |
| `eventChkInf[14]`, `itemGetInf[4]`, `infTable[30]` | SaveBase L2348–2354 | Mixed / special | High that bit-level audit is required | Hold both world story progress and personal flags (Anchor comment at UpdateTeamState L187 already excludes the last `infTable` row because of a per-player swordless flag). |
| `ship.randomizerInf[]` | SaveBase L2388 | Mixed / special | Low | Randomizer-specific; scope question (are rando saves in scope?). |
| `worldMapAreaData` | SaveBase L2355 | Mixed / special | Low | Visited map areas. |
| `scarecrowLongSong`, `scarecrowSpawnSong`, `*Set` | SaveBase L2356–2377 | Mixed / special | Low | World-ish song, player-taught. Decision needed. |
| `horseData` | SaveBase L2378 | Mixed / special | Low | Epona location; single shared horse? |
| `dogParams`, `ship.maskMemory`, `ship.filenameLanguage` | SaveBase L2407–2409 | PlayerState / Runtime | Low | |
| `ship.stats` (`SohStats`) | z64save.h L100–124 | PlayerState (stats) | Medium | Timers/counts are personal. Anchor copies `firstInput`, `fileCreatedAt` (L200–201) — makes campaign start time shared; probably should be an identity field of the campaign instead. |
| `ship.quest` (id: vanilla/MQ/rando/boss rush) | z64save.h L264–267 | Campaign identity (WorldState header) | Medium | Anchor copies it (UpdateTeamState L146). Must agree across participants. |
| Not serialized by `SaveBase`: `gameMode`, `sceneLayer`, `respawnFlag`, timers, HUD/magic state machine, `buttonStatus`, `eventInf`, `mapIndex`, `minigame*`, `seqId`, cutscene transition fields, `language`, `audioSetting`, `zTargetSetting`, `checksum`, `fileNum` | z64save.h L339–397 | Runtime/device | High | Not in `SaveBase`. `language/audioSetting/zTargetSetting` persist in `global.sav` (L1332–1343). |

Ownership labels:
- **WorldState** — shared campaign progress.
- **PlayerState** — personal player progression.
- **Runtime/device** — not part of durable campaign/player save data.
- **Mixed / special** — needs field-bit separation, ownership rules, or more investigation.

## 4. Existing Anchor save and packet behavior

Verified files: `soh/Network/Anchor/JsonConversions.hpp`, `Packets/UpdateTeamState.cpp`, `Packets/RequestTeamState.cpp`, `Packets/UpdateDungeonItems.cpp`.

**JSON mapping (`JsonConversions.hpp` L187–241).** `to_json(SaveContext)` emits only: `healthCapacity`, `magicLevel`, `magicCapacity`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired`, `bgsFlag`, `swordHealth`, `sceneFlags` (flattened to 4 u32 per scene: chest, swch, clear, collect), `eventChkInf`, `itemGetInf`, `infTable`, `gsFlags`, `inventory` (all nine `Inventory` fields, L69–79), `ship` (`stats` → `entrancesDiscovered`, `firstInput`, `fileCreatedAt` only; `quest`; `randomizerInf`). It does **not** carry rupees, health, equips, positions, or sceneFlags `unk/rooms/floors`. `from_json` requires all those keys (`j.at`), so adding or removing a key is a wire-compat break (relevant to D-007).

**`SendPacket_UpdateTeamState` (`UpdateTeamState.cpp` L27–110).** Serializes the whole `gSaveContext` through that mapping, overwrites the current scene's four flag words from live `actorCtx.flags` (L41–44), adds randomizer check status (L48–58), clears the relay queue (`payload["queue"] = []`, L37), and sends. Fires on `REQUEST_TEAM_STATE` from a teammate and, per REPO_MAP.md, on save **[OnSaveFile hook not yet verified]**.

**`HandlePacket_UpdateTeamState` (L121–315).** On receipt (only if `roomState.syncItemsAndFlags`):
- Direct **overwrite** of personal fields: `healthCapacity`, `magicLevel`, `magicCapacity`, `magic` (set to capacity), `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired`, `bgsFlag`, `swordHealth` (L137–145); `ship.quest` (L146).
- `sceneFlags[i]` replaced wholesale for all 124 scenes (L170), except three preserved masks: Water Temple swch bits 0x1C–0x1E, Forest Temple swch bit 0x1B, Ganon's Tower Collapse swch bit 0x17 (L149–168); the live `actorCtx.flags` for the current scene is also overwritten (L171–176).
- **OR-merge** (union, never clears) of `eventChkInf[14]`, `itemGetInf[4]`, `infTable[0..28]`, `ship.randomizerInf`, `gsFlags[6]` (L179–198).
- Overwrite of `stats.firstInput` and `stats.fileCreatedAt` (L200–201).
- Recompute of the Ganon barrier flag from trial flags (L204–206).
- Restore of local bottles (except Ruto's Letter) and non-zero ammo (except beans) into the incoming copy (L217–230), then **`gSaveContext.inventory = loadedData.inventory` (L232)** — i.e. the teammate's whole inventory (items, equipment, upgrades, quest items, dungeon items, dungeon keys, defense hearts, GS tokens) replaces the local one.
- Randomizer check status copy (L236–262).
- Queued packets from the relay are replayed through `incomingPacketQueue` (L307–313).

**`SendPacket_RequestTeamState`** (`RequestTeamState.cpp` L17–35): sent on file load while connected, or when connecting with a file loaded, or by a menu button to resync. A teammate that receives it responds by sending its full state (L29–35).

**`UPDATE_DUNGEON_ITEMS`** (`UpdateDungeonItems.cpp` L16–46): sends `mapIndex`, `dungeonItems[mapIndex]`, `dungeonKeys[mapIndex]`, queued. Receiver writes both values straight into the local inventory (L44–45) after bounds-checking against the 19-entry key array (L39–43). Last writer wins; nothing distinguishes a pickup from a spend.

Still to inspect: `HookHandlers.cpp` (save/item/flag/dungeon-key hooks), `GiveItem.cpp`, `SetFlag.cpp`, `UnsetFlag.cpp`, `SetCheckStatus.cpp`, `UpdateBeansCount.cpp`, `EntranceDiscovered.cpp`, `Anchor.cpp` handshake/version, `Network.cpp` framing.

## 5. Conflicts with the confirmed co-op model

Verified so far (checkpoint 1):

| Confirmed decision | Existing behavior | Evidence |
|---|---|---|
| D-001 player state must not be copied | Receiver assigns the teammate's whole `Inventory`, plus health/magic capacity, sword health, `bgsFlag` | UpdateTeamState L137–145, L232 |
| D-004 keys personal; claims global; doors shared | Key counts and dungeon item bytes are overwritten with the sender's values | UpdateDungeonItems L44–45; UpdateTeamState L232 (dungeonKeys inside Inventory) |
| D-010 separately serialized components | One `base` section holds both; Anchor snapshot is one JSON `state` object | SaveManager.cpp L2248–2410; UpdateTeamState L39 |
| D-011 durability independent of relay | Relay holds the only "team state" copy; the receiver applies it into the live `gSaveContext` and relies on the next normal save to persist | UpdateTeamState L121–315 (no checkpoint/ack/revision field); relay behavior per REPO_MAP.md |
| D-007 version-compatible schemas | `from_json` requires every key via `j.at`; no schema version field in the Anchor `state` object | JsonConversions.hpp L215–241 |

## 6. Recommended minimal serialization boundary

_To be completed after the remaining areas are traced. Working hypothesis (not yet a recommendation):_ introduce `world` and `player` as two **registered SaveManager sections** (same file, independent versions, independent loaders), keep `base` loading for legacy files and split on first migration; keep the Anchor wire payload separate from disk and versioned. Needs verification against `AddSaveFunction`'s `saveWithBase`/`parentSection` semantics (L1461–1480), the persistent `saveBlock`, and `LoadBaseVersion4`.

## 7. Save migration and compatibility

Verified so far:
- File-level `version` is fixed at 1 (`SaveFileThreaded` L1255; `LoadFile` switch L1369). Each section carries its own `version`. `base` has loaders for versions 1–4 and saves at version 4 (L183–187). New sections can add their own loaders without bumping the file version.
- Unknown section names are skipped with a warning (L1377–1383). An unknown section **version** triggers `assert(false)` (L1385–1394); assert behavior in release builds is **[unverified]**.
- Unknown file `version` → `assert(false)` (L1402–1406).
- `LoadFile` starts from `InitFile(false)` defaults (L1350), so fields absent from a section load as defaults.

Still to do: read `LoadBaseVersion4` (L2072–2247) and `ConvertFromUnversioned` (L2814) for exact migration behavior; vanilla-to-split migration plan; old Anchor `state` compatibility.

## 8. Durability, atomic writes, backups, and recovery

Verified so far. Respect D-011: Anchor room/server lifetime is not campaign lifetime; already checkpointed participant-local saves must survive relay restarts.

- **Atomic replace exists.** `WriteFileSafely` (`SaveManager.cpp` L63–102) writes `<file>.temp`, checks `fwrite`/`fflush`, forces data to disk (`fsync` on POSIX, `_commit` on Windows; skipped on Switch/Wii U), then `std::filesystem::rename` over the target. On any failure it deletes the temp and keeps the previous file (L84–88, L95–99). The code comment (L73) shows the failure mode it was written for: a crash after rename leaving a full-size zeroed file. Switch/Wii U use remove-then-copy and are **not** atomic (out of scope per D-006).
- **Directory sync is not performed** after rename (no `fsync` of the parent directory) — minor; noted as a hardening option.
- **No rolling backup.** The previous good file is overwritten by rename; there is no `.bak` of it. The only `.bak` is created on **load failure**, which renames the (suspected corrupt) file to `file<N>-<unix time>.bak` and shows a popup (L1410–1425); it does not attempt to restore anything.
- **Serialized, snapshot-based saves.** Single-thread pool + `saveMtx` + a value copy of `gSaveContext` (L1319, L197, L1252) give ordered, tear-free writes within one process. `OnExitGame` waits for the pool (L194–195).
- **Hook timing.** `OnSaveFile` fires after a successful write only (L1301–1302; early `return` at L1297–1299 on failure). A "durably checkpointed" acknowledgment for D-011 can anchor on this hook — but today it is not tied to any revision identity.
- **Whole-file rewrite.** Every save, even a single-section save, rewrites the entire JSON file (`saveBlock.dump(1)`). For `sceneTimestamps[8191]` and rando data this can be large; independent component files would reduce write size and blast radius. Not yet measured.
- **Relay is not durable** (REPO_MAP.md; relay code not re-inspected by this task).

Still to do: backup-before-replace design for D-002 world replacement; crash windows between components if world and player are separate files; revision/generation fields.

## 9. Unresolved questions

_Draft list (checkpoint 1) — not owner decisions:_
1. Day/night clock, `linkAge`, scarecrow song, horse, map exploration (`rooms/floors`), world-map areas: shared or personal? (Not yet in OPEN_QUESTIONS.md.)
2. Are randomizer saves in scope for the first split? (`randomizerInf`, `ship.quest.data.randomizer`.)
3. Bit-level ownership of `eventChkInf`, `itemGetInf`, `infTable`, `questItems`, `dungeonItems`.
4. Whether `gsTokens` count follows the claimant like small keys.
5. How the small-key pickup claim is represented (world flag per location) given keys obtained from chests (`chest` flag) vs floor/pot pickups (`collect` flag) — **[unverified]** which scenes use which.

## 10. Evidence index

| Finding | Repository commit | Source file | Symbol / lines | Verification |
|---|---|---|---|---|
| Pinned head equals required commit | `ad4168a4…` | git | `git rev-parse HEAD` after `clone --branch anchor-ios-networking` | Checked 2026-11-27 |
| `Inventory`, `SaveContext`, `ShipSaveContextData`, `SohStats`, `SavedSceneFlags` definitions | `ad4168a4…` | `soh/include/z64save.h` | L64–80, L100–134, L269–281, L285–399 | Read in full |
| Storage shim | `ad4168a4…` | `soh/src/code/z_ss_sram.c` | `SsSram_ReadWrite` L60–73 | Read in full |
| Atomic write | `ad4168a4…` | `soh/soh/SaveManager.cpp` | `WriteFileSafely` L63–102 | Read in full |
| Save file path | `ad4168a4…` | `soh/soh/SaveManager.cpp` | `GetFileName` L126–129 | Read in full |
| Section registration (base v4, randomizer v1) | `ad4168a4…` | `soh/soh/SaveManager.cpp` | ctor L176–197 | Read |
| Save serialization / thread / mutex / hook | `ad4168a4…` | `soh/soh/SaveManager.cpp` | `SaveFileThreaded` L1251–1304, `SaveSection` L1308–1326, `SaveFile` L1328 | Read in full |
| Load, version dispatch, failure → `.bak` | `ad4168a4…` | `soh/soh/SaveManager.cpp` | `LoadFile` L1345–1426 | Read in full |
| Persisted field list | `ad4168a4…` | `soh/soh/SaveManager.cpp` | `SaveBase` L2248–2410 | Read in full |
| Anchor JSON mapping | `ad4168a4…` | `soh/soh/Network/Anchor/JsonConversions.hpp` | L69–91, L173–241 | Read in full |
| Anchor team state send/receive | `ad4168a4…` | `soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp` | L27–110, L121–315 | Read in full |
| Anchor team state request | `ad4168a4…` | `soh/soh/Network/Anchor/Packets/RequestTeamState.cpp` | L17–35 | Read in full |
| Anchor dungeon items sync | `ad4168a4…` | `soh/soh/Network/Anchor/Packets/UpdateDungeonItems.cpp` | L16–46 | Read in full |
