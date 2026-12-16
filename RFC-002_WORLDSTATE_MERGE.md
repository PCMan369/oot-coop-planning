# RFC-002 — Session-Start WorldState Merge and Joining Confirmation

**Status:** Needs review — owner-approved policies are recorded in D-039 and D-053–D-073. The paper-only field merge contract is consolidated in [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md). The complete scene-to-area/time-behavior map, semantic milestone inventory, exact claim/schema encoding, and other technical gates remain open. This is not implementation approval.  
**Date:** 2026-12-13 · **Source pin:** PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488  
**Scope:** Session start/resume reconciliation for vanilla co-op campaigns  
**Related:** D-001, D-010–D-013, D-016–D-023, D-030, D-034, D-039, D-053–D-065; RFC-001; SESSION_STATE_MODEL.md

## 1. Goal

When a campaign starts or resumes, combine the compatible saved WorldState from every participant who intends to join. Preserve the greatest valid shared progress across those saves without selecting one participant's complete snapshot as authoritative.

Each participant keeps their own PlayerState and local U/T data. A participant reviews the proposed result before their local WorldState is replaced.

This RFC describes the intended player-facing behavior and the design constraints for a future implementation. It does not authorize code changes.

## 2. Non-negotiable requirements

1. Ordinary session reconciliation accepts only snapshots belonging to the same compatible campaign. A different campaign identity may contribute only through the separate, explicit cross-campaign merge/import flow in §3; it is never silently treated as the same campaign.
2. Every final participant contributes their compatible saved WorldState. No host, coordinator, newest timestamp, or highest revision selects a winning snapshot.
3. Merge rules are field-specific. Numeric maximum and bitwise OR are not blanket merge rules.
4. Preserve all valid, independently shareable progression, including partial dungeon/story milestones.
5. Never copy another participant's PlayerState, personal reward ownership, or local U/T data.
6. A participant who declines is excluded from the final roster and merge inputs. Recalculate, then obtain fresh acceptance from the remaining participants.
7. Required unresolved conflicts block session startup. Do not silently substitute a snapshot or mutate saves while reconciliation is provisional.
8. Once the final group accepts, back up each target save and apply only the merged WorldState.
9. Anchor is transport/coordination infrastructure, not the durable campaign database or an authoritative source of the pre-session world.
10. The existing split-format SaveManager write refusal must remain intact until a separately authorized split-aware write path exists. This RFC does not authorize Checkpoint 5 or any workaround.

## 3. Compatibility and participation

Before ordinary same-campaign reconciliation, validate at minimum:

- Campaign identity.
- Quest identity (vanilla versus Master Quest).
- World/Player schema compatibility.
- Ownership-mask compatibility.
- Campaign-rule compatibility, including locked campaign settings such as Gold Skulltula mode.
- Multiplayer/game protocol compatibility.

A different campaign identity is not an ordinary compatibility match. It may be included only when a player deliberately starts the cross-campaign merge/import flow, selects the named source and destination campaigns, reads a clear warning that shared progress in the other campaign may change, and explicitly confirms. The destination campaign keeps its identity. Preserve an untouched, separately selectable backup of the pre-merge source campaign/save before applying changes. Do not silently combine unrelated campaign identities (D-062).

Quest, schema, mask, campaign-rule, or protocol mismatches remain incompatible with automatic merging unless a separately reviewed compatibility path proves them safe. A lower revision or older checkpoint from the same compatible campaign is not, by itself, a reason to reject a snapshot: it may contain unique valid progress and remains a merge input when that participant is joining.

Campaigns need a human-readable display name in addition to their stable identity. Show source/destination names anywhere a cross-campaign merge is offered.

The final roster is the set of participants who confirm joining. Collection and review are provisional until that set is settled.

## 4. Field-level merge policy

The merge engine must operate on the meaning of each field or related field group, not on the shape or numeric value alone.

