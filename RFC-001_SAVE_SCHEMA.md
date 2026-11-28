# RFC-001 — WorldState / PlayerState Schema and Ownership Masks

**Status:** Draft (TASK-002, checkpoint 1) — not owner-approved; no implementation authorized.
**Source pin:** `PCMan369/Shipwright` · `anchor-ios-networking` · `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only).
**Builds on:** [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) (TASK-001 evidence, cited as *Audit §n*), D-001…D-024, [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md). Decisions are referenced by ID and not restated. **[U]** = not verified in source.

## Section status

| § | Content | Status |
|---|---|---|
| 1 | Ownership table (final) and source ambiguities | **Started** — deltas and ambiguities below |
| 2 | `WorldState` / `PlayerState` schemas, campaign metadata, Skulltula modes, claim records | TODO |
| 3 | Ownership-mask versioning | TODO |
| 4 | Legacy-save migration | TODO |
| 5 | Safe checkpoint behavior | TODO |
| 6 | Read-only round-trip test specification | TODO (see prerequisite) |
| 7 | Recommended next implementation task | TODO |

## 1. Ownership table

### 1.1 Changes from Audit §2 caused by D-024

| Data | Audit §2 | Now | Consequence for the schema |
|---|---|---|---|
| Songs: `questItems` bits 6–0x11; learned-song event bits `eventChkInf` 0x50–0x5B, 0xA9, 0xAC | O | **P, individually claimable** | The teaching location must not be globally consumed; claim is per player. Scarecrow song stays P (D-014). |
| Heart pieces: `questItems` 0x18 and piece count **[U exact mask]**; heart-piece locations | O | **P, individually claimable** | A heart-piece location's chest/collect/`itemGetInf` flag is a *personal claim*, not a shared scene flag. |
| Essential equipment and major rewards (boss heart/rewards, dungeon rewards, boss keys, key-item chests) | M/O | **P, individually claimable** | Same: claim keyed by location, item delivered to the claimant only (D-019). |
| Ordinary unique pickups (most `chest`/`collect`, rupees, small keys per D-004) | W default | **W, globally consumed** unless on the individual-claim list | Needs an explicit **individual-claim location list** (§2). |
| Overworld area discoveries: `worldMapAreaData`; `eventChkInf` 0xA0–0xBA "entered area" | O | **W** | Shared, like D-016 room/floor discovery. |
| Stable puzzle solutions (`swch`, `clear`, mechanisms) | W (with exceptions) | **W** | Exception bits must be re-examined as *stable vs transient* (§1.2 A4). |
| Temporary timers / transient puzzle state | M | **Not campaign progression** | Not written to `world`; collapse-timer bits (Audit §3: 0x17 snapshot vs 0x36 event) fall here **[U confirm each bit is a timer]**. |
| Beans and ammunition | W-shared today | **P** | Remove bean sharing (`UPDATE_BEANS_COUNT`); `BEANS_BOUGHT` P. Planted-bean *scene state* remains a shared mechanism **[U]**. |
| `ship.stats` including `firstInput`, `fileCreatedAt`; `fileMetaInfo`; `global.sav` settings | P/O | **P / local — never copied** | Campaign gets its own `createdAt` in `world` metadata; Anchor's overwrite of stats is a defect. |

### 1.2 Source ambiguities (not guessed; each needs a stated resolution method)

| # | Ambiguity | Why it matters | Resolution method |
|---|---|---|---|
| A1 | Which locations are "essential equipment / major rewards" is **not stored in the save** | The individual-claim list cannot be derived from flags | **Verified:** `soh/soh/Enhancements/randomizer/location_list.cpp` holds `locationTable` with **745** entries (vanilla and MQ), each with check type, scene, actor params, flag and vanilla item (e.g. L155 Kokiri Sword Chest). Types include `RCTYPE_BOSS_HEART_OR_OTHER_REWARD`, `DUNGEON_REWARD`, `BOSS_KEY`, `SMALL_KEY`, `MAP`, `COMPASS`, `SHOP`, `SCRUB`, `ADULT_TRADE`. Proposal: read it as a **data catalogue only** (rando logic stays deferred, D-021) to generate the claim list; owner reviews the generated class per check type. Exact field meanings (`actorParams` vs `flag`) **[U]**. |
| A2 | Unnamed `eventChkInf`/`infTable`/`itemGetInf` bits (Audit §2.2) | Mask table needs a default for every bit | Rule: every bit gets an explicit owner in the table; unaudited bits default **W** for `eventChkInf`, **P** for `infTable` dialogue/state bits **(proposal, labeled)**; bits traced to a consumer replace defaults. Audit task = per-bit consumer trace of `Flags_Get*` callers. |
| A3 | Blue-warp-used and reward-obtained flags conflate completion (W) with claim (P) (D-019) | Late players must claim without redoing the boss | Completion needs a **new** `world` field; derive it from existing boss-room `clear`/`swch` bits and blue-warp flags **[U which bits per dungeon]**. |
| A4 | Water Temple `swch` 0x1C–0x1E and Forest Temple 0x1B are excluded by Anchor as local | D-024: stable solutions shared, transient excluded; a water level is both stable *and* instance-affecting | Per-bit trace of what the bit gates; owner decision if still unclear. |
| A5 | `sohStats.entrancesDiscovered` / `scenesDiscovered` bitsets: "personal statistics" or "area discovery"? | D-024 lists both categories | Proposal: leave in `player` (stats); **world area discovery uses `worldMapAreaData` + entered-area bits** **[U equivalence]**. Owner confirmation. |
| A6 | Frog-song rewards `eventChkInf` 0xD0–0xD6 and other minigame rewards: rupee vs piece-of-heart vs song | Mixed category | Classify per reward item using A1 catalogue once available. |
| A7 | How an *opened chest* is shown when the reward is a personal claim | A shared `chest` bit would hide the chest from others; a personal bit may desync the open-state animation | Design question for §2/§5: claim records are per player; the scene-flag `chest` bit for an individual-claim chest must be **personal** in `player`, not `world` **[U]**. |

## 2–7. To be written

Planned content, in order: schemas (campaign metadata, `worldRevision`, Skulltula mode, claim ledger, individual-claim list, completion records); mask table format and `maskVersion` rules; migration from `base`; checkpoint policy using one atomic file (Audit §4, §6); round-trip test spec; next implementation task.

### 6 prerequisite (recorded now so it is not forgotten)

A real round-trip result requires **real vanilla `Save/file<N>.sav` files** from Ship of Harkinian. None exist in the cloud workspace at the time of this checkpoint (search of the filesystem found only unrelated `.sav` test data from another package). The test will be specified, and a runnable splitter/recombiner may be written as a tool in the planning repo's task scope only if the owner authorizes it; **no pass will be claimed unless it is run on real saves.**
