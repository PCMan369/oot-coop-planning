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
| Blue-warp used 0x09, 0x25, 0x37, 0x48–0x4A; reward obtained 0x07, 0x19, 0xC8 | W/P mixed | Unresolved (§1.5 R3) | **U** | Completion and claim are not separable in current flags (D-019). |
| Learned-song bits 0x50–0x5B, 0xA9, 0xAC | P | Named (D-024) | **P** | Safe direction; also covers Frog rewards only if confirmed (R6). |
| Scarecrow 0x9C; `swordless` `infTable` 0x1D0 | P | Named (D-014; Audit §2.2) | **P** | Fixes Anchor event-path propagation. |
| GS token rewards 0xDA–0xDE; bought-upgrade bits (`itemGetInf` 0x1E/0x1F, `infTable` 0x192/0x193) | P | Named (D-018, D-024) | **P** | |
| Mask-shop 0x8C–0x8F; Goron City doors `infTable` 0x109; Ruto 0x140–0x147 | P / W / W | Provisional | **U** | |
| "Entered area" 0xA0–0xBA; `worldMapAreaData` | W | Named (D-024: overworld discoveries shared) | **W** | Equivalence with the map-screen "area arrival" is **[U]**. |
| Unnamed `eventChkInf`, `infTable`, `itemGetInf` bits | — | None | **U** | No blanket default (supersedes the checkpoint-1 default proposal). |
| `sceneFlags[].chest`, `.collect` outside the claim list | W | Named (D-001, D-004, D-024) | **W** | Ordinary unique pickups. |
| `sceneFlags[].chest`, `.collect` **on the claim list** | P | Named (D-024) | **P** | §1.4. |
| `sceneFlags[].rooms`, `.floors` | W | Named (D-016) | **W** | |
| `sceneFlags[].swch`, `.clear` | W | **Provisional** — bit-level stable-vs-transient not traced | **U** | Requires audit item AUD-SW (§1.5 R4); until done, door/puzzle sharing is not enabled by the mask. |
| Known transient: collapse timer (0x17 / 0x36 split, Audit §3), Water Temple swch 0x1C–0x1E, Forest Temple 0x1B | T | Named (Anchor exclusion list; D-024) | **T** | Each bit's consumer **[U]**. |
| `sceneFlags[].unk` | — | None | **U** | |
| `gsFlags[6]` | P (+ W consumed set in shared mode) | Named (D-018) | **P** now; W part enabled with mode | §2.3. |
| `randomizerInf` vanilla great-fairy rewards | P | Named (Audit §2.1) | **P** | Other `randomizerInf` bits: **U**; rando is deferred (D-021). |
| `highScores`, `horseData`, `ship.maskMemory`, `dogParams`, `fw`, `respawn*`, `entranceIndex`, `naviTimer`, `deaths`, `playerName` | P | Audit §2.1 | **P** | |
| `dayTime`, `nightFlag`, `totalDays`, `linkAge` | W | Named (D-012, D-013) | **W** | `bgsDayCount` is tied to `totalDays`: **P** until traced. |
| `cutsceneIndex` | — | Unresolved | **U** | Audit §2.1: ties to story state. |

### 1.4 Individual-claim list

D-024 requires a claim list ("explicitly classified as individual rewards"); the save does not contain it (Audit §7). **Source of truth: a generated, versioned table of `(scene, check type, flag)` entries**, derived from `Enhancements/randomizer/location_list.cpp` `locationTable` (745 vanilla + MQ entries; check types include `BOSS_HEART_OR_OTHER_REWARD`, `DUNGEON_REWARD`, `BOSS_KEY`, `SMALL_KEY`, `MAP`, `COMPASS`, `SHOP`, `SCRUB`, `ADULT_TRADE`) used **as a data catalogue only**; no rando logic (D-021). Field semantics of the `Location::Chest(...)` arguments are **[U]** — verifying them is the first step of the audit item AUD-CL.

Rules:
1. A claim-list location's chest/collect/`itemGetInf` bit is routed to **P** (a *personal claim*): another player can still open that chest and get their own reward (D-019).
2. Default membership proposal for review (owner-editable table): songs, heart pieces, heart containers, dungeon rewards (medallions/stones), boss keys, bottles, trade items, equipment items (swords, shields, tunics, boots, bags, wallets, quivers, strength/scale), key-item chests (ocarina, bow, hookshot, etc.). Rupee, ammo and small-key pickup locations are W-consumed (D-004, D-024). **A location whose reward or ownership is not verified stays U (unsynchronized) and is excluded from the active W and P claim tables until it is classified; it is never silently treated as a globally consumed pickup.** Where one location can yield an ordinary or an individual reward by context, the table decides, and an undecided entry is U.
3. Small keys follow D-004 (W-consumed location, P key). Maps and compasses and their reward locations are personal/individually claimable (D-026); each participant can claim the same location once.
4. Claim bits are the original scene-flag / `itemGetInf` bits, only routed to `player`, so no new encoding is needed (§2.3).

### 1.5 Unresolved register (verify before any bit moves to W)

| ID | Item | Why | Resolve by |
|---|---|---|---|
| R1 | Unnamed `eventChkInf`/`itemGetInf`/`infTable` bits; `sceneFlags.unk`; `cutsceneIndex` | No consumer trace | AUD-BIT: trace `Flags_Get*/Set*` and `GET_*_FLAG` callers per bit; move bits to W/P/T in a new `maskVersion` |
| R2 | Claim-list generation and `Location` argument meanings | A1 | AUD-CL |
| R3 | Completion vs claim for blue-warp/reward flags | New world completion field needed (D-019, D-020) | AUD-BIT + design per dungeon |
| R4 | `swch`/`clear` bit-level stability; Water/Forest bits; collapse timer | Transient vs stable | AUD-SW; owner decision where still ambiguous |
| R5 | `sohStats` discovery bitsets (`entrancesDiscovered`, `scenesDiscovered`) | Stats vs area discovery | Kept in P as stats (D-024 "personal statistics"); area discovery uses `worldMapAreaData`/0xA0–0xBA |
| R6 | Frog-song rewards 0xD0–0xD6 and other minigame rewards | Mixed reward kinds | Classify by reward item once R2 exists |
| R7 | Opened-chest display for personal claims | A claim-list `chest` bit is personal, so a chest shows opened only for the claimant. Whether any actor logic assumes a shared bit **[U]** | Part of AUD-CL; runtime test later |
| R8 | Map/compass location claimability | Resolved: each participant can claim each location once (D-026) | Closed |
| R9 | 4th heart piece rollover site; planted-bean scene state | Not located | AUD-BIT |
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
