# Shipwright Save Architecture Audit

**Task:** TASK-001 · **Status:** COMPLETE (final review done 2026-11-27)
**Source:** `PCMan369/Shipwright` · `anchor-ios-networking` · `ad4168a4e46be941e51965c6b9ad7ad891310030` (local clone HEAD verified equal to pin at final review)
**Decisions applied:** D-001…D-023 as of planning commit `bc589d8`. Decisions are referenced by ID, not restated.

**Current-use note:** This is the completed TASK-001 evidence report. Its final next-task recommendation below was written before TASK-002 began; follow `CURRENT_TASK.md` and `RFC-001_SAVE_SCHEMA.md` for current status.

Paths are relative to `soh/` in Shipwright. Line numbers are at the pinned commit. **[U]** marks a claim not verified in the pinned source. Investigation only; nothing was changed in any source repository.

## Executive summary

1. **No world/player split exists on disk or in memory.** One JSON file per slot (`Save/file<N>.sav`, 3 slots) whose `base` section serializes nearly all of `SaveContext`, personal and shared data interleaved (`soh/SaveManager.cpp` `SaveBase` L2248–2410).
2. **An in-memory split is not a minimal change:** `gSaveContext` is referenced on 5,824 lines in 306 files. Keep it as the runtime store.
3. **Recommended boundary (§4):** one save file, two new SaveManager sections (`world`, `player`) written and loaded by *ownership-mask serializers* over `gSaveContext`. The same serializers produce the Anchor wire snapshot. Legacy `base` is read once and split on the first save. Single-file atomic rename commits both components together.
4. **Mixed state is the main hazard.** `eventChkInf`, `itemGetInf`, `infTable`, `inventory.questItems`, `gsFlags`, `sceneFlags` and `randomizerInf` each hold bits of different ownership, so they must be split by bit mask, not by field (§2.2).
5. **Anchor's current snapshot path cannot be the world transport.** It assigns the sender's whole `Inventory`, overwrites health/magic capacity and sword state, shares key counts, and applies on every load (§3). The per-event path (`SET_FLAG`, scene flags + actor hooks) is closer to the target and already carries claims and door state.
6. **Durability gaps (§6):** atomic write exists, but there is no last-good backup, slot copy is delete-then-copy, and shared-world changes persist only when a player saves.
7. **Next recommended task:** design the `WorldState`/`PlayerState` schema and ownership-mask table (including the new world metadata and claim records in §2.3) as an RFC, then prove it with a read-only round-trip test over existing saves. See "Recommended next task" at the end.

## 1. Save pipeline (verified)