| State category | Required behavior |
|---|---|
| Verified monotonic story/unlock milestones | Combine only individually approved milestones whose meaning is permanently achieved. Use set union only for those named entries. |
| Dungeon and story progress | Preserve independently meaningful progress. Use named semantic milestones, not a whole-dungeon completion boolean. The currently safe legacy baseline is narrower than the intended final feature; see §4.1. |
| Room/floor exploration | Union approved room/floor discoveries. This does not grant personal maps or compasses. |
| Approved world discoveries | Union only the approved world-map arrival bits and other specifically approved monotonic W bits in the v1 mask. |
| Approved unique pickup locations | Apply only the explicit D-031 claim-list entries. All other chest/collect flags remain U. |
| Water Temple water level | One shared, mutually exclusive state represented by the F1/F2/F3 level. Same level agrees; differing levels require conflict resolution. Never OR the three bits. |
| Area-specific time/day-night | One active clock per occupied logical area. Same-area disagreement is a mutable conflict; different-area clocks coexist. Do not compare time values from different areas. |
| Sun's Song | One idempotent day/night transition scoped to the current area. Other areas are unaffected. |
| Campaign age/time travel | One campaign-wide age. The Temple of Time transition uses the optional magical-teleport prompt in D-061. |
| Personal progression and claims | Never merge into WorldState: inventory, currency, health, equipment, keys, personal maps/compasses/boss keys, songs, personal Skulltula claims/tokens, and individually claimable rewards remain with their owner. |
| U/unclassified or unsupported data | Preserve locally. Unknown fields and unclassified flags are never inferred to be shared. |

### 4.1 Partial dungeon progress and source-backed milestone boundary

A dungeon may contain several independently meaningful shared milestones. The merge must retain distinct verified milestones even when no participant has completed the entire dungeon. A participant opening one route or finishing one stable mechanism must not erase another participant's different valid contribution.

**What is safely shareable in the current v1 ownership model**

