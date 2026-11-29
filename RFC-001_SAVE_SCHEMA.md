# RFC-001 — WorldState / PlayerState Schema and Ownership Masks

**Status:** Needs review (TASK-002 complete) — design only; not owner-approved; no implementation authorized.
**Source pin:** `PCMan369/Shipwright` · `anchor-ios-networking` · `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only). Paths are under `soh/`.
**Builds on:** [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) (cited *Audit §n*), D-001…D-029, [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md). Decisions and audit findings are referenced, not restated. **[U]** = not verified in source.

## Section status

| § | Content | Status |
|---|---|---|
| 1 | Ownership rules, core personal progression, bit-group table, unresolved register | Written (checkpoint 2) |
| 2 | Schemas | Written |
| 3 | Mask versioning | Written |
| 4 | Legacy migration | Written |
| 5 | Safe checkpoint behavior | Written |
| 6 | Round-trip test specification | Written — **NOT RUN** (see §6) |
| 7 | Next implementation task | Written |

## 1. Ownership

### 1.1 Classes and the sync rule (D-025)

Every persistent bit belongs to exactly one class. The **mask table is an allow-list**: a bit not listed is **U** by construction (`U = ~(W|P|T)` per word), never W.

| Class | Meaning | Stored in | Synced / replaced by world selection |
|---|---|---|---|
| **W** | Shared campaign state | `world` | Yes — only if status is *Traced* or *Named* |
| **P** | Personal progression and claims | `player` | Never |
| **T** | Transient / not campaign progression (D-024) | `player.local` | Never |
| **U** | Unresolved ownership | `player.local`, verbatim | Never; preserved on migration |

Status of a W classification: **Traced** (consumer verified in source), **Named** (source constant name and an owner decision agree), **Provisional** (name or analogy only). **A Provisional W bit is treated as U until verified.** Only W bits can be wrongly shared, so P/T/U misclassification is the safe direction (the bit stays with its owner and is restored on load). Moving a bit between classes is a mask-version change (§3).

### 1.2 Core personal progression (explicit; all **P**)

Fields as stored in `SaveBase` (`SaveManager.cpp` L2248–2410) and `z64save.h`.

| Data | Storage and encoding (verified unless marked) | Notes for the schema |
|---|---|---|
| **Maximum health** | `healthCapacity` (current `health`, `healthAccumulator` also P) | Heart container adds `FULL_HEART_HEALTH` to capacity and health (`z_parameter.c` L2320–2324). `defenseHearts` and `isDoubleDefenseAcquired` P. |
| **Heart containers** | Result is only `healthCapacity`; `ship.stats.heartContainers` is a stat | The *location* (boss heart etc.) is an individually claimable reward (D-024, §1.4). |
| **Heart pieces** | Count 0–3 in `inventory.questItems & 0xF0000000` (`z_parameter.c` L2317; read at `z_player.c` L14039, `code_800EC960.c` L4331). `QUEST_HEART_PIECE` (0x18) is only the shift base (`+4` = bit 28). `ship.stats.heartPieces` is a stat | **Correction to RFC checkpoint 1 / Audit §2.1:** heart pieces are bits 28–31, not bit 0x18. Where the 4th piece rolls into capacity **[U — not located]**. Locations individually claimable (D-024). |
| **Wallet upgrades** | `inventory.upgrades` bits 12–13 (mask `0x3000`, shift 12; `z_inventory.c` L18–25); set by `Inventory_ChangeUpgrade(UPG_WALLET, 1\|2)` (`z_parameter.c` L2068–2079) | Capacities `{99, 200, 500, 999}` (`z_inventory.c` L27–36); tier 3 is rando-only. GS-token-gated wallet follows personal counts (D-018, `eventChkInf` 0xDA–0xDE, §1.3). |
| **Rupees** | `rupees`, `rupeeAccumulator` | Never copied. A rupee *pickup* location is an ordinary unique pickup: the location is consumed in `world`, the amount goes to the claimant. Clamp on load to the player's own wallet capacity **(proposal)**. |
| **Capacity upgrades** | Same `inventory.upgrades` word, 3-bit fields: quiver 0, bomb bag 3, strength 6, scale 9, bullet bag 14, sticks 17, nuts 20 (masks `0x7,0x38,0x1C0,0xE00,0x3000,0x1C000,0xE0000,0x700000`) | Stick/nut/bomb-bag/quiver source locations follow §1.4. Bought-upgrade flags (`itemGetInf` 0x1E/0x1F, `infTable` 0x192/0x193) P. |
| **Ammunition, beans** | `inventory.ammo[]`; `BEANS_BOUGHT` (`z_parameter.c` ~L2310–2314) | D-024 supersedes Anchor bean sharing (Audit §3). Planted-bean scene state: **U** until traced. |
| **Individual equipment** | Owned: `inventory.equipment` (u16; bit = `value + 4*type`, `z64item.h` L5–36, `macros.h` L77–78). Worn: `equips.equipment` (4-bit fields, shifts 0/4/8/12, `z_inventory.c` L24, `macros.h` L74). Per-age loadouts `childEquips`, `adultEquips`; `swordHealth`, `bgsFlag`; `inventory.items[]` (ocarina, bow, hookshot…); magic fields (`isMagicAcquired`, `isDoubleMagicAcquired`, `magicLevel`) | World age is shared (D-013); each player keeps their own loadout per age. Medallions/stones/Gerudo card/Stone of Agony: `questItems` bits 0–5, 0x12–0x16 (Audit §2.1), claimed individually (D-019). |
| **Songs** | `questItems` bits 6–0x11 | Individually claimable (D-024). Scarecrow songs P (D-014). |
| **Dungeon items** | `dungeonItems[]` (boss key 0, compass 1, map 2), `dungeonKeys[]` | D-004, D-017. Unchanged. |
| **Statistics / local metadata** | `ship.stats` (incl. `firstInput`, `fileCreatedAt`), `fileMetaInfo`, `global.sav` | Never copied (D-024). Campaign gets its own `createdAt` (§2). |

### 1.3 Bit-group table (supersedes Audit §2.2 where it differs)

Only differences and decisions are listed; unchanged named groups stay as in Audit §2.2. "Eff." is the effective class today.

| Group | Declared | Status | Eff. | Reason |
|---|---|---|---|---|
| Named story/world mechanism and milestone bits (Audit §2.2 row 1) | W | Named (D-001, D-013) | **W** | Consumer trace of each bit still pending, but name and decision agree. |
| Epona unlock `eventChkInf` 0x18 | W | Named (D-015) | **W** | |
| Ranch sequence 0x10–0x16, 0x1B, 0x6A/0x6B | W | Provisional | **U** | |
| Boss "began battle" 0x70–0x78 | W | Provisional (may be encounter-transient, D-020) | **U** | |
| Blue-warp used `eventChkInf` 0x09, 0x25, 0x37, 0x48–0x4A | W (completion) | Traced as **mixed use** (§1.5 R3) | **U** | The flag is both the one-time reward gate and the completion indicator: `Door_Warp1` sets it and calls `Item_Give` together (`z_door_warp1.c` L525–529 DC, L539–544 Deku, L643–645 Jabu, L749–753 Forest, L768–772 Fire, L786–790 Water), while NPCs and scenes read it as "dungeon done" (`z_en_zl1.c` L96–102, `z_en_heishi2.c` L195–196, `z_en_ossan.c` L531, `z_en_bom_bowl_man.c` L147/L179, `z_en_md.c` L413, `z_en_weather_tag.c` L109, `z_player.c` L10858, dungeon count `z_play.c` ~L310–342). One bit cannot be both shared (completion) and personal (claim); stays U until the split in R3 exists. |
| Reward-obtained `eventChkInf` 0x07, 0x19, 0xC8 | P (claim) | Traced as **mixed use** | **U** | 0x07 is the Deku gate (`z_door_warp1.c` L539–541) but is also read as world progress (`z_bg_treemouth.c` L240, `z_scene_table.c` L1152). 0x19 and 0xC8 setters not located **[U]**. |
| Dungeon-done `randomizerInf` `RAND_INF_DUNGEONS_DONE_SPIRIT_TEMPLE`, `_SHADOW_TEMPLE` | W (completion) | Traced consumer; ownership split pending | **U** | Set in **vanilla** play (`z_door_warp1.c` L806, L824), read `z_play.c` L330–338; their medallion reward gate is the personal `CHECK_QUEST_ITEM` (L803, L821), so these two are already separated from the claim. `_GANONS_TOWER` set only in a randomizer hook (`hook_handlers.cpp` L1890) **[U vanilla]**. |
| Learned-song bits 0x50–0x5B, 0xA9, 0xAC | P | Named (D-024) | **P** | Safe direction; also covers Frog rewards only if confirmed (R6). |
| Scarecrow 0x9C; `swordless` `infTable` 0x1D0 | P | Named (D-014; Audit §2.2) | **P** | Fixes Anchor event-path propagation. |
| GS token rewards 0xDA–0xDE; bought-upgrade bits (`itemGetInf` 0x1E/0x1F, `infTable` 0x192/0x193) | P | Named (D-018, D-024) | **P** | |
| Mask-shop 0x8C–0x8F; Goron City doors `infTable` 0x109; Ruto 0x140–0x147 | P / W / W | Provisional | **U** | |
| `worldMapAreaData` | W | **Traced** (D-024) | **W** | Set on area arrival (`z_scene.c` L473), read by the map screen (`z_kaleido_map_PAL.c` L647, `z_kaleido_scope_PAL.c` L4107/L4143). Resolves the R5 equivalence for this field. |
| `eventChkInf` 0xA0–0xBA "entered area" | W | Named only | **U** | Consumers not traced. |
| `infTable[26]` (0x1A0–0x1AF) dungeon-entrance "discovered" | W | Traced consumer; D-024 reading needs owner confirmation | **U** | Bit `gBitFlags[sceneNum]` set when entering a scene ≤ `SCENE_INSIDE_GANONS_CASTLE_COLLAPSE` (`z_player.c` L10870–10872), read for map entrance icons (`z_map_exp.c` L1021, L1058). Looks like overworld discovery (shared) but is indexed by dungeon scene, so it is held U until the owner confirms. |
| `eventChkInf[11]` 0x800–0x8000, `[10]` 0x2000 (0xBB–0xBF, 0xAD) | — | Traced (cleared in trial-completion cutscene) | **U** | Cleared right after `COMPLETED_*_TRIAL` is set (`z_demo.c` L1225–1260): cutscene-progress markers, **T-candidate**. |
| Unnamed `eventChkInf`, `infTable`, `itemGetInf` bits | — | None | **U** | No blanket default (supersedes the checkpoint-1 default proposal). |
| `sceneFlags[].chest`, `.collect` outside the claim list | W | Named (D-001, D-004, D-024) | **W** | Ordinary unique pickups. |
| `sceneFlags[].chest`, `.collect` **on the claim list** | P | Named (D-024) | **P** | §1.4. |
| `sceneFlags[].rooms`, `.floors` | W | Named (D-016) | **W** | |
| `sceneFlags[].swch` (persisted bits 0–0x1F) | W | **Provisional — cannot be bit-traced from this source (AUD-SW)** | **U** | Switch ids come from actor params in per-room actor lists in ROM-extracted scene data, not in the C tree (`assets/yml/pal_1-0/scenes/nonmq/ydan_scene.yml` L1–10 holds only segment offsets; actors read `params & 0x3F`-style fields, e.g. `z_obj_bean.c` L475/L510). Only literal flags are traceable (next rows). Switch ids ≥0x20 are `tempSwch`, **not persisted** (`z_actor.c` L664–672; saved words `z_play.c` L2056–2063). |
| `sceneFlags[].clear` | W | **Provisional (AUD-SW)** | **U** | Per-room bit (`flag` = room number; `z_actor.c` L758–762; boss actors use `curRoom.num`, e.g. `z_boss_goma.c` L344/L1165). Setters occur on room/boss completion, but it is **not monotonic**: the Forest Temple stalfos rooms unset it for re-fights (`z_bg_mori_bigst.c` L136, L201). `tempClear` is promoted to `clear` in `z_door_shutter.c` L370–371 and `z_en_box.c` L360–367. Also gates chest appearance, shutters, boss rooms (`z_en_box.c` L158). |
| Literal switch flags with verified use | see Reason | Traced (literal) | **U** | **Water Temple `swch` 0x1C–0x1E** (`sceneFlags[5]`, `scene_table.h` L17): mutually exclusive water-level state, re-derived and rewritten at actor spawn (`z_bg_mizu_water.c` L100–131, consts `z_bg_mizu_water.h` L25–27), initial level set by a new file (`SaveManager.cpp` L978, L1146 `sceneFlags[5].swch = 0x40000000`, i.e. 0x1E). It is a *persisted progress state*, so it is not T; whether it is shared is an owner decision (§1.5 R4). **Forest Temple 0x1B**: Poe Sisters set it at fight start and unset it 64 frames later (`z_en_po_sisters.c` L572, L823; read `z_bg_po_syokudai.c` L107); the "elevator" attribution in the Anchor comment (`SetFlag.cpp` L67) has no literal consumer in this tree **[U]**. **Collapse timer**: `0x36` and `0x38` are ≥0x20, i.e. `tempSwch`, never persisted (`z_en_zl3.c` L2592, `z_bg_dy_yoseizo.c` L186/L573, `z_en_bom_bowl_man.c` L312/L352) — **Audit §3's 0x17/0x36 "mismatch" is two different things**: 0x36 is not in the save at all; the persisted bit `0x17` of the collapse scene has no literal consumer **[U]**. **0x14** is set by every boss actor (`z_boss_ganon.c` L361, `z_boss_mo.c` L367, `z_boss_sst.c` L297, `z_boss_fd.c` L190, `z_en_fhg.c` L78); **0x37** is set by Ganon (`z_boss_ganon.c` L1869) and read by Zelda/scene setup (`z_en_zl3.c` L1871, L2495; `z_scene_table.c` L677). Both are encounter/completion-linked (R3): U. |
| `sceneFlags[].unk`; `.collect` payload risk | — | Traced (non-vanilla consumer) | **U** | Vanilla code never uses `.unk` (only `SaveManager.cpp` L918/L2325). The opt-in **Bottle Adventure** restoration reads and writes `.unk` and `.collect` bytes as item IDs (`BottleAdventure.cpp` L226–235, L318–343), so with it enabled `collect` may hold non-flag payload. Co-op must either disable it or treat affected scenes as U **(owner decision; enabling CVar not inspected)**. |
| `gsFlags[6]` | P (+ W consumed set in shared mode) | Named (D-018) | **P** now; W part enabled with mode | §2.3. |
| Frog-song `eventChkInf` 0xD0–0xD6 (index 13, shifts 0–6) | P / W by reward | Traced (`z_en_fr.c` L950–985) | **by bit** | First-time reward: ZL, Epona, Sun, Saria, Song of Time (shifts 1–5) → purple rupee, later blue rupee → **W-consumed ordinary pickup (proposed)**; Storms (shift 6) and Choir (shift 0) → **heart piece → P, individually claimable**. Held **U** until the owner approves the §1.4 table. |
| `randomizerInf` (all bits) | mixed | **Correction:** written by **vanilla** play, not only great fairies | **U** except bits listed in the rows above/below | Vanilla paths set it: trade/inventory mirrors (`z_parameter.c` L2412–2442, L2758, L2774, Nayru's Love L2468), Epona's Song (`z_en_ma1.c` L413), Darunia (`z_en_du.c` L561), shop purchases (`z_en_girla.c` L1076), Biggoron/Cojiro/saw trades (`z_en_go2.c` L603/L634/L1888, `z_en_hs.c` L160, `z_en_toryo.c` L315), generic `pendingFlag` (`z_player.c` L379). Audit §2.1 listed only great-fairy rewards; **that was incomplete**. Per-bit mask needs a pass over `RandomizerInf.h` (R1); until then U. |
| `highScores`, `horseData`, `ship.maskMemory`, `dogParams`, `fw`, `respawn*`, `entranceIndex`, `naviTimer`, `deaths`, `playerName` | P | Audit §2.1 | **P** | |
| `dayTime`, `nightFlag`, `totalDays`, `linkAge` | W | Named (D-012, D-013) | **W** | `bgsDayCount` is tied to `totalDays`: **P** until traced. |
| `cutsceneIndex` | — | Traced (likely transient) | **U** | Overwritten from `nextCutsceneIndex` each scene init (`z_play.c` L433–438), written/read by 36 files, saved at `SaveManager.cpp` L2251. Probably T, but not proven that a saved value is never consumed after load. |

### 1.4 Individual-claim list (AUD-CL result; **proposal for owner review, not active**)

**Catalogue (verified).** `Enhancements/randomizer/location_list.cpp` `locationTable` has **745** entries: `Chest` 305 (294 plain scene-flag chests, 10 with a RandomizerInf check, 1 ItemGetInf), `GSToken` 144, `Base` 203, `Collectable` 34, `HintStone` 40, `OtherHint` 19 (tally by a regex over the file; hint entries are not locations). Argument meanings: `Chest(rc, quest, checkType, [area], actorId, scene, actorParams, flag, shortName, hintKey, vanillaItem, isVanillaCompletion)` builds `SpoilerCollectionCheck(SPOILER_CHK_CHEST, scene, flag)`, i.e. the scene `chest` flag; `Collectable(...)` builds `(SPOILER_CHK_COLLECTABLE, scene, flag)`, i.e. the scene `collect` flag (`location.cpp` L316–365; `location.h` L14–48). Entry example: `RC_KF_KOKIRI_SWORD_CHEST` = `ACTOR_EN_BOX`, `SCENE_KOKIRI_FOREST`, params 1248, flag 0x00, vanilla item `RG_KOKIRI_SWORD` (`location_list.cpp` L155).

**Limits (verified).** (1) The flag of a `Base` entry is a **randomizer** flag in 140 entries (`SpoilerCollectionCheck::RandomizerInf`), 27 use `EventChkInf`, 18 `ItemGetInf`, 4 `InfTable`, 8 `Collectable`, 1 `Chest`, 5 none. Only the last set names the vanilla flag directly, and only ~380 entries (chests, collectables, event/item-get/inf-table checks) give a **vanilla scene/flag pair usable as a claim bit**. The 140 RandomizerInf entries are NPC gifts, trades, shop and scrub items, **not** vanilla flags. (2) **Song-teaching locations are not in the catalogue** (the only song token is `RG_SCARECROWS_SONG`); songs are identified by the learned-song event bits and `questItems` bits 6–0x11 instead (§1.3). (3) The catalogue lists the *vanilla* item per location, which is what the categories below use; counts are of the last `RG_` token per entry.

**Proposed categories (item = vanilla reward; counts from the catalogue).**

| Cat. | Rule | Contents | Claim storage |
|---|---|---|---|
| **A — individually claimable (P)** | D-024, D-026 | Heart pieces (36), heart containers (8; `BOSS_HEART_OR_OTHER_REWARD` type 12), dungeon rewards: stones and medallions (9; type 10), boss keys (11 incl. Ganon's), maps (20) and compasses (20) (D-026), equipment (23: swords, shields, tunics, boots), upgrades: wallet, bomb bag, quiver, bullet bag, strength, scale, magic (22), key-item and gift chests (39: hookshot, bow, hammer, lens, ocarina, arrows, bottles, …), songs (12, by flag), Great Fairy rewards (6 locations in the table; magic/defence/spells; `z_bg_dy_yoseizo.c` L772 sets `itemGetInf[1]`) | `chest`/`collect` scene bit, or the learned/obtained `eventChkInf`/`itemGetInf`/`infTable`, routed to **player** |
| **B — globally consumed (W)** | D-004, D-024 | Rupees (69), ammo and refills (71), **small keys (86 catalogue entries; key is personal, location consumed)**, other ordinary chests/collectables | `chest`/`collect` bit in **world** (but see R7 coupling) |
| **C — Skulltula** | D-018, D-027, D-028 | 144 GS entries | `gsFlags` per mode (§2.3) |
| **U — not classified** | D-025 | Trade/quest-chain items (child and adult trade, 9+ entries) and bottles-by-trade (owner Q5), shop (64), merchant (4), scrub (46) items (purchase/sold-out semantics differ per player), chest-game items (11), Gerudo-fortress keys (4, carpenters), frog rupee/heart rewards until §1.3 row is approved, all 140 `RandomizerInf`-flag entries, blue-warp-gated dungeon rewards (R3) | not routed; flags stay in `player.local`, nothing synced |

Rules:
1. A category-A location's flag is routed to **P**: another player can still open that chest and get their own reward (D-019, D-026).
2. **A location whose reward or ownership is not verified stays U (unsynchronized) and is excluded from the active W and P claim tables until it is classified; it is never silently treated as a globally consumed pickup.**
3. Claim bits are the original scene-flag / `itemGetInf` bits, only routed to `player`, so no new encoding is needed (§2.3).
4. **Chest-flag coupling (R7).** The scene `chest` ("treasure") bit is read by more than the chest actor: `z_en_box.c` L139/L454 (open display; already behind the `VB_CHEST_CONSIDER_CHEST_OPEN` hook), `z_map_mark.c` L143 and `z_lmap_mark.c` L102 (map chest icons), and by **world mechanisms** `z_en_siofuki.c` L92/L213/L245/L264, `z_bg_hidan_curtain.c` L114/L239, `z_item_etcetera.c` L178, `z_item_inbox.c` L42, `z_en_changer.c` L86–215, `z_en_po_relay.c` L148. For a category-A chest, a personal bit gives the right display and map icon per player, but any location feeding one of those mechanisms needs a per-location decision (U until resolved). Personal collectable flags are read by pickup actors (`Flags_GetCollectible`, `z_actor.c`) **[consumer list not enumerated]**.


### 1.5 Unresolved register (verify before any bit moves to W)

| ID | Item | Why | Resolve by |
|---|---|---|---|
| R1 | Unnamed bits: by header definition **82** `eventChkInf`, **354** `infTable`, **24** `itemGetInf` bits have no named macro (counted from `z64save.h`, including index/shift macros; **named is not traced**); `.unk`; `cutsceneIndex` | AUD-BIT: per-bit consumer tracing is **not practical** (raw index users: 106 lines outside save/Anchor/rando code; flag ids also come from ROM-side params). Traced samples are in §1.3 (infTable[26], trial markers, frog bits, `.unk`, `cutsceneIndex`). | **All untraced bits stay U** (D-025); move bits in a new `maskVersion` only when a consumer is traced |
| R2 | Claim-list generation and `Location` argument meanings | **Verified** (§1.4): `Chest`/`Collectable` carry `(scene, flag)`; 140 `Base` entries carry randomizer flags only; songs absent from the catalogue | Owner reviews the §1.4 categories; a later task may generate the table |
| R3 | Completion vs claim for blue-warp/reward flags | **Traced** (§1.3): the `USED_*_BLUE_WARP` bit is both reward gate and completion indicator. Hook points `VB_PLAY_BLUE_WARP_CS` / `VB_GIVE_ITEM_FROM_BLUE_WARP` exist at every `Door_Warp1` site, so the gate can be personalized without editing vanilla logic. Spirit/Shadow already gate on the personal medallion | Needs a new `world.completion` field (derived from `USED_*` and `DONE_*`) plus a personal claim gate; **implementation work**, not an audit |
| R4 | `swch`/`clear` bit-level stability; Water/Forest bits; collapse timer | **Not resolvable bit-by-bit from the pinned source** (ids come from ROM-side actor lists); persisted vs temp split, `clear` non-monotonic (Forest stalfos), Water level = persisted progress, Forest 0x1B = Poe-fight marker, 0x36/0x38 never saved (§1.3) | **Owner choice:** (a) keep `swch`/`clear` U until a runtime observation task logs `(scene, flag)` sets during real play (a hook exists: `Flags_SetSwitch` → `GameInteractor_ExecuteOnSceneFlagSet`, `z_actor.c` L683–687) — recommended; or (b) accept word-level W with an exception register and the residual risk of unknown transient bits |
| R5 | `sohStats` discovery bitsets (`entrancesDiscovered`, `scenesDiscovered`) | Stay P as stats (D-024); `worldMapAreaData` is **Traced W** (§1.3); `infTable[26]` dungeon-entrance bits pending owner confirmation | Owner: confirm that dungeon-entrance "discovered" counts as shared discovery |
| R6 | Frog-song rewards and other minigame rewards | **Traced** (`z_en_fr.c` L950–985): five songs → purple rupee first time (ordinary), Storms/Choir → heart piece (individual) | Approve the per-bit split in §1.3/§1.4; other minigame prizes stay U |
| R7 | Opened-chest display for personal claims | **Traced** (§1.4 rule 4): chest display and map icons can be personal; world mechanisms keyed to the same bit exist (Fire Temple curtain, fire spitters, etc.) | Per-location decision for chests that feed those actors; runtime test later |
| R8 | Map/compass location claimability | Resolved: each participant can claim each location once (D-026) | Closed |
| R9 | 4th heart-piece rollover; planted-bean scene state | **Located**: rollover happens when the text box closes (`z_message_PAL.c` L4667–4672: count nibble 4 → cleared, `healthCapacity` and `health` += `FULL_HEART_HEALTH`, behind `VB_HEARTS_INCREASE_WITH_CONTAINERS`); a save can therefore hold count 4 (P either way). Bean planting reads a param-driven switch flag (`z_obj_bean.c` L475, L510) → **U** | None for the heart piece; bean state stays U |
| R10 | Boss-encounter state transport (D-020) | Not inspected | Later RFC-006 |

## 2. Schemas

Notation: `[N]` fixed array; `mask(x)` = only the bits that the mask table assigns to that component. All masks come from `maskVersion`.

### 2.1 Common header (both sections)

```
schemaVersion: int   // section schema, starts at 1
maskVersion:   int   // ownership table that produced this section (§3)
```

### 2.2 `world` (shared, replaceable; D-010, D-023)

```
world {
  schemaVersion, maskVersion,
  campaign {
    id:           string  // random 128-bit, created once
    createdAt:    int64   // not ship.stats.fileCreatedAt
    quest:        "vanilla" | "mq"   // from ship.quest.id; must match on join
    skulltulaMode: "shared" | "individual"   // D-018; default "individual" (D-027)
    skulltulaModeLockedAtRevision: int | null   // null until first GS claim; then locked (D-028)
  },
  revision:        int    // monotonic, +1 per accepted world change
  sourcePlayerId:  string // who produced this revision (D-002)
  updatedAt:       int64
  clock:  { dayTime, nightFlag, totalDays, linkAge }
  flags:  { eventChkInf[14], itemGetInf[4], infTable[30] }   // each mask(W), words
  scenes: [124] { chest, swch, clear, collect, rooms, floors }  // mask(W) per word
  worldMapAreaData
  gsConsumed: [6]   // shared mode only: locations taken by anyone; empty otherwise
  completion: { <milestoneKey>: revision }   // NEW, optional; depends on R3
}
```

`world` holds no counts, items, rupees, health, equipment or statistics. "W" fields that are still U (§1.3) are **not** in `world`.

### 2.3 `player` (personal, never overwritten by world selection)

```
player {
  schemaVersion, maskVersion,
  playerId:        string  // local, random, stable
  lastCampaignId:  string | null   // for the join summary (D-023); not an authority
  progress {                     // §1.2, stored as in base v4
    health, healthCapacity, healthAccumulator, magic*, isMagicAcquired,
    isDoubleMagicAcquired, isDoubleDefenseAcquired, rupees, rupeeAccumulator,
    swordHealth, bgsFlag, inventory{items,ammo,equipment,upgrades,dungeonItems,
    dungeonKeys,questItems,gsTokens,defenseHearts}, equips, childEquips,
    adultEquips, scarecrow*, horseData, highScores, ...position/respawn/identity fields
  }
  claims {                       // personal claim bits; same encoding as the legacy flags
    scenes: [124] { chest, collect }    // mask(P) = claim-list bits
    flags:  { eventChkInf[14], itemGetInf[4], infTable[30] }   // mask(P)
    gsFlags: [6]                // personal collected set, both Skulltula modes
    randomizerInf: [..]         // mask(P) (vanilla great-fairy rewards only)
  }
  local {                        // never synced; preserved verbatim
    unresolved { <same word layout as flags/scenes, mask(U)> }
    transient  { <same layout, mask(T)> }
  }
  // Not nested here: `ship.stats` is serialized by the sibling `sohStats` section (SaveManager sections below), not by `player`.
}
```

Runtime view: effective `gSaveContext.gsFlags` = `player.claims.gsFlags` in *individual* mode, or `player.claims.gsFlags | world.gsConsumed` in *shared* mode. When a legacy save founds a campaign in shared mode, seed `world.gsConsumed` from that save's existing `gsFlags` (D-029); keep the founder's personal token count in PlayerState.

**Physical layout of non-`base` data.** `ship.stats` (including `firstInput`, `fileCreatedAt`, `heartPieces`, `heartContainers`, `dungeonKeys`; saved at `gameplaystats.cpp` L331–345) is logically player-local and is physically written by the existing `sohStats` SaveManager section (`entrances`/`scenes` are its subsections, `gameplaystats.cpp` L980–985). It is **not** duplicated or nested under `player`. The existing sections `sohStats`, `trackerData`, `itemTrackerData`, `hintTrackerData`, `speedrun` and (rando files only) `randomizer` stay as sibling sections, written and loaded unchanged and copied byte-for-byte by migration. They are never touched by world replacement or the wire. `fileMetaInfo` is derived local metadata and `global.sav` is device settings; both are player-local. Rando files are not split (D-021).

## 3. Ownership-mask versioning

1. The mask table is **data in source**, one immutable table per `maskVersion` (`1, 2, …`). A bit is `(field, word, bit) → {W|P|T}`; everything else is U. The claim-list (§1.4) is part of the table version.
2. **Totality and disjointness** are tested per table: for every field word, `W ∩ P = ∅`, `W ∩ T = ∅`, `P ∩ T = ∅`, `W ∪ P ∪ T ∪ U = all bits` (§6 P1).
3. Both sections carry `maskVersion`. **Load rule:** if the two values differ, or either exceeds the version the build knows, **refuse to apply that save, leave the file untouched, and show "requires a compatible build, or explicit recovery". Do not fall back to `.prev` automatically** (§5.3–5.4). This replaces `assert(false)` behavior for unknown versions **[U release-build effect]** (Audit §1) and implements D-007 for saves.
4. **Reclassification** (e.g. U→W after tracing) = new `maskVersion` + a pure function `Remap(old → new)` that moves the affected bits between `world` and `player.local` on load. Remaps never invent bits: they only move existing ones. Because W is shared, remapping U→W on a participant's own save is local; it only influences others after the next accepted world revision.
5. `schemaVersion` changes (structure) are separate from `maskVersion` (meaning). Loaders are tolerant: missing key → explicit default; unknown key → preserved in memory and re-written **[U — SaveManager passes unknown keys through only in whole sections; per-key passthrough needs design]**.
6. The wire format reuses the same two versions in the handshake (D-007, Audit §5). Mismatch → no snapshot is applied.

## 4. Legacy-save migration

Detection: `sections.base` present and no `world`/`player` → legacy; `world` and `player` both present → split (any `base` ignored); exactly one → damaged (recover per §5). `randomizer` files (`fileType` rando) are **not split** (D-021) and cannot join a co-op campaign.

Order (all in memory first, original file untouched until the final rename):

1. **Backup.** Write `file<N>.pre-split.bak` via the safe-write path and verify by re-parse (Audit §5). Skip if it already exists.
2. **Load** `base` with the existing versioned loaders into `gSaveContext` (Audit §5). Nothing in the legacy path changes.
3. **Split** with mask table v1: `player`, `world`, and `player.local` (U/T bits, verbatim). `world.campaign` is created: new `id`, `createdAt` = `ship.stats.fileCreatedAt` if present, else migration time (**proposal**); `revision = 0`; `quest` from `ship.quest`; `skulltulaMode` default `individual` (D-027) unless the group chose otherwise; `gsConsumed` is **empty in individual mode**, and in **shared mode** is initialized from the founder's existing `gsFlags` while the founder's `gsFlags` and token count stay in `player` (D-029).
4. **Self-check in the same process before commit:** recombine and compare against the loaded image (the §6 identity check on live data). On any mismatch **abort the conversion, keep the legacy file, log, and continue playing in legacy format.**
5. **Commit** with `WriteFileSafely` as one file containing both sections (Audit §4). Preserve all non-`base` sections byte-for-byte.
6. **Startup scan must change:** `StartupCheckAndInitMeta` / `InitMeta` read `sections["base"]["data"]` (`SaveManager.cpp` L694–723, including `deaths`, `playerName`, `healthCapacity`, `questItems`, inventory, `rupees`, `randomizerInf` for rando). A split file has no `base`; the existing `try/catch` would **hide the slot as invalid** (L691–693 comment). The split loader must feed the same `fileMetaInfo` from `player`/`world` — an additional required change not in Audit §5.
7. No dual-write; downgrade unsupported (D-007). The `.pre-split.bak` is the recovery path.

Equality contract for "no loss": after migration, recombined `base.data` equals the original `base.data` for every field in the persistent field list (§6); `world ⊕ player ⊕ local` is exactly the original image.

**World replacement (D-002, D-023):** (1) backup whole file (`Save/backups/…`), (2) replace only `world` with the selected one, **not** `player` or `player.local`, (3) verify by re-parse, (4) commit; rollback restores `world` from the backup. Applying a `world` must not carry the source's P/T/U bits (by construction: they are not in it).

## 5. Safe checkpoint behavior

Builds on Audit §6; only rules added or made precise.

1. **Always write both sections together** in one `WriteFileSafely`. A world-only save is allowed only for an event with **no personal-state effect** (e.g. a switch or door change by itself). Any event that changes both components is one atomic write of both: key claim (consumed location + personal key), **key spend (personal key count decreases + shared door state changes)**, pickup, reward, song, heart piece, equipment. This avoids both crash windows: consumed-but-not-received and door-open-but-key-still-held (Audit §6.2, corrected: a key spend is not world-only).
2. **Verify before rename:** serialize, re-parse the bytes in memory, run the §6 identity check against the live image; only then rename. A failed check writes nothing and reports an error rather than a silently bad file.
3. **Keep last good:** rotate `file<N>.prev` (copy of the previous file before rename; Audit §6.3). Recovery order applies **only when the current file is demonstrably corrupt or truncated** (JSON parse failure, or a section that fails the in-file checks of §5.2): current → `.prev` → `.pre-split.bak`. A file that is merely newer or unsupported is never "recovered" automatically.
4. **Version failures are not corruption:** an unknown or mismatched `maskVersion`/`schemaVersion` leaves the file untouched (no `.bak` rename, no automatic `.prev` fallback, no overwrite). The user must run a compatible build or choose an explicit recovery action (e.g. restore `.prev` or `.pre-split.bak` by name). Only a JSON parse failure or truncation follows the corrupt-file path (Audit §6.5, to be aligned with the startup scan).
5. **Revision rules:** `world.revision` increments only on an accepted world change; applying a world with revision ≤ current is a no-op (idempotent); unknown-higher revision from a different `campaign.id` follows the join flow (D-023), not silent merge.
6. **U/T are never touched** by world apply, wire apply or Anchor handlers; they are written back exactly as loaded.
7. **Trigger set and acceptable loss window are owner decisions** (OPEN_QUESTIONS Durability #1–#4) and are not settled here.

## 6. Read-only round-trip test (specification only)

**Status: NOT RUN.** Per owner instruction (checkpoint 2) this RFC does not request save files and no splitter script exists. No result is claimed. The test below is the acceptance spec for the implementation task (§7).

**Inputs (when run):** real vanilla `Save/file<N>.sav` files copied to a scratch directory (originals are never opened for writing); a mask table version. Suggested coverage: new file, early, mid, late game, MQ, many Gold Skulltulas/heart pieces, an Anchor-era save, empty slots. **Synthetic fixtures** built from the `SaveBase` field list may be used for P1, P3, P5, P6 logic but are labeled synthetic and **do not satisfy P2/P8**.

**Persistent field list** = everything `SaveBase` (L2248–2410) writes, plus untouched sections; excludes the R-class runtime fields and `global.sav`.

| ID | Property | Pass criterion |
|---|---|---|
| P1 | Table totality/disjointness (§3.2) | Holds for every word/bit; needs no saves |
| P2 | Round-trip identity | `Recombine(Split(base)) == base` (deep JSON equality of `sections.base.data`, key order ignored) for every real save |
| P3 | Idempotence | `Split(Recombine(Split(x))) == Split(x)` |
| P4 | U/T preserved | Every bit outside W∪P is in `player.local` and recombines exactly; no U/T bit appears in `world` |
| P5 | World replacement | Replace `world` of A with `world` of B: `player` and `player.local` of A byte-identical; recombined W bits equal B's; P/T/U bits equal A's |
| P6 | Order independence | Applying `player`, `world`, `local` in any order yields the same image |
| P7 | Other sections | `randomizer`, `sohStats`, trackers unchanged byte-for-byte |
| P8 | Crash/recovery | For a truncated/partial output at each write step, load either yields the old valid image or recovers from `.prev` (corrupt/truncated only); never a partial image. An unsupported-version file is left untouched with no fallback (see P10) |
| P9 | Metadata | `fileMetaInfo` derived from the split file equals that derived from the original (covers §4 step 6) |
| P10 | Version refusal | Unknown or mismatched `maskVersion` loads nothing and leaves the file bit-identical |

Reporting rule for the implementation task: results are listed per save file and property; any property not run is reported as not run.

## 7. Recommended next implementation task

**TASK-003 — Offline mask table v1 and split/recombine validator** (no game code). Deliverables: the mask table v1 as data (W/P/T allow-list from §1.2–1.3 with the status column; everything else U), the claim-list generator from the location catalogue (or an empty claim list if AUD-CL is not finished — the table stays valid because claim bits then remain W-consumed, which is the safe pre-claim default), a pure `Split`/`Recombine`/`ReplaceWorld` library operating on the JSON save format, and a test runner implementing P1–P10 (synthetic fixtures first; real saves whenever the owner supplies them). Requires an owner-approved location (planning repo `tools/` or a new repo) because the Shipwright pin is read-only.

Run in parallel as audit-only tasks (no code): **AUD-BIT** (R1, R3, R9), **AUD-SW** (R4), **AUD-CL** (R2, R6, R7). The U-class makes TASK-003 safe to start without them: unresolved bits are preserved, not shared. Only after TASK-003 passes P1–P10 on real saves should a later task integrate the sections into `SaveManager` and rewrite the Anchor snapshot/event filters.

Owner review still needed: individual-claim list (§1.4), checkpoint trigger set and acceptable loss window (OPEN_QUESTIONS Durability #1–#4). D-026…D-029 settle map/compass claimability, Skulltula default/lock behavior, and legacy seeding.