| Step | Where | Notes |
|---|---|---|
| Storage | `SaveManager::GetFileName` `soh/SaveManager.cpp` L126–129 → `Save/file<N>.sav`; `MaxFiles == 3` (`SaveManager.h` L154) | Legacy N64-style `SsSram_ReadWrite` → `Ctx_Read/WriteSaveFile` (`OTRGlobals.cpp` L2090–2096) has **no callers** in the pinned tree → not part of persistence. |
| Container | JSON: `version` (1), `fileType`, `sections.<name>.{version,data}` | `SaveFileThreaded` L1251–1304. |
| Sections | `base` v4, `randomizer` v1 (ctor L176–197); `sohStats` + `entrances`/`scenes` subsections (`gameplaystats.cpp` L980–986); `trackerData`, `itemTrackerData`, `hintTrackerData`, `speedrun` | `AddSaveFunction(name, ver, fn, saveWithBase, parent)` L1461–1479; `AddLoadFunction` L1447. Sections flagged `saveWithBase` are written on every full save; any single section can be saved alone by id (L1280–1295). |
| C bridge | `Save_Init/InitFile/SaveFile/SaveSection/SaveGlobal/LoadFile/CopyFile` `SaveManager.cpp` L2866–2904 | |
| Save call sites | new file `z_sram.c` L27–44, L276; pause-menu `z_kaleido_scope_PAL.c` L4686; in-play `z_play.c` L2196 (guard condition **not read**); partial `randomizer_entrance.c` L760, L802; copy `z_file_copy_erase.c` L394; global `z_file_nameset_*.c` | World changes are persisted only when one of these runs. |
| Save execution | `SaveSection` copies `gSaveContext` to a `shared_ptr`, queues on a 1-thread pool (L1308–1326, L197); `SaveFileThreaded` holds `saveMtx` | Ordered, tear-free in one process. `saveBlock` is a persistent member: a single-section save re-dumps the whole file with other sections as last loaded/saved. |
| Write | `WriteFileSafely` L63–102: `<file>.temp`, `fwrite`/`fflush` checks, `fsync`/`_commit`, `rename`; temp removed on failure | Switch/Wii U path not atomic (out of scope, D-006). |
| Post-save | `InitMeta`, then `OnSaveFile(fileNum, sectionID)` hook L1301–1302 | Fires only after a successful write. |
| Load | `LoadFile` L1345–1426: `InitFile(false)` defaults, parse, per-section versioned loaders, unknown section skipped with warning (L1377–1383), unknown section/file version `assert(false)` (L1385–1406; release-build behavior **[U]**), parse failure → rename to `file<N>-<time>.bak` + popup (L1410–1425) | `LoadData(name, dest, default = T{})` assigns the default when a key is absent (`SaveManager.h` L130–143). |
| Startup | `Init` L551–607: convert legacy `oot_save.sav`, load/recreate `global.sav`, scan slots (`StartupCheckAndInitMeta` L615–) | An unparseable file is left untouched and shown as empty (L625–629) — disagrees with `LoadFile`'s rename-to-`.bak`. |
| Copy/delete | `CopyZeldaFile` L2489–2498 deletes target then `copy_file`; `DeleteZeldaFile` L2500–2509 | Not atomic. |

Not inspected: `InitMeta` internals, `Enhancements/savestates.cpp` (believed runtime-only **[U]**), `z_play.c` L2196 guard.

## 2. Ownership

Labels: **W** WorldState · **P** PlayerState · **R** runtime/device (not persisted as campaign data) · **M** mixed/needs special handling · **O** open (owner decision pending, per `OPEN_QUESTIONS.md`). Confidence reflects the classification, not the field's existence.

### 2.1 Field-level matrix (`SaveBase` L2248–2410, `z64save.h`)