| Existing source data | Current treatment | Merge rule |
|---|---|---|
| `sceneFlags[].rooms` and `.floors` | Approved W discovery state (D-016 / RFC-001) | Set union. These are discoveries, not personal map/compass ownership. |
| `worldMapAreaData` | Approved W arrival/discovery state (D-024 / D-032) | Set union. |
| `infTable[26]` dungeon-entrance discovery bits | Approved W (D-032) | Set union. Related SoH discovery statistics remain personal. |
| `sceneFlags[].chest` / `.collect` | W or P only for explicit claim-list entries; all other entries U | Apply only the individual claim-list classification and its W/P semantics. |
| Water Temple `sceneFlags[5].swch` bits 0x1C–0x1E | W, but one mutually exclusive level (D-030 / D-056): F1=0x1C, F2=0x1D, F3=0x1E | Decode to one level; never bitwise-union. The actor canonicalizes these flags when initialized ([actor](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Bg_Mizu_Water/z_bg_mizu_water.c#L26-L131), [constants](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Bg_Mizu_Water/z_bg_mizu_water.h#L25-L27)). |
| Forest Temple `swch` 0x1B | T | Never persist or merge as WorldState. |
| All other persisted `swch` bits | U | Preserve locally; no automatic sharing. |
| All `clear` bits | U | Preserve locally; no automatic sharing. |
| `sceneFlags[].unk` and unclassified chest/collect data | U | Preserve locally. |
| `randomizerInf` | U in mask v1 | Preserve locally; do not merge raw values. |

The source makes the conservative boundaries necessary (see [`z_actor.c` clear-flag setters](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_actor.c#L760-L787), [Forest Stalfos reset](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Bg_Mori_Bigst/z_bg_mori_bigst.c#L115-L155), [room-clear chest gate](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_En_Box/z_en_box.c#L145-L170), and [room/floor discovery writes](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_map_exp.c#L490-L510)).
- `Flags_SetClear` and `Flags_UnsetClear` both exist. The Forest Temple Stalfos sequence explicitly clears and sets a room-clear flag again so an encounter can repeat; room-clear state is also used to control chest appearance. It is not a permanent completion ledger.
- Scene switch flags drive many unrelated actor mechanisms. D-030 deliberately leaves them U except the Water Temple level and Forest Temple transient flag.
- Chest and collectible flags can be coupled to mechanisms or rewards. D-031's explicit claim list is the only approved sharing list; no category-wide default is allowed.

**Blue-warp / boss-reward audit**

The existing legacy flags do not provide a clean, uniform split between shared boss completion and a personal reward claim:

| Dungeon | Existing legacy marker/path | Why it is not a raw merge input |
|---|---|---|
| Deku Tree | `eventChkInf` 0x07 is the obtained/reward gate; 0x09 is also set on the blue-warp path | 0x07 is read as both a reward gate and world progress; the completion/reward relationship is mixed. |
| Dodongo's Cavern | `eventChkInf` 0x25 | The same flag gates the blue-warp sequence, is set by it, and gates the Goron Ruby reward path. |
| Jabu-Jabu | `eventChkInf` 0x37 | Set during a path whose blue-warp condition is unconditional; it is coupled to the Zora Sapphire reward sequence. |
| Forest Temple | `eventChkInf` 0x48 | Same used flag is the blue-warp gate/set and the medallion reward path. |
| Fire Temple | `eventChkInf` 0x49 | Same used flag is the blue-warp gate/set and the medallion reward path. |
| Water Temple | `eventChkInf` 0x4A | Same used flag is the blue-warp gate/set and the medallion reward path. |
| Spirit Temple | `RAND_INF_DUNGEONS_DONE_SPIRIT_TEMPLE` | The reward trigger checks the participant's personal Spirit Medallion; the done bit is in `randomizerInf`, which is U in mask v1. |
| Shadow Temple | `RAND_INF_DUNGEONS_DONE_SHADOW_TEMPLE` | Same issue as Spirit Temple; the done bit is in `randomizerInf`, which is U in mask v1. |
| Ganon's Tower | `RAND_INF_DUNGEONS_DONE_GANONS_TOWER` | The audited setter is a Randomizer hook, not a vanilla completion marker. Randomizer is out of scope. |

Source: pinned `z_door_warp1.c` blue-warp branches and `z64save.h` event-flag definitions. The per-dungeon reward-gate table is also recorded in RFC-001 §1.5 R3. See [Deku/Dodongo/Jabu](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Door_Warp1/z_door_warp1.c#L523-L645), [Forest/Fire/Water/Spirit/Shadow](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Door_Warp1/z_door_warp1.c#L747-L826), [flag definitions](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/z64save.h#L510-L565), and [RandomizerInf entries](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Enhancements/randomizer/randomizerEnums/RandomizerInf.h#L14-L18).

**Recommended schema direction (technical proposal): semantic milestone ledger**

Use the optional RFC-001 `world.completion` field as a set of stable, named shared milestone IDs, separate from raw legacy flags and from each player's personal reward claims. Candidate IDs include `dungeon.<id>.boss_defeated` and individually audited puzzle/mechanism milestones. A milestone is union-mergeable only after its source event is proven monotonic and shared. Store provenance separately from milestone membership; the revision number is not a progress score.

- The shared boss-defeated event is recorded once in WorldState.
- Each participant's stone/medallion or other personal reward claim remains in PlayerState.
- A late participant can receive their personal reward from the already-defeated shared boss without replaying the boss encounter.
- Partial puzzle progress requires its own named milestone only after the exact actor, flag, reset behavior, and reward/mechanism coupling have been traced.

**Legacy migration rule:** do not derive a shared milestone by OR-ing the existing blue-warp flags or all `randomizerInf` bits. Existing combined/ambiguous flags stay local under mask v1. A future migration may derive a specific milestone only through a reviewed, versioned, per-dungeon converter that separates the completion event from the personal reward. Any ownership reclassification requires a new immutable `maskVersion`; do not edit v1 in place.

**Current coverage limit:** v1 safely merges exploration discoveries, approved claim-list locations, world-map arrivals, and the Water Temple's explicit state. It does not yet safely merge arbitrary partially solved dungeon mechanisms. The semantic ledger is the path to that feature; its full per-dungeon and per-puzzle ID list is still required before runtime implementation.

### 4.2 Clock, logical area mapping, and age behavior

D-012 is amended by D-053 and D-054: time is shared inside a gameplay area, not globally across the whole campaign.

**Source model at the pinned revision**
- `SaveContext` contains one active `dayTime` and a derived `nightFlag`; there is no built-in per-area clock array ([`z64save.h`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/z64save.h#L286-L290)).
- `Scene_CommandTimeSettings` applies a scene's time settings and its `timeIncrement`. Rooms within one loaded scene share that scene's environment/time context ([`z_scene.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_scene.c#L351-L377)).
- The environment advances the active clock using that scene's configured increment and applies SoH's faster-at-night behavior ([`z_kankyo.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_kankyo.c#L932-L955)).
- Sun's Song already distinguishes scenes where time advances from scenes where time is frozen and uses different transition behavior ([`z_parameter.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_parameter.c#L7042-L7105)).
- The scene table and entrance table identify day/night/era variants as distinct scene IDs routed as alternatives for the same named outdoor locations: [Market entrance](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/scene_table.h#L39-L49) / [entrances](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/entrance_table.h#L85-L88), [back alley and market square](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/entrance_table.h#L147-L150), [market square entrances](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/entrance_table.h#L235-L239), [Temple of Time exterior](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/entrance_table.h#L458-L461), and [Castle Courtyard Guards](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/scene_table.h#L81-L86) / [entrances](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/include/tables/entrance_table.h#L170-L173)).

**Scene, room-instance, and logical-area inventory**

The pinned retail scene table contains 101 entries (`0x00–0x64`); source marks `0x65–0x6D` debug-only. The complete row-by-row inventory is in [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md). Five explicit day/night/era scene families are confirmed as alternative representations of the same named gameplay space:

| areaId | Scene IDs grouped into this area |
|---|---|
| `market_entrance` | `SCENE_MARKET_ENTRANCE_DAY`, `SCENE_MARKET_ENTRANCE_NIGHT`, `SCENE_MARKET_ENTRANCE_RUINS` |
| `market_back_alley` | `SCENE_BACK_ALLEY_DAY`, `SCENE_BACK_ALLEY_NIGHT` |
| `market_square` | `SCENE_MARKET_DAY`, `SCENE_MARKET_NIGHT`, `SCENE_MARKET_RUINS` |
| `temple_of_time_exterior` | `SCENE_TEMPLE_OF_TIME_EXTERIOR_DAY`, `SCENE_TEMPLE_OF_TIME_EXTERIOR_NIGHT`, `SCENE_TEMPLE_OF_TIME_EXTERIOR_RUINS` |
| `castle_courtyard_guards` | `SCENE_CASTLE_COURTYARD_GUARDS_DAY`, `SCENE_CASTLE_COURTYARD_GUARDS_NIGHT` |

The five families contain 13 original scene IDs (3 + 2 + 3 + 3 + 2) and become five logical-area buckets. The correct provisional scene-level count is **101 − 13 + 5 = 93**. The other scene IDs receive a provisional separate `scene:<SCENE_ENUM>` identity unless source evidence establishes a shared gameplay space. This is not a final count of logical areas. A scene can be reused for multiple physically separate instances. In particular, `SCENE_GROTTOS` has 14 room assets and 14 entrance spawn slots; one `scene:SCENE_GROTTOS` clock could wrongly combine players in different grottoes. `SCENE_LON_LON_BUILDINGS` and `SCENE_WINDMILL_AND_DAMPES_GRAVE` also have multiple rooms and multiple entrance spawn slots. `SCENE_TREASURE_BOX_SHOP` has multiple rooms whose connectivity/layout role must be checked. The catalogue flags these cases; exact spawn-to-player-entry-to-room mapping and room connectivity are not yet extracted.

**Room and alternate-header time settings matter.** The pinned room loader calls `Scene_ExecuteCommands` on a newly loaded room ([`z_room.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_room.c#L617-L625)). The generic `Scene_CommandTimeSettings` handler can set `dayTime` from fixed hour/minute bytes and set the current room's `timeIncrement` from its speed byte ([`z_scene.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_scene.c#L354-L377)). In the pinned SoH handler, a speed byte of `0xFF` sets `timeIncrement` to **zero**; it is not a “leave the prior rate alone” operation. Scene and room alternate headers are selected from `sceneLayer` by the same command path ([`z_scene.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_scene.c#L421-L465)). Independent retail ROM-format research also identifies command `0x10` as a room-header time command in the 101-scene / 388-room OoT US 1.0 census ([format notes](https://github.com/DSLL32/nviewer/blob/700432e9bf368caebbe3150e86e987e246c851a8/docs/OCARINA_OF_TIME.md#scene-and-room-headers)).

The required audit is exhaustive at the reachable configuration level: inspect every room header; enumerate every reachable scene and room alternate header (including adult, night, and cutscene configurations); and record both raw command data and the effective result after applying the actual header-selection, scene/room load order, and `Scene_CommandTimeSettings` semantics. For each reachable configuration, the evidence must show whether the handler assigns a fixed hour/minute or inherits the prior `dayTime`, the resulting `envCtx.timeIncrement`, and the active `gTimeSpeed`. These are distinct: the pinned handler only copies `envCtx.timeIncrement` into `gTimeSpeed` when `sunsSongState == SUNSSONG_INACTIVE`. The pinned `z_kankyo.c` update advances `dayTime` using `gTimeSpeed`, ordinarily at 2× speed at night unless `gTimeSpeed >= 0x190`. Record clock tick-suppression conditions separately from the configured frozen/advancing classification. A raw command value or `envCtx.timeIncrement` alone is not an effective-behavior classification.

The current scene table is therefore only the first layer of the map. A final `areaId` must identify a connected gameplay-space instance, which may be a whole scene or a verified group of rooms within a reused scene. Do not assume all rooms in one scene share one area, and do not automatically make every room its own area. Room numbers and `sceneLayer` values are evidence used by the mapping, not universal area keys. Each room/layer's effective time behavior and rate must be checked before two participants can safely share one clock.

Kokiri Forest (`SCENE_KOKIRI_FOREST`) remains the owner-confirmed frozen-time example; Hyrule Field (`SCENE_HYRULE_FIELD`) remains the owner-confirmed advancing-time example. Exact `timeIncrement` values and room/layer behavior for the other entries remain unverified. The five scene families above must also be checked for compatible room/layer settings before implementation.

**Clock lifecycle and merge rules**
1. A logical area has one active shared `dayTime` only while at least one session participant is inside it.
2. The first participant entering an unoccupied area follows normal SoH scene-entry time setup. Once the area is occupied, later entrants adopt that area's active `dayTime` after scene and initial room setup. Room transitions within an occupied area must not let a local room `TIME_SETTINGS` command reset the shared clock.
3. All participants inside that area use the same `dayTime`. Different occupied areas have independent values; they are never compared or merged against one another.
4. The effective current room/layer `timeIncrement` and existing SoH night-time rate behavior control advancement; the final rate source must be verified for every participant who can occupy the same logical area. The rate is not selected by highest revision or participant preference. Frozen-time areas remain frozen during normal play; advancing areas retain their normal SoH rate. Before implementation, verify that every scene alias grouped into one area has compatible time behavior; if a group differs, revise the grouping or define an explicit deterministic rule rather than allowing clients to drift.
5. When the last participant leaves an area, remove its active clock. Do not tick or retain an empty-area background clock. At session start, discard stale entries for areas no current participant occupies; first entry into an empty area uses normal SoH scene-entry behavior. This honors D-053's no-special-empty-area/between-session rule.
6. `nightFlag` is derived from `dayTime`, not an independent merge field. A 16-bit time-of-day is not a monotonic number: same-area disagreements are mutable conflicts for D-060, not numeric maximum.
7. Scene variants must agree with the shared campaign age and the area's shared day/night state. If a participant's locally selected variant disagrees with the active area's time, the client must transition to the matching variant rather than leaving players in contradictory versions of the same area.

**Persistence/schema boundary:** RFC-001's former scalar `world.clock` is historical and cannot represent this model. The proposed replacement is an active `world.areaClocks` map keyed by stable `areaId`, containing only occupied-area state. Its exact persistence and session-resume encoding must be finalized in the RFC-001 amendment before implementation. Do not add clock records for empty areas or maintain an offline clock simulation.

**Day counters are not interchangeable with area clocks**
- `bgsDayCount` increments with day transitions, is cleared by the Biggoron sword-forging path, and is read by Biggoron to require three days. It is player-specific and remains P under D-067; it must not be merged or copied between players ([`z_kankyo.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_kankyo.c#L2483-L2492), [`z_en_go2.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_En_Go2/z_en_go2.c#L1046-L1053)).
- `totalDays` increments on a day rollover and has a getter/debug display, but the focused source audit did not find a gameplay rule that gives it a clear campaign-wide meaning when separate areas can cross day boundaries independently. Under D-067, do not use it to advance or reconcile area clocks. Preserve the v1 representation until a reviewed schema/mask migration decides whether it remains metadata or moves out of WorldState ([`z_play.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_play.c#L505-L515), [`z_kankyo.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_kankyo.c#L2479-L2493)).
- The new area-clock representation is a structural schema change; the eventual RFC-001 amendment must bump the appropriate schema version. Any ownership reclassification must use a new immutable mask version, never rewrite mask v1.

**Sun's Song arbitration proposal**

Treat activation as one idempotent area event with an event identity and a target day/night transition. The first accepted activation starts the transition for that area. While it is active, later near-simultaneous activations in that same area are coalesced/ignored rather than starting a second transition. All participants in the area receive the same transition target and state. Participants in other areas receive no time change. Use the existing scene behavior—accelerated advancement in moving-time scenes, normal target-time transition in frozen-time scenes—but coordinate one shared transition rather than independently accepting each local input.

D-013 and D-055 keep age campaign-wide. When one participant initiates the age-change flow at the Temple of Time, currently connected participants elsewhere receive the D-061 prompt offering a magical teleport to the Temple without normal travel or entrance requirements. Accepting teleports them; declining or not responding leaves them where they are and does not block the campaign-wide transition. The game must still apply the shared age/scene variant consistently to participants who remain elsewhere.

### 4.3 Mutable conflicts

The following must not be settled by latest save, highest revision, coordinator preference, or whole-snapshot selection:

- Different saved times for the same gameplay area.
- Different campaign ages or time-travel states.
- Different Water Temple levels.
- Other mutable switch/mechanism state once its shared semantics are established.
- Any future active boss/encounter state, which also needs the relevant boss feature design.

Show the competing valid states in the join review. The remaining participants should first try to agree on the resolution. If they cannot agree, the current Anchor session admin makes the final choice for that specific field. Startup remains blocked until the admin resolves it. This limited tie-break role does not make the admin's saved snapshot authoritative or allow them to override the field-specific merge of other valid progress. Any participant may still decline the resulting proposal; apply D-058's exclusion and recalculation flow.

## 5. Reconciliation and consent flow

1. Identify the intended participants and the campaign each intends to join.
2. Collect provisional WorldState snapshots from those participants. Do not collect or apply PlayerState.
3. Validate campaign and protocol compatibility. Mark incompatible snapshots clearly; do not blend them.
4. Calculate a provisional field-specific merge and identify conflicts and the contributors to each progress change.
5. Present each participant with a practical summary of the combined shared progress and required choices.
6. If a participant declines, remove them from the final roster and from the input set. Recalculate from the remaining participants' snapshots and present the revised result again.
7. Every participant still joining must accept the final recalculated result. A participant who already accepted an earlier proposal must review the revised proposal again.
8. Resolve required mutable-state conflicts by group agreement where possible. If the remaining participants cannot agree, the current Anchor session admin makes the final choice for each unresolved field. A conflict awaiting the admin's choice still blocks startup.
9. Every remaining participant reviews and accepts the resulting final proposal. Only after the roster, result, and conflicts are final may the game proceed to backup and application.
10. Before any application, back up each affected participant save. For an explicit cross-campaign merge, also preserve an untouched, separately selectable copy of the original source campaign/save. If reconciliation is cancelled or fails, leave original saves unchanged.

The review should make clear which participant snapshots contributed, which progress was combined, which conflicts were resolved, and what each participant will receive. It should not imply that a contributor or coordinator owns the resulting campaign state.

## 6. Revision and provenance

D-059 defines the required semantics:

- Revision identifies an accepted campaign-state generation, not a progress score.
- If all input WorldStates have identical semantic content, retain the highest input revision.
- If the inputs differ semantically and reconciliation is accepted, assign highest input revision plus one. Reject integer overflow.
- sourcePlayerId identifies the participant who coordinated or published the accepted revision. It does not identify an authoritative input.
- Keep contributor provenance separate: each included participant, their input revision and content identity, the merge-policy version, and the resulting semantic content digest.
- Each participant should independently calculate or verify the same deterministic merged result digest before accepting it.

The exact persisted provenance structure and digest canonicalization remain to be specified. Semantic comparison must exclude publication-only metadata such as sourcePlayerId and updatedAt; otherwise the same WorldState could appear different solely because it was published by another client.

## 7. PlayerState and local-data protection

For every accepting participant:

- Preserve their entire PlayerState.
- Preserve their local U/T data.
- Apply only the merged WorldState.
- Preserve a recoverable backup before changing their save.
- For a cross-campaign merge/import, retain a separate untouched campaign backup that remains available after the normal rollback window.
- Verify the result before committing it.

A participant who declines or is excluded must have no save changes. A cancelled or failed reconciliation must leave all original saves intact.

## 8. Relationship to Anchor and SaveManager

Anchor can carry participant snapshots, compatibility information, proposals, acceptance messages, and result digests. It must not select a winning pre-session WorldState. The coordinator organizes the exchange but has no special authority over a participant's stored progression.

The existing Anchor team-state path sends and applies a whole SaveContext and is not suitable as the D-039 WorldState-only reconciliation path. A dedicated protocol is required before this feature can be implemented.

Anchor remains a temporary relay. Persisted participant saves remain the durable campaign data.

The current SaveManager recognizes split-format files but deliberately refuses legacy writes to those slots. Actual application of a merged WorldState therefore depends on a separately authorized split-aware persistence path. Do not bypass that guard, write legacy data beside split sections, or claim D-039 persistence is implemented before the write path is approved and tested.

## 9. Suggested implementation sequence (not authorized)

1. Complete the field-level merge table, area-clock design, partial dungeon milestone mapping, and unresolved compatibility/UX decisions.
2. Implement and test a pure host-only merge engine over validated WorldState snapshots.
3. Design a dedicated Anchor exchange protocol for the snapshot and result exchange.
4. Integrate the join preview, conflict resolution, participant exclusion, and individual acceptance flow.
5. Separately authorize and implement safe persistent WorldState application, coordinated with the split-save writer work.

Each stage requires its own owner authorization. This RFC is design-only and does not authorize any Shipwright source edits, merge engine, Anchor protocol changes, SaveManager writes, full-game builds, Checkpoint 5, merge, or pull request.

## 10. Acceptance test requirements

Before the pure merge engine can be accepted, test at minimum:

- Order independence: participant input order does not change the semantic result or digest.
- Partial progress: different participants' separately completed shared dungeon milestones are retained.
- Monotonic fields: only approved monotonic fields are combined.
- Mutable conflict: same-area clock, Water Temple level, and age disagreements are surfaced.
- Different areas: separate area clocks are not incorrectly combined into one global clock.
- Sun's Song: one area's activation does not affect another area.
- Campaign compatibility: campaign, quest, schema, mask, campaign-rule, and protocol mismatches are rejected from automatic merging.
- Consent: a decline removes the contributor, causes recalculation, and requires fresh acceptance from all remaining participants.
- Startup gate: unresolved required conflicts prevent startup and leave all saves untouched.
- Preservation: every target's PlayerState and local U/T data remain byte-identical.
- Revision: identical semantic inputs retain the highest revision; differing inputs create a new generation; overflow is refused.
- Provenance: contributors and their input identities are recorded; sourcePlayerId does not imply authority.
- Determinism: every client obtains the same canonical semantic result digest.
- Failure safety: cancellation, invalid input, or failed verification leaves all local saves untouched.

## 11. Open design work

The remaining technical work before implementation is narrower and explicitly listed:

1. **Complete the scene-to-area/time-behavior map.** Account for every playable scene, identify any further scene-ID aliases that represent the same gameplay area, and record whether each area's normal SoH time is frozen or advancing. The five known day/night/era groups are only the explicit multi-scene aliases identified so far, not a complete area catalogue. Compare actual `timeIncrement` settings across every scene resource grouped into one area. Kokiri Forest (time frozen) and Hyrule Field (time advances) are distinct-area examples; verify their scene settings along with the rest of the inventory. If one area's mapped scenes have incompatible time behavior, revise the mapping or specify one deterministic shared rate.
2. Finalize the RFC-001 amendment for active `world.areaClocks`, the session-resume seed/cleanup behavior, the derived `nightFlag`, and the structural schema-version bump. Decide the long-term handling of `totalDays`; keep `bgsDayCount` personal.
3. Complete the named per-dungeon/per-puzzle milestone list from source events. The blue-warp reward split must be redesigned so shared boss completion is distinct from personal reward claims. Leave ambiguous v1 flags local until that mapping and its migration are reviewed.
4. Define safe merge policies for additional mutable shared mechanisms. Water Temple is the only currently confirmed multi-bit mechanism state; active boss health/phase remains for the boss feature RFC.
5. Specify contributor provenance storage, semantic comparison, and canonical result digest.
6. Specify campaign display-name storage and retained cross-campaign backup layout, including collision handling and restore tests.
7. Finish exact hard compatibility checks for quest/schema/mask/campaign rules/protocol versions. Older revisions in the same compatible campaign remain eligible; offline players contribute when they return and join a later reconciliation.

### 11.1 Owner review requested

The policy decisions in D-039 and D-053–D-067 are recorded. The latest owner review accepted items 2, 3, 4, and 5 below. Item 1 is revised and remains open pending the complete scene-to-area/time-behavior map:

1. **Clock grouping and behavior — revised, not yet approved:** the five explicit scene-variant groups in §4.2 are only the known multi-scene aliases, not the complete area catalogue. Complete the scene-to-area map for every scene and record each area's normal frozen/advancing time behavior. Kokiri Forest and Hyrule Field are owner-identified examples of distinct areas with different clock behavior.
2. **Clock lifecycle — accepted (D-063):** one clock per occupied area; the first entrant follows normal SoH scene setup, later entrants adopt the active area's clock, and the clock is removed when the last participant leaves. No empty-area background clock or stored clock for an unoccupied area.
3. **Dungeon progress — accepted (D-064):** use a semantic `world.completion` milestone set for verified shared progress, keep personal reward claims separate, and do not union raw blue-warp/switch/clear flags. The exact per-dungeon milestone inventory remains open.
4. **Conservative legacy treatment — accepted (D-066):** ambiguous legacy completion/reward flags remain local and are not inferred into shared semantic milestones. The first safe version does not need to recover every historical partial dungeon mechanism from old saves. Any later recovery requires a reviewed, versioned, per-dungeon converter that separates shared completion from personal reward claims.
5. **Day counters — accepted (D-067):** `bgsDayCount` remains personal because Biggoron-forging logic increments and clears it per save. `totalDays` is not an area clock and must not drive or reconcile separate area clocks. Its long-term schema/mask placement remains a technical question; preserve the existing v1 representation until that migration is explicitly reviewed.

A review response does not authorize the merge engine, Anchor protocol, SaveManager writes, Checkpoint 5, full-game changes, merge, or PR. Those require separate explicit task authorization.