| Field(s) | Own. | Basis / notes |
|---|---|---|
| `dayTime`, `nightFlag`, `totalDays` | W | D-012. **Not synced by Anchor today.** |
| `linkAge` | W | D-013. Anchor sends age only for avatar rendering (`PlayerUpdate.cpp` L42, L85–91), not as world state. `sceneLayer`/age-dependent actor state is runtime (R) and must be re-derived. |
| `cutsceneIndex` | M (Low) | Entrance cutscene selector; ties to shared story state. |
| `sceneFlags[124].chest/.swch/.clear/.collect` | W with local-only exceptions (M) | D-001/D-004. Anchor keeps Water Temple swch 0x1C–0x1E, Forest Temple 0x1B (both paths) and collapse timer (snapshot 0x17 vs event 0x36 — **inconsistent**, `UpdateTeamState.cpp` L163–167, `SetFlag.cpp` L72–75). Treat as per-instance puzzle state needing a rule. |
| `sceneFlags[124].rooms/.floors` | W | D-016; read by map/minimap (`z_map_exp.c` L97, L503, L1131; `z_kaleido_map_PAL.c` L127–263). Not synced by Anchor today (only 4 words per scene sent). Whether `floors` alone reveals a map without the map item is **[U]** (condition continuation at those lines not read). `.unk` unknown (O). |
| `gsFlags[6]` | M | D-018: needs a personal claim set always, plus a world "consumed" set in shared mode. Single array today. |
| `eventChkInf[14]`, `itemGetInf[4]`, `infTable[30]` | M | Bit-level; see §2.2. |
| `ship.randomizerInf[]` | M | **Used in vanilla too:** great-fairy rewards in non-rando use `RAND_INF_*_GREAT_FAIRY_REWARD` (`HookHandlers.cpp` L118–133) → personal claim bits (D-001/D-019). Rando placement bits deferred (D-021). |
| `healthCapacity`, `health`, `healthAccumulator`, `magic*`, `isMagicAcquired`, `isDoubleMagicAcquired`, `isDoubleDefenseAcquired`, `rupees`, `rupeeAccumulator`, `swordHealth`, `bgsFlag`, `bgsDayCount` | P | D-001. `bgsDayCount` Low (timer tied to `totalDays`). |
| `childEquips`, `adultEquips`, `equips`, `inventory.items/ammo/equipment/upgrades/defenseHearts` | P | D-001. |
| `inventory.dungeonItems[20]` | P | D-017. Bit layout verified: `DUNGEON_KEY_BOSS=0, COMPASS=1, MAP=2` (`z64item.h` L113–115). |
| `inventory.dungeonKeys[19]` | P | D-004. (`ship.stats.dungeonKeys` is a stats copy, P.) |
| `inventory.gsTokens` | P | D-018. |
| `inventory.questItems` | P by default; per-bit exceptions | Bit layout verified (`z64item.h` L85–109): medallions 0–5, songs 6–0x11, stones 0x12–0x14, Stone of Agony 0x15, Gerudo card 0x16, skull-token flag 0x17, heart piece 0x18. Stones/medallions are individually claimed (D-019). Songs and heart pieces **O** (`OPEN_QUESTIONS` Persisted layout #5). |
| `scarecrowLongSong/SpawnSong` + `*Set` | P | D-014. Not synced by Anchor (no references under `Network/Anchor`). The related event flag is, see §2.2. |
| `horseData` | P | D-015 riding instance. Epona unlock is a world flag (`EVENTCHKINF_EPONA_OBTAINED` 0x18). Not synced by Anchor. |
| `worldMapAreaData` | O | "Area arrival" bitfield; D-016 covers dungeon rooms/floors only. |
| `highScores[7]` | P (Medium) | Minigame records; fishing entry packs prize flags (`z64save.h` L443–452), personal rewards. |
| `entranceIndex`, `savedSceneNum`, `respawn*`, `fw`, `ship.backupFW`, `naviTimer`, `deaths`, `playerName`, `ocarinaGameRoundNum`, `dogParams`, `ship.maskMemory` | P (Medium/Low) | Position, respawn, identity and per-player counters. |
| `ship.stats` (`SohStats`) | P | Timers/counts. Anchor overwrites `firstInput`/`fileCreatedAt` with the sender's (`UpdateTeamState.cpp` L200–201). Discovery bitsets (`entrancesDiscovered`, `scenesDiscovered`) **O** (rando/tracker-oriented; D-021). |
| `ship.quest` (id) | W (campaign identity) | Must agree across participants; Anchor copies it (L146). |
| `randomizer`, `trackerData`, `itemTrackerData`, `hintTrackerData` sections | Deferred / R | D-021; tracker sections are per-player views. `speedrun` section out of scope. |
| `gameMode`, `sceneLayer`, `respawnFlag`, timers, HUD/magic state, `buttonStatus`, `eventInf`, `mapIndex`, `minigame*`, seq/cutscene transition fields, `fileNum`, `checksum`, `language`, `audioSetting`, `zTargetSetting` | R | Not written by `SaveBase`; the last three live in `global.sav` (L1332–1343). |

### 2.2 Bit-group classification (`z64save.h` L496–909; groups with uniform behavior)

`eventChkInf` index = bit ÷ 16; names below are from the source `#define`s. Classification is by name and decision; **individual bits were not traced to their consumers** unless stated.

| Group (bit/range) | Own. | Basis / confidence |
|---|---|---|
| Story/world mechanisms and milestones: Deku Tree mouth 0x05, DC entrance bombed 0x23, DM erupted 0x2F, King Zora moved 0x33, Zora's Domain opened 0x39, Master Sword pulled 0x45, Door of Time 0x4B, rainbow bridge 0x4D, well drained 0x67, lake raised 0x69, Zelda fled/drawbridge 0x80/0x82, carpenters 0x90–0x93, trials 0xAD/0xBB–0xBF, barrier dispelled 0xC3, time traveled 0xC9, collapse watched 0xC7, Bongo Bongo escaped 0xAA, Naboori battle 0x3B/0x3C | W | D-001, D-013. High for named bits. |
| Epona unlock 0x18; Talon/Malon/Ingo ranch sequence 0x10–0x16, 0x1B, 0x6A/0x6B | W | D-015 (unlock). Medium. |
| Boss "began battle" 0x70–0x78 | W | D-020. Medium. |
| Blue warp used 0x09, 0x25, 0x37, 0x48–0x4A; reward obtained 0x07, 0x19, 0xC8 | **M** | D-019: dungeon completion (W) and reward claim (P) are **not separated** in current flags. |
| Scarecrow "played song as adult" 0x9C | P | D-014. Name-based; link to `scarecrowLongSong` not traced **[U]**. Currently OR-merged by Anchor (L179–198) and propagated by `OnFlagSet`. |
| Skulltula token rewards 0xDA–0xDE | P | D-018: thresholds depend on personal counts. Medium. |
| Mask-shop fees paid back 0x8C–0x8F | P (Medium) | Mask trade uses personal items/rupees (D-001). |
| Learned songs 0x50–0x5B, 0xA9, 0xAC; Songs-for-Frogs 0xD0–0xD6 | O | `OPEN_QUESTIONS` #5; question of whether songs/rewards are personal. |
| "Entered area" 0xA0–0xBA | O | Area-arrival discovery; likely W but undecided. |
| Unnamed `EVENTCHKINF_xx` (0B, 20–22, 2A–2D, 32, 41, 42, 4C, 5C, 6E, …) | Unclassified | Default proposal: W (matches Anchor OR-merge) **pending a per-bit audit**. |
| `itemGetInf` one-time gifts/rewards (e.g. 0x02 Talon bottle, 0x0B scrub heart piece, unnamed 03–3F) | M / O | Claim records for one-time locations: D-001 consumed-pickup rule suggests W claim + claimant-only item (D-004 pattern), but `OPEN_QUESTIONS` Collectibles #3–#5 is undecided. |
| `itemGetInf` 0x1E/0x1F (stick/nut upgrade from stage); `infTable` 0x192/0x193 (bought upgrade) | P | Upgrades are personal (D-001). Medium. |
| `infTable` 0x109 Goron City doors; 0x140–0x147 Ruto-in-Jabu state | W (Medium) | Shared mechanism / encounter state. |
| `infTable` 0x1D0 `SWORDLESS` | P (High) | Per-player; Anchor's *snapshot* excludes row 29 (L187 comment) but its *event* path does not — `OnFlagSet` forwards every global flag unfiltered (`HookHandlers.cpp` L115–117). |
| All other `infTable` bits (mostly dialogue/state, many unnamed) | Unclassified | Default proposal W-or-R per bit **pending audit**; dialogue-only bits arguably P/R. |

### 2.3 State the decisions require that does not exist yet
Campaign id, world revision/generation, source participant, schema and mask-table version, Gold Skulltula mode (D-018), shared-mode "consumed" set for Skulltulas, per-player reward-claim records separating completion from claim (D-019, D-020), shared boss-encounter state (D-020; runtime transport not inspected). These are **new fields**, not re-labeled existing ones.

## 3. Existing Anchor behavior vs. confirmed decisions

Verified in `soh/Network/Anchor/` (all line numbers there).

| Decision | Current behavior | Evidence |
|---|---|---|
| D-001, D-017, D-018 | Receiver assigns the sender's whole `Inventory` (items, ammo, equipment, upgrades, quest items, dungeon items, keys, defense hearts, GS tokens) after restoring only bottles and non-bean ammo | `UpdateTeamState.cpp` L217–232 |
| D-001 | Also overwrites `healthCapacity`, `magicLevel/Capacity`, `magic` (refilled), double magic/defense, `bgsFlag`, `swordHealth`, `ship.quest` | L137–146 |
| D-001, D-003 | `GIVE_ITEM` runs `Item_Give` on every teammate; heart pieces/containers raise the receiver's `healthCapacity`/`health`; great-fairy rewards re-given to all | `GiveItem.cpp` L62–88; `HookHandlers.cpp` L118–133, L162–171 |
| D-001 | `UPDATE_BEANS_COUNT` shares bean ammo; snapshot restore excludes beans from "keep local ammo" | `UpdateBeansCount.cpp` L30–37; `UpdateTeamState.cpp` L226–230 |
| D-004 | Pickup claims and unlocked doors already propagate as scene `collect`/`chest`/`swch` flags (`SET_FLAG`) and actors react (`EN_ITEM00` killed when flag set, doors count down). **Gap:** `UPDATE_DUNGEON_ITEMS` and the `Inventory` assignment overwrite each receiver's key count and dungeon item byte, last writer wins | `HookHandlers.cpp` L207–213, L335–349; `UpdateDungeonItems.cpp` L44–45 |
| D-012, D-013 | No Anchor packet carries `dayTime`/`totalDays`/`nightFlag`; `linkAge` is avatar-only | `Packets/` listing; grep of `Network/Anchor` |
| D-014 | Scarecrow song data not synced, but the related event flag 0x9C is OR-merged and event-propagated | `UpdateTeamState.cpp` L179–198; `HookHandlers.cpp` L115–117 |
| D-016 | `sceneFlags.rooms/.floors` not sent (4 words per scene) | `JsonConversions.hpp` L187–193, L205 |
| D-018 | `gsFlags` OR-merged (shared consumption) *and* `gsTokens` overwritten via `Inventory` | L179–198, L232 |
| D-019 | Reward and blue-warp flags OR-merged; no completion-vs-claim distinction | L179–198 |
| D-007 | `clientVersion` is the git commit hash; mismatch → packets silently dropped (except client-state packets); no schema/protocol version; `from_json` requires every key (`j.at`) | `Anchor.cpp` L94–109, `Anchor.h` L116, `JsonConversions.hpp` L215–241 |
| D-010 | Single `UPDATE_TEAM_STATE` snapshot of the whole mapped `SaveContext`; sent on `OnSaveFile` only for `sectionID == 0` | `UpdateTeamState.cpp` L27–110; `HookHandlers.cpp` L109–113 |
| D-011 | Every load while connected sends `REQUEST_TEAM_STATE`; a teammate's full snapshot is applied to live `gSaveContext`; no revision, ack, or checkpoint identity | `HookHandlers.cpp` L87–91, L107; `UpdateTeamState.cpp` L121–315 |
| (consistency) | Local-only exclusion lists differ between paths: collapse timer 0x17 (snapshot) vs 0x36 (event); swordless excluded only in snapshot | `UpdateTeamState.cpp` L163–167; `SetFlag.cpp` L72–75 |

Not inspected: boss-encounter sync (D-020) and `DamagePlayer`, `TeleportTo` packets; `Network.cpp` framing.

## 4. Recommended serialization boundary

**Smallest safe boundary — view serializers, not a struct split.**

1. Keep `gSaveContext` as the single runtime store (§ summary item 2).
2. Add an **ownership table** keyed by field and, for mixed words, by bit mask (`eventChkInf[w]`, `itemGetInf[w]`, `infTable[w]`, `questItems`, `gsFlags`, `randomizerInf`, per-scene flag words). Generate masks from it; version it (`maskVersion`).
3. Implement `SerializeWorld(ctx) → json` / `ApplyWorld(ctx, json)` and the `Player` pair. Each writes only its bits (masked words) and applies only its bits on load. A bit ownership change later is a schema migration, so the mask version belongs in the data.
4. Register **two SaveManager sections**, `world` and `player`, written with base (`saveWithBase`). Add versioned loaders. Existing mechanism: `AddSaveFunction`/`AddLoadFunction` (§1). Metadata (`campaignId`, `worldRevision`, `sourcePlayerId`, `schemaVersion`, `maskVersion`, GS mode) lives in `world`.
5. **Use the same serializers for the Anchor wire.** Replace `UPDATE_TEAM_STATE` with a world-only snapshot; filter `SET_FLAG`/`UNSET_FLAG`/`OnFlagSet` by the ownership table; replace `GIVE_ITEM`/`UPDATE_DUNGEON_ITEMS`/`UPDATE_BEANS_COUNT` with claim events (shared claim record + claimant-only item). One table governs disk and wire.
6. **Physical layout: one file, two sections** (answers `OPEN_QUESTIONS` layout #1 on the evidence). One `WriteFileSafely` rename commits both components, so there is no cross-file ordering problem. Under current D-039, compatible participating WorldStates are merged first; each accepting participant's verified local file then receives only the merged `sections.world`, leaving `player`/`player.local` intact. Two files would need a generation/commit protocol for crash windows; revisit only if file size or iOS sandbox constraints (**[U]**, not examined) require it.

Rejected: splitting `SaveContext` into two in-memory structs (5,824 references / 306 files); reusing the current snapshot packet with filters (it is whole-struct assignment by design).

Risk to test: the `world` serializer applies masked bits into live `gSaveContext` mid-scene; bits that gate loaded actors (switch/clear/collect flags of the current scene) need a scene-reload or live-flag path like `UpdateTeamState.cpp` L171–176 already does for the current scene's `actorCtx.flags`.

## 5. Migration and compatibility

- **Legacy→split:** load legacy `base` unchanged into `gSaveContext` (existing `LoadBaseVersion1–4`; v4 L2072–2246). On the next save, write `world` and `player` sections and stop writing `base`. A new loader prefers `world`/`player` when present. No change to file `version` is required (unknown *section* names are skipped with a warning, L1377–1383).
- **One-time backup before conversion** (`file<N>.pre-split.bak`, written via the safe-write path). Downgrade is unsupported under D-007, so no dual-write mirror is recommended (a stale mirror would be a second source of truth).
- **Mixed words:** each component stores the word masked by its own mask; load ORs both masks into the word. Unclassified bits (§2.2) must have an explicit default, recorded in the mask table, before the first release that writes split saves.
- **`LoadData` default semantics:** a missing key yields zero/default, not "unchanged" (`SaveManager.h` L130–143). New loaders should pass explicit defaults and rely on `InitFile(false)` (L1350) for fields owned by the other component.
- **Anchor `state` JSON:** `from_json` requires all keys; it has no schema version. The new wire format needs an explicit protocol/schema version checked at handshake (D-007) and tolerant parsing (`value()` with defaults) for additive fields.
- **Legacy unversioned `oot_save.sav`:** `ConvertFromUnversioned` runs first (L564–568), then the path above.
- **Rando saves:** deferred (D-021); keep loading them unchanged. `randomizer` section stays as-is; `ship.quest.id` identifies the file type.

## 6. Durability, backup and recovery (D-010, D-011, D-023)

Verified today: atomic temp+fsync+rename (§1); snapshot-copy + ordered single-thread writes; `OnSaveFile` fires only after a successful write. Gaps and recommendations:

1. **World changes persist only on player-initiated saves** (§1 call sites). D-011 needs an explicit checkpoint trigger. `SaveSection` already supports id-addressed partial saves (used by `randomizer_entrance.c`), so a world checkpoint on selected events (key claim/spend, door, boss/story milestone) is feasible. Which events and the maximum loss window are owner questions (`OPEN_QUESTIONS` durability #1–#4).
2. **Cross-component crash ordering.** With one file, writing both sections in one call is atomic. A world-only partial save commits shared change without the matching personal change: for a key *gain* a crash after world-only commit consumes the pickup but loses the key (soft-lock); a key *spend* committed world-only keeps the door open and the key (benign). Recommendation: save both sections together for key claim events; world-only is acceptable for non-gain events. **[U]** — design reasoning, untested.
3. **No last-good backup.** The previous file is replaced by rename. Add `file<N>.prev` (copy before rename) or keep N rotating backups; cost not measured (`sceneTimestamps[8191]` and rando data can be large).
4. **D-023 backup before applying merged progress:** after compatible participant WorldStates have been merged under D-039, copy each accepting participant's whole file to `Save/backups/file<N>-world-r<revision>-<time>.bak` using the safe-write path, then replace only that participant's `sections.world` with the merged result, verify by re-parse, and commit. Rollback = restore `sections.world` from that participant's backup (player section untouched).
5. **Corruption handling is inconsistent:** `LoadFile` renames the file to `.bak`; startup scan leaves it untouched. Align them and, on parse failure, try `.prev` before giving up.
6. **Slot copy/delete:** replace delete-then-copy with copy-to-temp + rename.
7. **Hardening:** parent-directory `fsync` after rename is not performed (minor). Windows/iOS/macOS/Linux storage paths use `GetPathRelativeToAppDirectory`; iOS sandbox behavior **[U]**.
8. **Revision identity:** `worldRevision` monotonic per accepted world change, stored in `world`, enables stale-snapshot detection and idempotent event application; `OnSaveFile` after a successful write is the natural local checkpoint acknowledgment.
9. **Anchor lifetime:** relay/room state is not consulted for recovery; D-039 reconciliation and the D-023 join summary operate on persisted participant `WorldState` sections. Relay-side behavior was not re-inspected (per `REPO_MAP.md`).

## 7. Open items and uncertainty

Owner questions (not blockers to this audit): songs and heart pieces ownership; unique-vs-individual collectible locations beyond Skulltulas and keys; overworld area-arrival bits; local-only puzzle bits (Water/Forest/collapse) and which are shared; beans (shared today, D-001 says ammo is personal); campaign-identity fields for stats (`firstInput`, `fileCreatedAt`); maximum loss window and checkpoint trigger set.

Engineering unknowns: per-bit consumers of unnamed `eventChkInf`/`infTable` bits; whether `floors` alone reveals maps; whether scarecrow flag 0x9C pairs with `scarecrowLongSong`; release-build effect of `assert(false)` in `LoadFile`; the `z_play.c` L2196 save guard; iOS storage constraints; boss-encounter sync (D-020) transport; file size growth of split saves.

## 8. Evidence index

| Finding | Source (pinned commit) | Lines |
|---|---|---|
| Structs, flags, enums | `include/z64save.h`; `include/z64item.h` | z64save.h L64–134, L269–399, L496–909; z64item.h L85–115 |
| Atomic write, file name, ctor sections | `soh/SaveManager.cpp` | L63–102, L126–129, L176–197 |
| Save/load orchestration | `soh/SaveManager.cpp` | L1251–1426, L1447–1498 |
| Legacy loader, `SaveBase` | `soh/SaveManager.cpp` | L2072–2246, L2248–2410 |
| Init, startup meta, copy/delete, C bridge | `soh/SaveManager.cpp` | L551–650, L2489–2509, L2866–2904 |
| `LoadData` defaults, `MaxFiles` | `soh/SaveManager.h` | L130–143, L154 |
| Legacy storage path unused | `soh/OTRGlobals.cpp`; `src/code/z_ss_sram.c` | L2090–2096; L60–73 |
| Section owners | `Enhancements/gameplaystats.cpp`, `randomizer/*_tracker.cpp`, `Speedrun.cpp` | L980–986; L2663/L2201/L687; L455 |
| Save call sites | `z_sram.c`, `z_kaleido_scope_PAL.c`, `z_play.c`, `randomizer_entrance.c`, `z_file_*` | as in §1 |
| Anchor snapshot/JSON | `Network/Anchor/Packets/UpdateTeamState.cpp`, `RequestTeamState.cpp`, `JsonConversions.hpp` | L27–315; L17–35; L187–241 |
| Anchor events and hooks | `HookHandlers.cpp`, `Packets/GiveItem.cpp`, `SetFlag.cpp`, `UnsetFlag.cpp`, `UpdateDungeonItems.cpp`, `UpdateBeansCount.cpp` | L56–414; L20–106; L17–89; L18–115; L16–46; L15–37 |
| Anchor version/active gating | `Anchor.cpp`, `Anchor.h` | L94–109, L231–249; L116 |
| Map room/floor use | `z_map_exp.c`, `z_kaleido_map_PAL.c` | L97, L503, L1131; L127–263 |
| `gSaveContext` footprint | grep over `soh/` | 5,824 lines / 306 files |

## Recommended next task (historical recommendation; TASK-002 is now active)

**TASK-002 — Schema and ownership-mask design RFC, with a read-only round-trip prover.** Produce the ownership table (resolving the §7 owner questions that block classification), the `world`/`player` section schemas with metadata and claim records (§2.3), the mask-versioning rule, and the wire-format outline; then specify a test that loads existing vanilla saves, splits and recombines them, and proves byte-for-byte equality of the recombined `SaveContext` fields. No game-code changes until the RFC is accepted.
