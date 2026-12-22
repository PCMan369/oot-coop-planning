# Confirmed Decisions

> **Authority:** This is the authoritative record of owner-confirmed project decisions (D-###), including their current status and supersession. It does not authorize implementation by itself; implementation still requires the applicable task/checkpoint authorization. Other documents may summarize these decisions but must not redefine them.

Only owner-confirmed requirements belong here. New ideas belong in OPEN_QUESTIONS.md until resolved.

## D-001 — Separate shared world state from player state

**Status: Confirmed**  
**Date: 2026-11-27**

Store and synchronize campaign/world progression separately from each player's personal progression.

- World state is shared by the campaign and includes shared exploration/progression, such as world and dungeon flags, opened/consumed pickup locations, shared mechanisms, door state, and boss/world completion state.
- Player state remains personal. A shared-world update must not copy another player's rupees, Deku Nuts, other ammunition, items, equipment, health, or other personal progression.
- The precise field-by-field schema remains to be designed and tested; the categories above are the working separation.

## D-002 — Choose a world-state source at session start (superseded)

**Status: Superseded by D-039 on 2026-12-03**  
**Date: 2026-11-27**

Historical rule: the session admin/host selected one participant's saved WorldState as the canonical starting snapshot and synchronized it to the other participants while preserving their PlayerState. This source-selection model is no longer current. D-039 requires merging every participating player's compatible saved WorldState; no participant's complete snapshot is authoritative.

The goal of preserving personal progression remains in force: session reconciliation must never copy another participant's PlayerState.

## D-003 — Absent-player catch-up

**Status: Confirmed**  
**Date: 2026-11-27**

Example: four players complete one-third of a dungeon together. In a later session, players 1–3 advance the dungeon to two-thirds while player 4 is absent. When all four play again, the two-thirds shared world progress is available to all four. Player 4 does not receive the rupees, Deku Nuts, items, or other player-specific gains earned by players 1–3.

## D-004 — Small keys are personally owned, but pickup locations are globally consumed

**Status: Confirmed**  
**Date: 2026-11-27**

- The first player to claim a small key at a location receives that key in their own inventory.
- That pickup location is consumed/empty for everyone else; no other player can collect another copy from it.
- The key remains with the player who collected it. It is not automatically copied to teammates or pooled.
- When its owner spends a key to unlock a door, the door's unlocked state is shared by the world so all players can use it.

## D-005 — Selective SoH-versus-co-op behaviour settings

**Status: Confirmed as an approach; individual settings remain limited to approved choices**  
**Date: 2026-11-27**

For uncertain or intentionally different behaviours, consider a setting that selects normal Ship of Harkinian behaviour versus the co-op-specific behaviour. These should be synchronized as campaign/session configuration so players do not run contradictory rules. Do not make core guarantees such as unique small-key pickups and player/world save separation optional.

The settings interface should remain small and understandable. Do not expose every internal synchronization detail as a player-facing option.

## D-006 — Supported platforms

**Status: Confirmed**  
**Date: 2026-11-27**

Current development targets are:

- iOS and iPadOS
- macOS Intel (x86_64)
- macOS Apple Silicon (arm64)
- Windows (initially x64)
- Linux generally, with CachyOS as a priority local test environment

Nintendo Switch and Wii U are out of scope for the current project.

## D-007 — Every participant must use the same multiplayer version

**Status: Confirmed**  
**Date: 2026-11-27**

All platforms must be able to play together on the same multiplayer/gameplay version. Different platform binaries may exist, but they must identify the same compatible release/source revision and protocol/save schema. The intended implementation should reject or clearly block a player with an incompatible version rather than allow a subtly broken session.

## D-008 — No paid infrastructure or build requirements

**Status: Confirmed**  
**Date: 2026-11-27**

Do not make a paid service, subscription, cloud host, paid database, paid CI runner, or paid build service necessary. Avoid reliance on GitHub ARM64-hosted runners because the owner previously could not get those jobs to start. Prefer standard x86_64 runners where useful and local builds where practical.

## D-009 — Desktop players build their own game

**Status: Confirmed direction**  
**Date: 2026-11-27**

The owner does not intend to distribute prebuilt desktop game files to family members. The target experience is a simple HTML/start page plus platform-specific scripts or another guided workflow that lets each person build their own copy from source. The owner may run builds for testing, but those should not become the required family distribution method. Mobile builds may be distributed differently; that path is not finalized.

## D-010 — Persist world state and player state as separate save components

**Status: Confirmed design direction; physical storage layout remains open**  
**Date: 2026-11-27**

Each participant's persistent save data must keep the shared WorldState and that participant's personal PlayerState as separately serialized, independently replaceable components.

- At session start/resume, merge the compatible saved WorldState from every participating player; no single participant's snapshot is selected as authoritative (D-039).
- Distribute the resulting merged WorldState to each participant who accepts joining; update only their WorldState component.
- Each participant's PlayerState and preserved local U/T data remain their own and must not be overwritten by another player's data.
- During a session, accepted shared-world changes update the canonical merged campaign state and are checkpointed to participant WorldState copies.
- A returning participant contributes their saved WorldState to reconciliation and receives the merged result while retaining their own PlayerState.
- The exact field mapping, serialization schema, migration, and whether the components occupy separate physical files or separate records/sections in one save container remain open technical decisions.
- Existing whole-SaveContext synchronization/merge behaviour must be audited and replaced or adapted; it is not the desired long-term save boundary.

## D-011 — Campaign durability must not depend on Anchor room/server lifetime

**Status: Confirmed design requirement**  
**Date: 2026-11-27**

Anchor rooms and the relay server are temporary session infrastructure, not the permanent home of campaign progress.

- The persistent WorldState and each participant's persistent PlayerState are the durable campaign data.
- Closing a room, everyone disconnecting, or restarting the relay must not erase progress that has already been successfully checkpointed to participant saves.
- A new or resumed session must reconcile the compatible saved WorldState from every participating player and rebuild the session from the merged result, while preserving every participant's own PlayerState (D-039).
- The project does not require a permanent server-side database merely to preserve campaign progress.
- Changes that have not yet been durably checkpointed may be lost in a crash or sudden shutdown. The implementation must define and test an acceptable checkpoint/acknowledgment strategy.

## D-012 — Shared day/night behavior

**Status: Confirmed; amended by D-053 and D-054**  
**Original date: 2026-11-27; amended: 2026-12-13**

The original single campaign-wide clock rule is superseded. Co-op uses area-specific shared time:

- Participants in the same gameplay area share that area's current time and day/night state.
- Different areas may have different local time states and retain their normal Ship of Harkinian time behavior, including areas where time is frozen or advances at a different rate.
- The exact grouping of rooms into gameplay areas must be established during technical design; an area is not automatically equivalent to one room.
- Do not add a custom background clock, pause/resume simulation for empty areas, or special per-area time persistence solely for unoccupied areas or between sessions. Where no participant is in an area, and between sessions, retain normal SoH behavior unless a later owner decision changes this.
- Time and day/night are shared within an occupied area group, not independently controlled by each player.

## D-013 — Shared age and time-travel progression

**Status: Confirmed; group transition clarified by D-055**  
**Date: 2026-11-27; clarified: 2026-12-13**

Child/adult age and time-travel progression are shared campaign progression. All participants follow the same current world age; players do not independently remain in different ages in the same campaign. The intended player-facing behavior is for participants to reunite at the Temple of Time and make an age change together. The exact waiting, travel, and transition flow remains for technical design.

## D-014 — Scarecrow songs are personal

**Status: Confirmed**  
**Date: 2026-11-27**

Each participant's learned/recorded scarecrow song remains in that participant's PlayerState. A teammate's song recording must not overwrite or grant another player's recording.

## D-015 — Epona has a shared unlock and individual riding instances

**Status: Confirmed**  
**Date: 2026-11-27**

The campaign shares the progression/unlock that makes Epona available. Each participant has their own riding instance rather than all participants controlling or synchronizing one physical horse entity and position.

## D-016 — Exploration discoveries are shared; map and compass ownership is personal

**Status: Confirmed**  
**Date: 2026-11-27**

Dungeon room/floor exploration discoveries are shared campaign information. Ownership of dungeon maps and compasses remains personal to each participant. Sharing discovered room/floor information must not automatically grant a player the map or compass item.

## D-017 — Dungeon maps, compasses, and boss keys are personal

**Status: Confirmed**  
**Date: 2026-11-27**

Dungeon maps, compasses, and boss keys belong to each player's personal progression. Small keys continue to use the separate D-004 rule: personal key ownership, globally consumed pickup location, and shared opened-door state.

## D-018 — Gold Skulltula collection is a campaign-level choice

**Status: Confirmed design direction; default and mid-campaign changes remain open**  
**Date: 2026-11-27**

The group chooses one Gold Skulltula collection mode for a campaign:

1. **Shared pickup mode:** The first participant to collect a Skulltula location receives one token in their personal count. The location is then globally consumed and unavailable to the other participants.
2. **Individual pickup mode:** Each participant may collect that same Skulltula location once for their own personal token count. A participant cannot collect the same location twice.

The setting is campaign-wide and must be consistent for all participants. Skulltula token counts remain personal in both modes.

## D-019 — Story milestones are shared; individual rewards are individually claimable

**Status: Confirmed**  
**Date: 2026-11-27**

Shared campaign milestones and dungeon completion are recorded once in WorldState, while rewards intended for each participant are claimed and stored individually in PlayerState.

For example, one player may complete a dungeon and defeat its boss, making the dungeon completion shared. Other participants can later travel to the completed dungeon and claim their own personal copy of its Spiritual Stone without requiring the boss to be defeated again. The implementation must distinguish the shared completion from each participant's reward claim and prevent duplicate claims by the same player.

## D-020 — Boss encounters are shared; rewards remain personal

**Status: Confirmed**  
**Date: 2026-11-27**

A boss is one shared encounter for the campaign, with synchronized health, phases, and defeat state. Defeating it advances the shared world, while each participant receives their own eligible personal reward according to D-019.

## D-021 — Vanilla co-op comes before Randomizer support

**Status: Confirmed**  
**Date: 2026-11-27**

The first complete co-op target is a reliable vanilla Ocarina of Time campaign. Randomizer support is deferred until the vanilla shared-world/personal-progression experience works reliably. Randomizer compatibility must not complicate the initial architecture at the expense of finishing vanilla co-op.

## D-022 — Keep campaign settings limited and consistent

**Status: Confirmed approach**  
**Date: 2026-11-27**

The player-facing co-op settings should be a small set of meaningful campaign rules, not a large collection of low-level technical switches. The Gold Skulltula collection mode in D-018 is an explicitly approved campaign-level choice. Core guarantees such as WorldState/PlayerState separation, small-key ownership, compatible versions, and durable checkpointing are not optional settings.

## D-023 — Joining participants review campaign changes before applying them

**Status: Confirmed**  
**Date: 2026-11-27**

When a participant joins or resumes an existing campaign, show a short summary of meaningful differences between the merged campaign WorldState and that participant's current local WorldState, then ask whether they want to proceed.

- The summary should cover meaningful changes such as current age/time, major story milestones, completed dungeons, and important world unlocks; it should reflect the combined progress contributed by the participating saves, not one selected source.
- If a reliable comparison summary is too difficult to implement, use a simpler confirmation prompt before applying the merged campaign state.
- Declining must not overwrite the participant's local save or WorldState and means they do not join that session.
- Accepting applies only the merged campaign WorldState. The participant's PlayerState and preserved local data remain untouched.
- Preserve a recoverable backup of the participant's previous WorldState before applying the merged result.

## D-024 — Accepted ownership defaults for the save schema

**Status: Confirmed defaults; per-field classification is finalized in RFC-001**  
**Date: 2026-11-27**

- Songs and heart pieces: personal, individually claimable.
- Essential equipment and major rewards: personal, individually claimable.
- Ordinary unique pickups: globally consumed unless explicitly classified as individual rewards.
- Overworld area discoveries: shared.
- Stable dungeon puzzle solutions: shared.
- Temporary timers and transient puzzle state: not persistent campaign progression.
- Beans and ammunition: personal.
- Personal statistics and local metadata: never copied between players.

## D-025 — Unverified-ownership bits are preserved but not synchronized

**Status: Confirmed**  
**Date: 2026-11-27**

Save bits whose ownership has not been verified are not given blanket WorldState/PlayerState defaults as synchronization rules. They are marked unresolved, preserved verbatim during migration, and not synchronized until ownership is verified.


## D-026 — Dungeon map and compass locations are individually claimable

**Status: Confirmed**  
**Date: 2026-11-27**

Dungeon maps and compasses remain personal items (D-016, D-017), and each participant may claim the same map or compass reward location once for their own copy. Discovering rooms/floors remains shared; owning the map or compass is not required to receive shared exploration discoveries.

## D-027 — Individual Gold Skulltula collection is the campaign default

**Status: Confirmed**  
**Date: 2026-11-27**

New campaigns default to **individual** Gold Skulltula collection: each participant may collect each location once for their own personal token count. The group may choose shared pickup mode instead before any Skulltula has been claimed (D-018, D-028).

## D-028 — Gold Skulltula mode locks after the first claim

**Status: Confirmed**  
**Date: 2026-11-27**

The campaign's Gold Skulltula collection mode may be changed only before the first Skulltula location is claimed. The first claim locks the selected mode for the remainder of that campaign.

## D-029 — Seed shared Skulltula consumption from the founding save

**Status: Confirmed**  
**Date: 2026-11-27**

When a campaign is founded from a participant's legacy save in **shared** Skulltula mode, initialize the `world.gsConsumed` set from that founding save's existing `gsFlags`. This prevents locations already collected by the founding player from becoming available to the rest of the group. The founding player's personal token count remains personal.


## D-030 — Conservative ownership for dungeon switch and clear flags

**Status: Confirmed**  
**Date: 2026-11-28**

Use only the specifically supported bit-level classifications; do not share entire `swch` or `clear` words.

- Water Temple `sceneFlags[5].swch` bits `0x1C–0x1E` represent persistent water-level progress and are **W**.
- Forest Temple `swch` bit `0x1B` is the temporary Poe Sisters fight marker and is **T**.
- All other untraced persisted `swch` bits remain **U** pending runtime flag observation.
- All `clear` bits remain **U** pending runtime flag observation because the flag is not uniformly monotonic.
- No word-level W classification or exception-list shortcut is approved.

## D-031 — Approve the RFC-001 A/B/C/U individual-claim categories

**Status: Confirmed**  
**Date: 2026-11-28**

Approve the proposed claim categories in RFC-001 §1.4 with these boundaries:

- **A — personal, individually claimable:** heart pieces and containers; Spiritual Stones and medallions; boss keys, maps and compasses; essential equipment and upgrades; key-item and gift rewards; learned songs; and Great Fairy rewards. Static bottle reward chests are A. The reward itself is personal; any separate shared access/unlock remains WorldState.
- **B — globally consumed ordinary pickups:** rupees, ammunition/refills, and ordinary unique pickups. Small-key pickup locations are globally consumed, while the key remains personal, and spending it changes the personal key count plus shared door state atomically (D-004).
- **C — Gold Skulltulas:** follow D-018 and D-027–D-029; no change to the approved campaign modes.
- **U — unclassified and unsynchronized:** trade-chain rewards (including bottles obtained through trade), shops, merchants, scrubs, chest-game rewards, carpenter-key rewards, unverified RandomizerInf entries, and any location whose reward/ownership is not established.
- For Frog minigame rewards, the five first-time purple-rupee rewards (Zelda's Lullaby, Epona's Song, Sun's Song, Saria's Song, and Song of Time) are B; Song of Storms and the frog choir heart-piece rewards are A.
- Great Fairy rewards are A; six catalogue locations are included in the current proposal.
- A chest flag that also drives a world mechanism remains U until that specific location's mechanism coupling is resolved. Category membership alone does not override this safeguard.
- Unknown locations are never defaulted to W-consumed. This decision approves the categories, not an unsafe blanket mapping of every catalogue entry.

## D-032 — Share dungeon-entrance discovery

**Status: Confirmed**  
**Date: 2026-11-28**

Classify `infTable[26]` dungeon-entrance discovery bits as **W**. They represent shared campaign exploration/discovery and support map entrance icons. The `sohStats` entrance/scene discovery statistics remain personal statistics and are not synchronized (D-024).

## D-033 — Disable Bottle Adventure during co-op campaigns

**Status: Confirmed**  
**Date: 2026-11-28**

Bottle Adventure restoration must be disabled while a co-op campaign is active because it repurposes scene-flag storage for item-ID payloads. Ordinary single-player Bottle Adventure behavior remains available. Any affected scene-flag payloads must be retained locally as U and must not be synchronized as co-op progress.

## D-034 — Owner-approved checkpoint, authority, and recovery policy

**Status: Confirmed design requirements; amended by D-070**  
**Date: 2026-11-28**

- A critical event is committed only after its required save data passes serialization/re-parse validation and a durable atomic write succeeds on the current authoritative participant's device. When an event affects both WorldState and PlayerState, both are committed together.
- Critical claims and progression milestones (including unique pickups/rewards, songs, heart pieces, equipment, key spends, and boss/dungeon completion) must be durably saved **before** they are broadcast or reported as committed. The accepted loss window for an acknowledged critical event is zero.
- A key spend atomically decreases the owner's personal key count and updates the shared door state. A pure door/switch event with no personal-state effect may be saved as WorldState only.
- Noncritical WorldState-only changes may be batched for at most **30 seconds**, and must also be flushed sooner on scene exit, explicit save, app backgrounding, or clean shutdown. A sudden crash may lose only uncommitted changes inside this window.
- Version 1 uses a full atomic snapshot plus a verified `.prev` copy; no journal/event log is required.
- The current primary coordinator writes critical progress locally before broadcasting. Under D-070, the designated backup must also durably persist and acknowledge the same critical shared-state change and matching canonical identity before it is officially committed/broadcast. This is one required backup acknowledgement, not an all-participant write quorum; other participants remain asynchronous mirrors and their acknowledgements do not block gameplay.
- If no eligible backup is available, first attempt to appoint another fully caught-up participant. If none qualifies, the session may continue in clearly indicated degraded-durability mode under the original primary-only D-034 durability rule rather than freezing solely because redundancy is unavailable.
- Anchor remains a relay, not the durable authority or campaign database.
- Implementation must verify platform-appropriate file and directory flush/sync behavior. Re-parse and rename alone must not be treated as proof of power-loss durability.
- The owner-approved primary/backup coordinator and verified-checkpoint fallback policy is recorded in D-070. Exact handoff protocol, backup eligibility/replacement, persistence metadata, server-side authorization, and stale/offline mirror reconciliation remain technical work.


## D-035 — RFC-001 approved

**Status: Confirmed owner approval**  
**Date: 2026-11-29**

The owner formally approves **RFC-001 — WorldState / PlayerState Schema and Ownership Masks** as written at commit `b6cd081df964c4a7c861038907a4d98fb6809577`.

- The approved design includes the versioned `world` and `player` components, the W/P/T/U ownership rules, legacy migration requirements, approved claim categories, and D-030–D-034.
- U-class data remains preserved locally and unsynchronized; approval does not reclassify unresolved bits or locations.
- RFC approval authorizes the next planned offline validation-tooling task (TASK-003), but does not itself authorize modifying Shipwright/game source, integrating the schema into SaveManager, or beginning later gameplay/network implementation.
- TASK-003 must implement the RFC's acceptance checks; its repository location must be chosen before files are created.


## D-036 — TASK-004 review decisions approved; RFC-001 amendments A1, A3, A4, A5 applied

**Status: Confirmed owner approval**  
**Date: 2026-12-01**

The owner approves the recommended decisions of the TASK-004 plan review (`TASK-004_SAVE_MANAGER_PLAN.md`, 18-row checklist; audit in `TASK-004_CHECKPOINT1_AUDIT.md`). This approves the **plan and checkpoint sequence**, not Shipwright source implementation: Shipwright remains read-only and no C++, builds or migration are authorized until checkpoint 2 is reviewed and a later approval is recorded.

- **Codec (checklist 2):** JSON-level codec over the existing `SaveBase` output and v1–v4 loaders; an RFC-layout Python mapper with golden vectors comes before any C++.
- **RFC amendments (3):** A1, A3, A4 and A5 are applied to RFC-001 (see its Amendment log). A2 (fork semantics) stays deferred to the world-replacement task.
  - **A1:** `player.baseSection { index, meta }`; `index` is the position of `base` in canonical lexicographically sorted section-key order; `meta` holds every key of the original base section except `data`.
  - **A3:** `campaign.createdAt` is Unix milliseconds.
  - **A4:** `playerId` is a random 128-bit id per save file, regenerated on copy.
  - **A5:** a file containing `base` beside `world`/`player` is refused and left untouched.
- **File types (4):** only `fileType == 0` (or absent) is split; speedrun, rando and other types are refused and stay legacy.
- **Migration (5):** developer-only setting, default OFF, runtime-checked; already-split slots always load and save as split.
- **Copy/erase (6):** copy regenerates `playerId`, keeps `campaign.id` (fork), copies no sidecars; erase removes `.temp`, `.prev` and `.pre-split.bak`, keeps timestamped quarantine `.bak` files, and takes the lock.
- **Quarantine (7, audit F2):** the existing rename-to-`.bak` is reachable only after a parse or in-file validation failure and an exhausted recovery chain; never for version or validation refusal, and never for a file that validated but whose load then failed. **A failed load must not leave a partially modified `gSaveContext` playable.**
- **Durability (8, 18):** proposed APIs are recorded in the plan; platform durability stays unverified until on-device results exist; no durability claim may be made before then.
- **Commits (9, 17/F4):** a synchronous durable-commit primitive is in scope and must be correctly ordered against queued asynchronous saves. Save requests are immutable snapshots capturing `SaveContext`, `fileType` and metadata inputs; workers must not read live game state for them. `saveBlock` is reset on file creation and erase.
- **Mask table (10):** documentation-only corrections; no reclassification; v1 stays immutable; trial bits stay U.
- **Builds (11):** only host-only Linux x86_64 test executables; no full-game, macOS, Windows, iOS/iPadOS or CI builds without separate approval.
- **Branch (12):** `task-004-split-save` cut from the pin; no merge or pull request without approval.
- **Data (13):** real saves stay local and are never committed or uploaded; only sanitized fixtures and golden vectors may enter GitHub, and the owner reviews the first sanitized real-derived fixture before it is committed.
- **Tests (14), units (15), downgrade (16):** assert-based host executables; `createdAt` in milliseconds; the old-build downgrade hazard is an accepted documented limitation (developer-only, default OFF, `.pre-split.bak`, "no downgrade", A5).
- Decisions D-001…D-035 are unchanged.


## D-037 — TASK-004 Checkpoint 3 approved: pure C++ ownership codec on a feature branch

**Status: Confirmed owner approval**  
**Date: 2026-12-01**

The owner reviewed Checkpoint 2 (Python reference, golden vectors, the two sanitized real-derived fixture pairs) and approves **Checkpoint 3 only**: a pure, framework-light C++ ownership codec.

- **Branch:** `task-004-split-save` in `PCMan369/Shipwright`, cut from exactly `ad4168a4e46be941e51965c6b9ad7ad891310030`. Never work on `anchor-ios-networking`. No merge and no pull request without further approval. If access or the exact base cannot be verified, stop and report; no other revision may be substituted.
- **Scope:** port the Python split/recombine and validation logic to C++ with no `gSaveContext`, `SaveManager` or other game dependency; use the existing generated mask-table header and the existing nlohmann JSON dependency; preserve U/T data and unknown JSON fields; never mutate inputs; output canonical JSON byte-identical to the Python implementation.
- **Tests:** assert-based host-only Linux x86_64 executables run against all 57 golden vectors (11 accepted, 46 refusal), both directions for accepted vectors, consuming the committed golden files by path (no copies, no changes to the approved fixtures).
- **Hard limits:** no edits to or wiring into `SaveManager.cpp`; no format-aware loading/writing, migration, copy/erase, durability or metadata integration; no gameplay, Anchor, networking, HarkinianPad or libultraship changes; no full-game builds and no macOS, Windows or iOS builds.
- **Next gate:** stop for owner review before Checkpoint 4.
- Decisions D-001…D-036 are unchanged.

## D-038 — TASK-004 Checkpoint 3 accepted

**Status: Confirmed owner approval**  
**Date: 2026-12-03**

The owner accepted Checkpoint 3 (pure C++ ownership codec). Accepted state: Shipwright branch `task-004-split-save`, base `ad4168a4e46be941e51965c6b9ad7ad891310030`, head `e70479294e58a316c932003ba4df77c6b09c3596`; the codec lives in top-level `save_codec/` (moved out of `soh/` in the last commit; not wired into the game build). This acceptance authorizes **no** further implementation: Checkpoint 4 needs its own approval of a read-only plan first. Branch rules from D-037 stay in force (no merge, no PR, never `anchor-ios-networking`). D-001…D-037 unchanged.

## D-039 — Merge all participating WorldStates when starting or resuming a session

**Status: Confirmed owner requirement; session policies expanded by D-053–D-059**  
**Date: 2026-12-03; expanded: 2026-12-13**

This decision supersedes D-002's single-participant world-source selection model.

- At session start or resume, collect the saved WorldState from every participating player's save that is compatible with the same campaign. No participant's complete WorldState is inherently authoritative—not the host, session starter, coordinator, or the player with the newest timestamp or highest revision.
- Merge participating WorldStates using explicit, field-specific progression rules. Retain the greatest valid shared progress represented across the inputs, including independently completed portions of dungeons and other multi-step progression. Do not reduce a dungeon to one completed/not-completed value when its shareable progress has finer-grained milestones.
- Do not apply numeric maximum, bitwise OR, or any other one-size-fits-all operation to every field. Each field's merge semantics must be justified by what it means.
- Non-monotonic or mutable shared-world fields require explicit conflict-resolution rules. They must not be silently resolved by choosing one participant's whole snapshot, timestamp, or revision.
- Only compatible snapshots for the same campaign may be merged. Campaign identity, quest, schema, mask, and applicable campaign-rule compatibility must be checked. Incompatible or unrelated campaign snapshots must not be blended silently.
- A participant who declines the proposed merge is excluded from the final participant set and from the merge inputs. Recalculate the result without that participant, then ask all remaining participants to review and accept the revised result. The declining participant's save remains untouched.
- Conflicts that require a group choice must be resolved by the participants who remain in the session. If a required conflict remains unresolved, session startup is blocked; no participant save is modified.
- Distribute the accepted merged WorldState only to participants who accept joining. Preserve each participant's PlayerState and local U/T data.
- A saved revision or timestamp is metadata, not proof that one snapshot contains all progress. Revision and provenance semantics are defined by D-059; the contributor record must not make any participant's snapshot authoritative.
- This is a session-start/resume reconciliation rule. It does not remove D-034's runtime requirement that the current event coordinator durably commit a critical event before broadcasting it; runtime write coordination does not make that participant's pre-session snapshot authoritative.

The field-level progress map, gameplay-area identity, exact conflict presentation, and persistent area-clock representation remain technical design work. See RFC-002. D-039 itself does not authorize implementation, Checkpoint 5, a split-save writer, merge/PR, or gameplay/network changes.

## D-040 — TASK-004 Checkpoint 4 plan decisions D1–D7 approved

**Status: Confirmed owner approval**  
**Date: 2026-12-03**

The owner approved decisions D1–D7 of `TASK-004_CHECKPOINT4_PLAN.md` (read path and startup metadata) as follows:

- **D1:** restore the pre-`InitFile` `gSaveContext` snapshot when a loader fails after validation (validation itself runs first, side-effect free).
- **D2 (amended by D-041, 2026-12-04):** `Unsupported` = split form with a present nonzero/malformed `fileType`, or absent `fileType` beside a `randomizer` section; an explicit integer `fileType` 0 stays vanilla regardless of sections. Legacy Randomizer and speedrun saves remain supported and load as before.
- **D3:** an unknown top-level save `version` is refused and the file left untouched (no blank-game load).
- **D4:** an existing but unloadable slot is protected from new-game overwrite and from being chosen as a copy target.
- **D5:** a slot loaded from split form stays read-only for saving until Checkpoint 5 provides the split writer.
- **D6:** a corrupt split save is refused untouched; no quarantine until the recovery chain exists (Checkpoint 6).
- **D7:** the owner performs the full-game build and manual game-side verification. Claude runs only the approved Linux host tests and runs no full-game or other-platform build.

**Not authorized by this decision:** starting Checkpoint 4 implementation, any Shipwright edit, or any build. Checkpoint 4 starts only on a separate owner go-ahead. Checkpoint 4 does **not** include D-039's multi-participant WorldState merge, which is a separate future feature (session start/resume reconciliation); the read path recombines a single file in memory only and must not preclude that work. D-001…D-039 are unchanged.

## D-041 — Amend D-040 D2: Unsupported classification of split saves

**Status: Confirmed owner approval**  
**Date: 2026-12-04**

Amends **only D2** of D-040 (D1, D3–D7 unchanged). The original D2 made a split save Unsupported when it had a `randomizer` or `speedrun` section. Step 1 implementation found this would refuse the accepted synthetic golden split vectors (they carry a `speedrun` section), and the pinned `SaveManager` explicitly documents old vanilla saves that contain randomizer sections, so section presence alone is not a reliable discriminator. Replacement rule:

- An explicit integer `fileType` 0 is authoritative for vanilla split saves. A `randomizer` or `speedrun` section alongside it does not independently make the file Unsupported; those sections are preserved.
- A present `fileType` that is nonzero or malformed (not an integer) makes a split save Unsupported.
- If `fileType` is absent, a `randomizer` section causes a conservative Unsupported refusal; otherwise the existing vanilla default applies.
- Legacy Randomizer and speedrun saves retain their existing Legacy handling.

The implemented classification logic (Shipwright `save_codec/SlotClassifier.cpp`, commit 398f725e) already matched this rule; only comments and the README were corrected (commit da21de9646b4c472d1f70ab33e8fdae5c81bb61a). This decision does not authorize Step 2, SaveManager integration, game-side changes, builds, a merge or a PR. D-039's multi-participant merge remains a separate future feature. D-001…D-040 otherwise unchanged.


## D-042 — TASK-004 Checkpoint 4 Step 1 accepted

**Status: Confirmed owner acceptance**  
**Date: 2026-12-04**

The owner accepts **Checkpoint 4 Step 1 only** of `TASK-004_CHECKPOINT4_PLAN.md`: the pure `save_codec` slot classifier (`ClassifySlot`), metadata extractor (`ExtractSlotMeta`), generic `StagedLoad` helper, and their host tests/documentation.

- **Accepted Shipwright state:** branch `task-004-split-save`, head `a1bc60ad1941a31059c9d5ee7d9fe9394db6f1d3`, based on the previously accepted Checkpoint 3 work. This includes the Step 1 implementation, D-041 documentation correction, and review-cleanup tests.
- **Latest reported Linux host-test results:** g++ 13.3.0; existing codec suite 2,396 checks and slot suite 12,719 checks, 0 failures. The final test-only additions were rerun with g++; clang++ and sanitizers were not rerun after those additions.
- Acceptance is limited to Step 1. It does **not** authorize Steps 2–7, SaveManager or other game-side integration, any full-game or non-Linux build, Checkpoint 5 work, a merge, or a pull request. Every subsequent step requires a separate owner go-ahead.
- The owner remains responsible for any future full-game build and game-side verification. Claude is limited to approved Linux host tests.
- D-039's multi-participant WorldState merge remains a separate future feature and is not part of Checkpoint 4.

D-001…D-041 are unchanged.


## D-043 — TASK-004 Checkpoint 4 Step 2 accepted

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-04**

The owner accepts **Checkpoint 4 Step 2 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` and reviewed through head `2c6a7f31adc794f1fd68b7d45dc82134a8ba6119`.

- **Accepted scope:** `SaveLoadStatus` and per-slot `slotStatus`; side-effect-free `PrepareLoad(fileNum)`; startup metadata scanning through `ClassifySlot`; vanilla metadata extraction through `ExtractSlotMetaFromContainer`; split-form startup scan that uses the in-memory recombined legacy container and does not rewrite, rename, or quarantine the split file; legacy Randomizer and Speedrun metadata paths remain inline.
- **Review corrections included:** legacy `sections.base.version` is checked against registered loaders 1–4 (missing/malformed is Damaged; unsupported integer is Incompatible); `isMasterQuest` follows pinned C++ boolean/default behavior; `sohStats.data` must exist and be an object, with individual missing build-version fields retaining their old defaults.
- **Latest reported Linux host tests:** g++ only; existing codec suite 2,396 checks and slot suite 12,923 checks, 0 failures. clang++ and sanitizers were not rerun after the Step 2 review fixes.
- **Verification limitation:** the new `SaveManager.h/.cpp` code has not been compiled, linked, or run. The host tests exercise `save_codec`, not the game-side integration. Step 2 acceptance is a source/diff review, not a claim of game-build or runtime verification. The codec sources are scheduled to be wired into the game target in Step 7; the owner remains responsible for the full-game build and manual game-side verification under D-040 D7.
- This acceptance does **not** authorize Step 3 or any later step, a full-game or non-Linux build, Checkpoint 5 work, merge, or PR. Each later step requires a separate owner go-ahead. No source changes beyond the accepted Step 2 state are authorized by this decision.
- D-039's multi-participant WorldState merge remains a separate future feature and is not part of Checkpoint 4.

D-001…D-042 are unchanged.

## D-044 — TASK-004 Checkpoint 4 Step 3 authorized

**Status: Confirmed owner authorization**  
**Date: 2026-12-04**

The owner authorizes **Checkpoint 4 Step 3 only** of `TASK-004_CHECKPOINT4_PLAN.md`, based on the accepted Step 2 source head `2c6a7f31adc794f1fd68b7d45dc82134a8ba6119` on Shipwright branch `task-004-split-save`.

- **Scope:** stage `SaveManager::LoadFile` using the existing `StagedLoad` helper; ensure the same validated `LoadPlan` produced by `PrepareLoad` is consumed for loading; return `SaveLoadStatus` from `SaveManager::LoadFile`, `Save_LoadFile`, and `Sram_OpenSave`; perform validation before resetting/recreating `gRandoContext` or making other load-side changes; snapshot `gSaveContext` before `InitFile(false)`; restore that pre-`InitFile` snapshot if any load step throws; set slot status to `SAVE_LOAD_LOADER_FAILED` and return a non-OK status on loader failure.
- Validation refusals must return before load-side effects. Do not quarantine or rename validated files, incompatible/inconsistent/unsupported saves, or corrupt split-form saves. Do not add the future recovery chain.
- **File boundary:** `SaveManager.h/.cpp`, `z_sram.c`, and only the C-compatible declaration file(s) strictly required to propagate the return status. Do not edit `z_file_choose.c`, `BetterSaveMenu.cpp`, or unrelated callers; those are Step 4.
- Reuse Step 2's `PrepareLoad` and Step 1's codec/helper. Avoid parsing/re-reading a different file between validation and application.
- Work only on `task-004-split-save`; do not alter `anchor-ios-networking`. Run only approved Linux host tests. No full-game, platform, or non-Linux build. Do not merge or create a PR.
- Stop for owner review before Step 4. This authorization does not accept or verify the uncompiled Step 2 game-side code, and it does not authorize any build or runtime test by Claude. The owner remains responsible for the full-game build and manual game-side verification.
- Steps 4–7 and Checkpoint 5 work remain unauthorized. D-039's multi-participant WorldState merge remains out of scope.

D-001…D-043 are unchanged.


## D-045 — TASK-004 Checkpoint 4 Step 3 accepted; conservative no-quarantine read path

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-04**

The owner accepts **Checkpoint 4 Step 3 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` and reviewed through final head `cc4572361d36b6abca4ca599650742e272a4518a` (Step 3 implementation commit `63e4f2e157c6ad609d503c4379334215dac5d9de`, followed by a comment-only correction in `soh/include/z64save.h`).

- **Accepted scope:** staged `SaveManager::LoadFile` using the exact `LoadPlan` from `PrepareLoad`; validation before load-side effects; `SaveLoadStatus` propagation through `SaveManager::LoadFile`, `Save_LoadFile` and `Sram_OpenSave`; snapshot of `gSaveContext` before `InitFile(false)` and restoration on staged-load failure; slot status `SAVE_LOAD_LOADER_FAILED`. The staged status covers failure during snapshot creation, `InitFile`, or a section loader. The failure path leaves the file untouched.
- **Shipwright files changed by Step 3:** `soh/soh/SaveManager.cpp`, `soh/soh/SaveManager.h`, `soh/src/code/z_sram.c`, `soh/include/z64save.h`, and `soh/include/functions.h`. Step 4 callers `z_file_choose.c` and `BetterSaveMenu.cpp` were not changed.
- **No-quarantine rule for this read path:** no Step 3 refusal or failure renames/quarantines a save. This includes incompatible/inconsistent/unsupported/damaged classification or validation refusals, parse failures, and staged loader failures for both Legacy and Split files. In particular, a validated Legacy file is not quarantined when its loader fails. A parse-damaged file also remains untouched because its original format cannot be reliably identified as Legacy or Split. The recovery chain/quarantine policy remains deferred to Checkpoint 6; it is not implemented by Step 3.
- `gSaveContext` is restored to its pre-`InitFile(false)` state on staged-load failure (or remains unchanged if snapshot creation itself fails). A known residual is that non-`gSaveContext` globals reset before loading, including Randomizer/tracker state, are not restored by this snapshot.
- **Verification:** source/diff review only. The game-side Step 2 and Step 3 changes remain uncompiled, unlinked and unrun. The previously reported g++ host results (2,396 codec checks and 12,923 slot checks, 0 failures) exercise `save_codec`, not the game-side integration; clang++ and sanitizers were not rerun after the final Step 2 review fixes. No builds or tests were run for the comment-only correction.
- No merge or PR was made. This acceptance does **not** authorize Step 4, Steps 5–7, Checkpoint 5, any full-game/platform build by Claude, merge or PR. The owner remains responsible for the full-game build and manual game-side verification. D-039's multi-participant WorldState merge remains out of scope.

D-001…D-044 are unchanged.


## D-046 — TASK-004 Checkpoint 4 Step 4 authorized

**Status: Confirmed owner authorization**  
**Date: 2026-12-04**

The owner authorizes **Checkpoint 4 Step 4 only** of `TASK-004_CHECKPOINT4_PLAN.md`, based on the accepted Step 3 Shipwright head `cc4572361d36b6abca4ca599650742e272a4518a` on branch `task-004-split-save`.

- **Scope:** integrate the `SaveLoadStatus` returned by `Sram_OpenSave()` at every existing call site in `z_file_choose.c` and `BetterSaveMenu.cpp`.
  - In `FileChoose_LoadGame`, every branch that calls `Sram_OpenSave()` must check for `SAVE_LOAD_OK`. On failure, do not transition to `Play_Init` or `Select_Init`, and return to a usable file-select state while preserving the Step 3 error popup. Paths using `Sram_InitDebugSave` or `Sram_InitBossRushSave` must retain their existing behavior.
  - In both `BetterSaveMenu.cpp` reload/reset paths, check the status. On failure, do not advance the pause-menu flow or perform post-success mutations such as setting `resetToSpawn`; leave the existing gameplay/pause state usable, relying on Step 3's restored `gSaveContext` and error popup.
- **File boundary:** edit only `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c` and `soh/soh/Enhancements/QoL/BetterSaveMenu.cpp`. The `Sram_OpenSave` return type is already declared in `soh/include/functions.h`; do not change it or other declarations unless the source proves a strictly necessary C-compatible adjustment, and stop/report before expanding scope.
- Do not change `SaveManager`, `z_sram.c`, or the status API. Do not implement Step 5's existing-unloadable-slot/new-game/copy-target guards, save-slot metadata UI, copy/erase behavior, write path, migration, durability, gameplay/network features, or unrelated cleanup.
- Preserve Step 3's existing error popup; do not silently discard or replace the returned status. Avoid duplicate popups unless the existing UI has no usable error message.
- **Verification:** inspect every `Sram_OpenSave()` call site in the two scoped files. Claude may run only the approved Linux host test executables; no full-game, macOS, Windows, iOS/iPadOS or other-platform build. The owner remains responsible for the full-game build and manual UI/game verification.
- Work only on `task-004-split-save`, starting from `cc4572361d36b6abca4ca599650742e272a4518a`. No merge or PR. Stop for owner review after Step 4.

Steps 5–7, Checkpoint 5 and later work remain unauthorized. D-039's multi-participant WorldState merge remains out of scope. D-001…D-045 are unchanged.


## D-047 — TASK-004 Checkpoint 4 Step 4 accepted

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-04**

The owner accepts **Checkpoint 4 Step 4 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` at final reviewed head `98a7db007930f2fd8c03d6a0a9c7857960056e11`, directly on accepted Step 3 head `cc4572361d36b6abca4ca599650742e272a4518a`.

- **Accepted file boundary:** exactly `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c` and `soh/soh/Enhancements/QoL/BetterSaveMenu.cpp` (39 insertions, 8 deletions). No declarations, SaveManager files, `z_sram.c`, or other files changed.
- **File-select callers:** both `Sram_OpenSave()` branches in `FileChoose_LoadGame` check the result. On non-OK, neither `Select_Init` nor `Play_Init` is selected and the normal post-load `gSaveContext` setup is skipped. The failure path restores the prior `fileNum` and `gameMode`, clears the black fill, returns through the existing file-info fade/move-to-slot state sequence, and restarts file-select music. It does not retry the failed load each frame. `Sram_InitDebugSave` and `Sram_InitBossRushSave` paths retain their prior behavior.
- **Pause-menu callers:** both reset/reload cases check the result. On non-OK, the handler remains in the existing choice state and skips the success sound, prompt advancement, and `resetToSpawn` mutation. The success sound now plays after a successful load rather than before it.
- All four `Sram_OpenSave()` call sites in the two scoped files are handled. The Step 3 error popup is not duplicated or replaced.
- **Verification:** source/diff review only for the changed caller code; it has not been compiled, linked or run. The reported g++ host executables pass with 2,396 codec checks and 12,923 slot checks, but those tests exercise only `save_codec` and do not compile or test the file-select/pause-menu caller wiring. No full-game build or runtime/UI verification has occurred.
- No merge or PR. Steps 5–7 and Checkpoint 5 remain unauthorized and require separate owner approval. The owner remains responsible for the full-game build and manual verification. D-039's multi-participant WorldState merge remains out of scope. D-001…D-046 are unchanged.


## D-048 — TASK-004 Checkpoint 4 Step 5 authorized

**Status: Confirmed owner authorization**  
**Date: 2026-12-04**

The owner authorizes **Checkpoint 4 Step 5 only** of `TASK-004_CHECKPOINT4_PLAN.md`, starting from accepted Step 4 Shipwright head `98a7db007930f2fd8c03d6a0a9c7857960056e11` on branch `task-004-split-save`.

- **Goal:** prevent an existing on-disk save whose `slotStatus != SAVE_LOAD_OK` from being mistaken for an empty slot and overwritten as a new game or selected as a copy destination. A truly absent slot has `slotStatus == SAVE_LOAD_OK` and remains eligible for new-game/copy-destination behavior.
- **File boundary:** exactly `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c` and `soh/src/overlays/gamestates/ovl_file_choose/z_file_copy_erase.c`.
  - In `FileChoose_UpdateMainMenu`, block the new-game path for an existing slot with non-OK `slotStatus`; preserve normal empty-slot and valid-save behavior.
  - In `FileChoose_SelectCopyDest`, block selection of an existing slot with non-OK `slotStatus`; preserve normal empty destination behavior.
- **Narrow copy/erase exception:** `z_file_copy_erase.c` is authorized only for the copy-destination eligibility guard in `FileChoose_SelectCopyDest`. Do not change copy-source selection, actual copy execution, copy animations, erase selection/execution, or any other copy/erase behavior.
- Do not add save-slot status UI, new popups, metadata drawing changes, SaveManager/status changes, write-path work, migration, Step 6/7 work, gameplay/network work, or unrelated cleanup. Preserve the existing Step 3 refusal popup where available; a rejected selection may use the existing error feedback.
- **Verification:** inspect the exact slotStatus semantics in the accepted SaveManager code. Claude may run only approved Linux host test executables; no full-game, macOS, Windows, iOS/iPadOS or other-platform build. Host tests must be described honestly as not compiling/testing the game UI callers.
- Work only on `task-004-split-save`, starting from `98a7db007930f2fd8c03d6a0a9c7857960056e11`. No merge or PR. Stop for owner review after Step 5.

Steps 6–7, Checkpoint 5 and later work remain unauthorized. D-039's multi-participant WorldState merge remains out of scope. D-001…D-047 are unchanged.


## D-049 — TASK-004 Checkpoint 4 Step 5 accepted

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-04**

The owner accepts **Checkpoint 4 Step 5 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` at final reviewed head `5c39f2cd04acd3300b60974112d7b03a9460223e`, directly on accepted Step 4 head `98a7db007930f2fd8c03d6a0a9c7857960056e11`.

- **Accepted file boundary:** exactly `soh/src/overlays/gamestates/ovl_file_choose/z_file_choose.c` and `soh/src/overlays/gamestates/ovl_file_choose/z_file_copy_erase.c` (12 insertions, 2 deletions).
- **New-game guard:** in `FileChoose_UpdateMainMenu`, a slot with `valid == false` and `slotStatus != SAVE_LOAD_OK` is rejected with the existing error sound. It does not enter new-game creation or overwrite the slot's player name. Truly absent slots (`valid == false`, `slotStatus == SAVE_LOAD_OK`) retain the original new-game path; valid saves retain their existing compatibility/open path.
- **Copy-destination guard:** in `FileChoose_SelectCopyDest`, a destination is accepted only when `valid == false` and `slotStatus == SAVE_LOAD_OK`. An unloadable existing file is rejected with the existing error sound; it is not assigned to `copyDestFileIndex` and copy confirmation is not entered. Normal empty destinations and occupied valid slots retain their prior behavior.
- **Narrow copy/erase exception respected:** in `z_file_copy_erase.c`, only the copy-destination eligibility check changed. Copy-source selection, actual copy, copy animations, erase selection/execution, and other copy/erase behavior were not changed. No SaveManager or header changes were made.
- **Status semantics reviewed:** the accepted SaveManager constructor initializes statuses to `SAVE_LOAD_OK`; startup scanning calls `StartupCheckAndInitMeta` only for files that exist. The scan assigns non-OK status to existing files refused/damaged during parsing/classification/metadata extraction, while absent slots remain `SAVE_LOAD_OK`. Failed runtime loads also set the slot invalid and record a non-OK status.
- **Known UI limitation, accepted within scope:** an unloadable slot continues to be drawn/labeled like an empty slot, including the copy-destination hover text. Selection is nevertheless refused with existing error-sound feedback. Save-slot status drawing and new popups were out of scope for Step 5.
- **Verification:** source/diff review only. The game UI code has not been compiled, linked or run. Reported g++ host executables pass (2,396 codec checks and 12,923 slot checks, 0 failures), but they exercise `save_codec` only and do not compile or test these file-select UI guards. No full-game build or runtime/UI verification occurred.
- No merge or PR. Checkpoint 4 Steps 6–7 and Checkpoint 5 remain unauthorized and require separate owner approval. The owner remains responsible for full-game build and manual game-side verification. D-039's multi-participant WorldState merge remains out of scope. D-001…D-048 are unchanged.


## D-050 — TASK-004 Checkpoint 4 Step 6 authorized

**Status: Confirmed owner authorization**  
**Date: 2026-12-04**

The owner authorizes **Checkpoint 4 Step 6 only** of `TASK-004_CHECKPOINT4_PLAN.md`, starting from accepted Step 5 Shipwright head `5c39f2cd04acd3300b60974112d7b03a9460223e` on branch `task-004-split-save`.

- **Goal:** prevent the existing legacy writer from modifying a slot whose on-disk save uses split form, until Checkpoint 5 supplies a split-aware writer. A split save must remain untouched: no rewrite that drops `world`/`player`, and no legacy `base` written beside split sections.
- **File boundary:** exactly `soh/soh/SaveManager.h` and `soh/soh/SaveManager.cpp`. Stop and report before changing any other file or declaration.
- **Per-slot format tracking:** add a per-slot marker for physical split form (use `LoadPlan.splitForm`, not only `LoadPlan.isSplit`, so split-shaped files refused as unsupported/inconsistent/damaged are still recognized as split-form). Initialize it false; set/update it during startup metadata scanning and from each fresh `PrepareLoad` result in the runtime load path, including validation refusals. A successfully loaded legacy save clears the marker for that slot. The marker follows file metadata when a save is copied to another slot and is cleared when that file is deleted.
- **Central write guard:** in `SaveManager::SaveSection`, refuse a save request for a marked split-form slot before snapshot creation or queuing a worker; log the refusal and perform no write. Preserve legacy and truly new empty-slot save behavior.
- **Queued-write race protection:** recheck the same marker inside `SaveFileThreaded` while holding `saveMtx`, before touching `saveBlock` or writing. This protects a split slot if a write was queued before the slot's format marker changed and the worker runs afterward. Do not otherwise change worker scheduling or save serialization.
- **Deletion lifecycle correction required by Step 5:** `DeleteZeldaFile` must clear the split-form marker and reset `slotStatus = SAVE_LOAD_OK` when the file is deleted. Without resetting `slotStatus`, Step 5 would continue treating an erased damaged/refused slot as occupied and would block new-game/copy-destination use after deletion. Do not change other delete behavior.
- Ensure a newly created save in an actually empty/deleted slot starts with the split marker false. Do not clear the marker merely because `InitFile(false)` runs during staged loading; preserve the prior slot marker on failed staged loads and update it from the validated plan in the proper load path.
- No split writer, migration, Save UI, Step 7/CMake integration, durability/recovery, copy/erase redesign, gameplay/network work, or unrelated cleanup.
- **Verification:** Claude may run only approved Linux host test executables. No full-game, macOS, Windows, iOS/iPadOS or other-platform build. Existing host tests exercise `save_codec` only and do not compile/verify SaveManager integration; state that plainly. No merge or PR.
- Work only on `task-004-split-save`, starting from `5c39f2cd04acd3300b60974112d7b03a9460223e`. Commit and push the scoped changes, then stop for owner review. Do not begin Step 7.

Step 7, Checkpoint 5 and later work remain unauthorized. D-039's multi-participant WorldState merge remains out of scope. D-001…D-049 are unchanged.


## D-051 — TASK-004 Checkpoint 4 Step 6 accepted

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-05**

The owner accepts **Checkpoint 4 Step 6 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` at final reviewed head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. The implementation commit is `387d61d27b28546da4ded0def1003f976c8cb70a`; the final concurrency correction is `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. Both are directly on accepted Step 5 head `5c39f2cd04acd3300b60974112d7b03a9460223e`. The cumulative Step 6 diff changes exactly `soh/soh/SaveManager.cpp` and `soh/soh/SaveManager.h`.

Accepted implementation and behavior:
- Add a per-slot `splitFormat` marker for the physical on-disk format. It is initialized false, set from `LoadPlan.splitForm` for split-shaped files (including refused split-shaped files), cleared for classified Legacy or absent files and on deletion, and preserved when a file cannot be identified. It is not cleared by staged `InitFile` work. Metadata copy carries it to the destination slot.
- `PrepareLoad` holds `saveMtx` continuously across the existence check, file read/parse, classification and marker update. This closes the marker-update gap where a queued legacy writer could otherwise run before the marker was set.
- `SaveSection` refuses a marked split slot before snapshot creation or worker queueing. `SaveFileThreaded` rechecks under `saveMtx` before touching `saveBlock` or writing, protecting against work that was queued before the marker changed.
- `CopyZeldaFile` runs `DeleteZeldaFile(to)` first, then holds `saveMtx` across the physical file copy and destination metadata transfer, avoiding a write between copying a split file and copying its marker. The delete call releases its own lock before the copy lock is acquired; no recursive mutex acquisition is introduced.
- `DeleteZeldaFile` clears `splitFormat` and resets `slotStatus = SAVE_LOAD_OK`, restoring Step 5 empty-slot eligibility after deletion.
- Hook audit: the current `OnLoadFile` registration refreshes the item tracker and does not save; the current `OnSaveFile` registration sends Anchor team state and does not call `SaveSection`. No recursive save call was found. Because these hooks execute while `saveMtx` is held, a future hook that calls `SaveSection` could deadlock; this remains a documented maintenance constraint, not a current recursion.

**Verification limit:** source/diff review only. Neither Step 6 commit was compiled, linked or run. The reported g++ host executables pass 2,396 codec checks and 12,923 slot checks with 0 failures, but they exercise `save_codec` only and do not compile or verify `SaveManager.h/.cpp`. No full-game or platform build was performed. No merge or PR.

Step 7, Checkpoint 5 and later work remain unauthorized and require separate owner approval. D-039's multi-participant WorldState merge remains out of scope. D-001…D-050 are unchanged.


## D-052 — TASK-004 Checkpoint 4 Step 7 accepted

**Status: Confirmed owner acceptance (source review; game-build verification pending)**  
**Date: 2026-12-05**

The owner accepts **Checkpoint 4 Step 7 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` at `477696e33992be6fd1ae50c1c72e47cd55c8d488`, directly on accepted Step 6 head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`.

- **Accepted file boundary:** exactly `soh/CMakeLists.txt` (10 insertions, 0 deletions).
- Register the three production codec sources (`OwnershipCodec.cpp`, `SlotClassifier.cpp`, `SlotMeta.cpp`) in the `soh` target through `ALL_FILES`, and add the top-level `save_codec` directory to the target's private include directories.
- The standalone `save_codec/CMakeLists.txt`, its test sources, and `add_subdirectory(save_codec)` are not included in the game target. The existing source glob does not duplicate these top-level codec sources.
- **Reported host tests:** 2,396 codec checks and 12,923 slot checks, 0 failures. These standalone tests exercise `save_codec` only; they do not verify the game's CMake wiring or compile/test the SaveManager and UI integration.
- **Verification limit:** the Step 7 CMake change has not been configured or built. No full-game or platform build, link, or runtime verification has occurred. The owner performs the full-game build and manual game-side verification.
- No merge or PR. Checkpoint 5 and all later implementation remain unauthorized. D-039's multi-participant WorldState merge remains out of scope. D-001…D-051 are unchanged.


## D-053 — Area-specific shared clocks

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

Amend D-012. Participants in the same gameplay area share that area's time and day/night state. Different areas may have different local time states, and each area retains normal Ship of Harkinian time behavior, including frozen-time areas and areas with different time rates. The definition and grouping of gameplay areas remain technical design work.

Do not add a custom background clock, special clock pausing/ticking for empty areas, or additional per-area time persistence solely to handle unoccupied areas or session boundaries. Retain normal SoH behavior in those cases unless a later decision changes it.

## D-054 — Sun's Song changes the current area's shared time

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

Using the Sun's Song changes day/night for all participants in the same gameplay area. Participants in other areas are not affected. Near-simultaneous activations in the same area must resolve as one intended group transition rather than accidentally cancelling or duplicating the effect. Exact input arbitration is a technical design detail.

## D-055 — Age changes are campaign-wide group transitions

**Status: Confirmed owner design direction**  
**Date: 2026-12-13**

Child/adult age remains campaign-wide: all participants use the same age. An age change is a group progression event, not an independent per-player action. The intended player-facing flow is for participants to reunite at the Temple of Time and transition together. The exact travel, waiting, and transition behavior remains to be designed.

## D-056 — Water Temple water level is shared campaign state

**Status: Confirmed owner decision; consistent with D-030**  
**Date: 2026-12-13**

The Water Temple water level is one shared state for the campaign, so all participants encounter the same level. Its three known level flags represent alternative levels and must be treated as one mutually exclusive state, not blindly combined as independent bits. If compatible saves disagree on the level during reconciliation, the remaining group must resolve the conflict before the session starts.

## D-057 — Merge partial shared progression at its actual milestone granularity

**Status: Confirmed owner requirement**  
**Date: 2026-12-13**

D-039 merging must retain independently completed portions of shared progression, including partial dungeon progress. Do not model a dungeon only as one completion boolean if its shareable state contains separately meaningful milestones. The exact field-to-milestone map must be established from source behavior; personal rewards and unclassified/U data remain excluded.

## D-058 — Declines, group conflict resolution, and session-start gate

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

- Begin with provisional snapshots from the intended participants.
- A participant who declines is removed from the final session roster and from the merge inputs. Recalculate the merged result without that participant and obtain fresh acceptance from everyone still joining.
- A conflict requiring a choice should first be resolved by agreement among the participants who remain in the session. If they cannot agree, the current Anchor session admin makes the final choice for that specific conflicting shared-world field. The admin does not become the authoritative source for any participant's whole WorldState or gain authority over personal PlayerState.
- Do not start the session while a required conflict is awaiting the Anchor admin's decision.
- A participant may still decline the resulting proposal; exclude them and recalculate under the existing D-058 flow.
- No local save is modified during provisional collection, conflict resolution, or a declined/cancelled reconciliation.

## D-059 — Merged revision and provenance semantics

**Status: Confirmed owner design direction**  
**Date: 2026-12-13**

- A WorldState revision identifies an accepted campaign-state generation. It is not a progress score and never selects the winning snapshot.
- If all input WorldStates have identical semantic content, retain the highest input revision.
- If the inputs differ semantically and reconciliation is accepted, assign a new revision equal to the highest input revision plus one. Refuse to wrap on integer overflow.
- RFC-001's sourcePlayerId is redefined as the participant who coordinated or published that revision. It does not mean that participant's snapshot was authoritative or contributed all progress.
- Keep contributor provenance separate from sourcePlayerId. The proposed record should identify every included participant and their input revision/content identity, plus the merge-policy version and resulting content digest. Exact persisted representation remains for RFC-002/RFC-001 schema review.
- A deterministic digest of the semantic merged WorldState should allow participants to verify that they calculated the same result. The digest must exclude non-semantic publication metadata and must be based on a documented canonical representation.

## D-060 — Anchor admin breaks unresolved shared-world conflict ties

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

For a mutable shared-world conflict during session reconciliation, the remaining participants should first attempt to agree on the value to use. If they cannot agree, the current Anchor session admin makes the final choice for that specific conflict so the session can proceed. The conflict remains a required startup gate until that decision is made.

This is limited conflict-resolution authority. It does not make the admin's saved WorldState authoritative, let the admin discard other participants' valid monotonic progress, or permit changes to another participant's PlayerState or local U/T data. Participants retain the ability to decline the proposal; D-058 then excludes the decliner and requires recalculation and fresh acceptance.

## D-061 — Temple of Time age-change teleport prompt

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

When a participant initiates the campaign-wide age-change flow at the Temple of Time, currently connected participants elsewhere receive a prompt offering a magical teleport to the Temple. Accepting moves that participant there without requiring normal travel or entrance prerequisites. Declining or not responding leaves that participant at their current location and does not block the campaign-wide age transition. The transition remains one shared campaign-age change, not separate per-player age changes.

The exact presentation and transition timing remain technical design details.

## D-062 — Named campaigns and explicit cross-campaign merge with backup

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

Campaigns should have human-readable names so players can distinguish them in session and save-selection screens.

A WorldState from a different campaign identity must never be blended through ordinary session auto-reconciliation. Players may deliberately merge/import progress from another named campaign through a separate, explicit flow that clearly identifies the source and destination campaigns and warns that shared-world progress in the other campaign may change as a result. Require explicit confirmation before proceeding.

Before applying such a cross-campaign merge, preserve an untouched, separately selectable backup of the original campaign/save. Do not rely only on a temporary rollback file that may be overwritten by later saves. The selected destination campaign remains the campaign being joined; the cross-campaign operation is an intentional import, not an automatic identity match.


## D-063 — Active clocks exist only for occupied gameplay areas

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

For the shared-area clock model, maintain one active shared clock for each logical gameplay area while at least one session participant is inside that area. The first participant entering an unoccupied area follows normal SoH scene-entry time setup; later participants entering that occupied area adopt its active time after their scene loads. Remove the active area clock when the last participant leaves.

Do not run a background clock for an empty area or retain an active clock for an unoccupied area. This accepts the lifecycle proposal in RFC-002 §4.2 and remains subject to completing the full scene-to-area and time-behavior map.

## D-064 — Shared dungeon progress uses semantic milestones

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

Represent verified, independently meaningful shared dungeon/story achievements as stable semantic milestone IDs in `world.completion`, rather than treating the entire dungeon as one completion flag. Keep each participant's individually claimable rewards in their own PlayerState. Do not union raw blue-warp, switch, or room-clear flags as a substitute for source-verified milestone semantics.

The complete per-dungeon/per-puzzle milestone list remains technical work. This decision accepts the semantic-ledger direction, not any specific unreviewed legacy migration or expanded flag ownership.

## D-065 — The scene clock map must cover all gameplay areas

**Status: Confirmed owner clarification**  
**Date: 2026-12-13**

The five day/night/era scene groups previously listed in RFC-002 are not a complete list of gameplay areas. The full map must account for every playable scene, identify any additional scene IDs that represent the same logical gameplay area, and preserve each area's own normal SoH clock behavior.

Scene identity and clock behavior are separate: a scene may be its own area while its time is frozen or advancing. Kokiri Forest (where time does not pass during normal play) and Hyrule Field (where time advances) are examples of distinct areas with different behavior. Do not force all areas to share one time rate or assume every area advances. The exact scene settings and any additional aliases must be verified against the pinned source/assets before implementation.

D-066 — Conservative handling of ambiguous legacy dungeon progress

**Status: Confirmed owner decision**  
**Date: 2026-12-13**

Ambiguous legacy completion/reward flags remain local under the current ownership model. Do not infer shared semantic milestones from combined or unclear historical flags, and do not merge them through raw flag unions. The first safe co-op version is not required to recover every historical partial dungeon mechanism from older saves.

A future legacy migration may recover a specific milestone only through a reviewed, versioned, per-dungeon converter that proves the source event is shared completion and separates it from each player's personal reward claim. Until then, preserve the old data with its owner and leave it out of shared reconciliation. This conservative legacy limit does not prevent future, newly observed and verified shared events from being recorded through the semantic `world.completion` ledger once their milestone definitions are approved.

D-067 — Day counters are distinct from shared area clocks

**Status: Confirmed owner decision**  
**Date: 2026-12-14**

- `bgsDayCount` is personal PlayerState data. Biggoron's Sword-forging logic increments and clears it for the individual save, and it must not be merged or copied between participants.
- `totalDays` is not an input to the shared area-clock model. It must not advance, reconcile, or synchronize separate area clocks.
- This decision does not finalize the long-term schema/mask placement of `totalDays`. Preserve the existing v1 representation until a separately reviewed schema/mask migration resolves whether it remains campaign metadata or is moved out of WorldState.


## D-068 — Area occupancy persists through suspension and temporary disconnects

**Status: Confirmed owner decision**  
**Date: 2026-12-14**

Area occupancy is separate from transport connectivity and app foreground/background state:

- Backgrounding or suspending the app does not by itself make the participant leave their current logical area. They continue to count as an occupant while remaining in the session and area.
- An unexpected temporary transport disconnect preserves the participant's last known area occupancy during a reconnect grace period. Reconnecting within that period resumes the existing occupancy. When the grace period expires without reconnection, release that occupancy; if it was the last occupant, remove the active area clock under D-063.
- An explicit area exit or session leave releases occupancy immediately and does not wait for the reconnect grace period.
- On return/reconnect, the participant must reconcile to the current shared state for the area. Do not advance time for elapsed wall-clock time while the app is suspended or the participant is disconnected. If another participant remains active in the area, its clock continues through that participant's normal gameplay updates.

The duration of the reconnect grace period and exact expiry/reconnect race handling remain technical design details. This decision does not authorize implementation.


## D-069 — One session-wide sequence orders accepted shared-state changes

**Status: Confirmed owner design direction**  
**Date: 2026-12-14**

Use one monotonically increasing session-wide sequence number, `sessionSequence`, to order all accepted canonical shared-state changes within one live `sessionEpoch`. This includes accepted WorldState mutations and approved active-area clock state updates. High-frequency transient presence and player-position telemetry is outside this shared-state sequence.

The sequence is ordering metadata only. It does not make the coordinator's personal save authoritative, replace D-039's all-participant reconciliation and field-specific merge rules, or grant new conflict-resolution authority. The session coordinator assigns sequence values to already-accepted canonical changes. Critical events remain subject to D-034's durable-write-before-broadcast requirement.

This is the owner-approved v1 design direction for foreground resynchronization. Exact wire representation and implementation details remain technical work. This decision does not authorize Anchor protocol changes or implementation.


## D-070 — Replicated backup coordinator with verified-checkpoint fallback

**Status: Confirmed owner design decision; implementation not authorized**  
**Date: 2026-12-14**

Use a primary coordinator plus one designated backup participant as the normal live-session durability arrangement. If the primary coordinator fails, promote only a backup (or replacement candidate) that can prove it has the canonical shared state through the relay's last accepted sequence and semantic digest, has no event gap, and has durably flushed that state before the relay grants a new coordinator term. Fence the former coordinator so two clients cannot publish concurrently.

The backup maintains a durable replica of the canonical merged WorldState, active occupied-area clock state, and the sequence/provenance/digest/event-outcome metadata needed to verify and catch up that replica. It does not become a whole-save authority and must not copy or replace another participant's PlayerState or local U/T data. Anchor remains a relay, not the durable campaign database.

**Critical-event durability amendment to D-034:** before a critical shared event is officially committed and broadcast, it must be durably saved by the primary coordinator and by the designated backup, with the backup acknowledging the matching event/state identity. This adds one required replica acknowledgement; it does not require acknowledgements from every participant. Other participants remain asynchronous mirrors. D-034's other critical-write, atomic WorldState/PlayerState, and noncritical batching/flush requirements remain in force. The precise sequencing of event IDs, sequence allocation, durable writes, and acknowledgements is technical work.

If the designated backup disconnects or becomes ineligible, the primary should try to appoint another fully caught-up participant. If none qualifies, the session may continue in a clearly indicated **degraded-durability mode** using the original D-034 primary-only durability rule; lack of a backup alone must not indefinitely stop gameplay. A primary failure while in degraded mode uses the fallback below.

**Fallback when no safe replica can be promoted:** recover from the best verifiable durable checkpoint available. Roll mutable shared state back to the last checkpoint whose identity/content can be verified; do not accept unverified later mutable changes merely because one save has a newer timestamp or revision. Merge additional valid monotonic shared progression from every eligible compatible participant save using D-039's field-specific rules. If no common checkpoint can be established, use D-039's all-participant field-specific reconciliation rather than selecting one whole save or the highest revision. Resolve any remaining mutable conflicts under the existing D-060 authority. Start a new session epoch after recovery. Preserve every participant's PlayerState and local U/T data.

Do not build a separate whole-save selection/recovery popup for this policy. The existing D-039 reconciliation and D-060 field-specific conflict handling are reused; the admin never chooses whose entire save wins.

This decision chooses replicated backup as the primary protection and verified-checkpoint/D-039 recovery as the fallback. It does not approve the full Anchor wire protocol, exact checkpoint/replica format, or implementation, and it does not authorize source changes.


## D-071 — Independent Claude feasibility review before co-op implementation

**Status: Confirmed owner requirement**  
**Date: 2026-12-14**

Once the co-op technical design reaches a sensible stopping point, prepare and run an independent Claude review of the plan's possibility and practical realism **before any co-op implementation or protocol construction begins**.

The review should assess the whole proposed design against the actual Shipwright, Anchor, and HarkinianPad source/build constraints and the owner's recorded test evidence. It should challenge architectural feasibility, implementation scope/complexity, cross-platform behavior, storage durability, networking/relay requirements, concurrency, failure/recovery cases, and any unsupported assumptions. It should distinguish blockers from risks, improvements, and unanswered questions, and cite concrete repository paths, source revisions, and evidence rather than offering generic approval.

The review is advisory. It does not supersede or silently revise confirmed owner decisions. Any recommendation that changes an approved requirement must be returned to the owner with the evidence, player-visible effects, and trade-offs; the change-control rules remain in force.

No co-op source changes, protocol implementation, builds, or implementation task may begin until the review has been presented to the owner, the owner has considered it, and the owner explicitly authorizes the next implementation step. This review requirement does not itself authorize implementation.

## D-072 — Owner disposition of Claude's second feasibility review and R2 design reconciliation

**Status: Confirmed owner decisions and design direction; implementation not authorized**  
**Date: 2026-12-15**

The owner has considered Claude's second independent feasibility review (R2, reviewed planning commit `48f082aa59032249d20f0c52f018cfd09eba276c`; report added at `82f74613e823879dff0a2d264e518a0288922a0c`) and approves the following dispositions. This decision resolves the listed owner choices and paper-design conflicts. It does not authorize the simulator, Shipwright/Anchor/HarkinianPad changes, wire-protocol construction, builds, or gameplay implementation.

### 1. Duplicate globally consumed claims are retained, not treated as a merge conflict

- A stable location `claimId` may have more than one distinct claimant/event record when independent participants or split groups durably claimed the same location before their histories were reconciled.
- The canonical claim set is keyed by the exact identity `(claimId, claimantParticipantId, eventId)`. D-039 unions the sets and deduplicates only exact identities. Distinct claimant/event records coexist; they do not by themselves block D-039.
- The location remains globally consumed if any valid co-op or legacy-import evidence establishes consumption. Each claimant keeps only the personal reward actually earned by that claimant's matching event; no participant receives another participant's PlayerState delta.
- A `legacy-import` marker is retained as provenance. A later co-op claim may add claimant/event identity for the same location, but must not delete or rewrite the legacy-import evidence.
- This is a deterministic set-union rule, not a D-060 mutable-field tie. Never choose one claimant, erase a claimant, or select a whole save to resolve it.

### 2. A9 schema direction is approved with the R2-required additions

Approve the A9 direction for:
- A primary-only durable prepared-candidate slot, proposed as `replication.pendingPrimaryCandidate`, containing the complete immutable candidate or a precisely bounded durable staging representation plus event/sequence/term/base/result identity.
- A generic `replication.pendingCriticalEvents` operational ledger covering every unresolved critical shared event, including WorldState-only and mixed PlayerState/WorldState outcomes. The existing `pendingMixedOutcomes` may remain as a mixed-event subset/view, but it is not the only durable outcome ledger.
- An origin-local private PREPARED record for its PlayerState redo. No private PlayerState value or delta is copied into WorldState or the replicated outcome ledger.
- Explicit schema-version and compatibility gates. Exact serialization, schema numbers, field encoding, migration, and storage layout remain technical finalization work in A9/RFC-004; no save code is authorized.

### 3. Carry unresolved event outcomes through ordinary D-039 recovery

- Unresolved critical-event evidence must be gathered from every eligible compatible participant's valid current and `.prev` save during ordinary session-start/recovery D-039, not only during the special D-070 crash-recovery path.
- Union and deduplicate operational records by their stable event identity. Preserve the source `sessionEpoch`, `sessionSequence`, event ID, descriptor/base/result identities, and terminal/pending status; do not relabel old events as events from the new epoch.
- Carry unresolved records into the recovered campaign/session metadata until the origin durably finalizes its local outcome or the event is explicitly abandoned under §4. These records are recovery evidence, not semantic campaign progress and are excluded from the D-059 WorldState semantic digest.
- D-039 still merges semantic WorldState field-by-field. The operational-ledger union is a separate recovery step and never grants coordinator or whole-save authority.

### 4. Unprovable pending outcomes may be explicitly abandoned, with a durable tombstone

- A PREPARED record without commit proof is not a commit and is not an abort. Before abandonment, fence the old session/term and inspect all available relevant evidence: origin, primary, backup, mirrors, valid current/`.prev` chains, and eligible D-039 inputs.
- The affected participant may explicitly choose to abandon an outcome that remains unprovable after that recovery pass. Show a clear user-facing notice describing the unresolved event and its consequence; do not silently discard it or decide on the participant's behalf.
- Persist a terminal `ABANDONED_UNPROVEN` tombstone keyed by the original event identity and source epoch/sequence. Carry it across later sessions and recovery. It prevents late stale evidence from automatically reapplying the event; newly discovered contradictory evidence requires explicit reconciliation rather than silent replay.
- While unresolved, reserve only the exact amount/item/resource implicated by that event. Do not lock the entire rupee, key, ammo, or inventory field. Generic recovery must not infer an automatic key debit/refund or reverse a shared-world effect; those consequences require an event-specific rule. If no such rule exists, keep only the affected resource reservation rather than inventing an outcome.
- Liveness is conditional: every event has a terminal path only when relevant evidence/devices eventually become available or the affected participant explicitly chooses abandonment. If neither happens, preserving the unresolved reservation is safer than fabricating a result.

### 5. D-034/D-070 in-flight backup-loss and one-event-ahead promotion rules

- If a backup becomes unavailable after a critical event has begun, the primary may roll that exact event forward in primary-only degraded mode only when the primary already has a durable, verified prepared candidate for it. The relay must revoke/fence the old backup-assignment generation. The primary then commits and publishes the same immutable event ID, sequence, descriptor, base digest, candidate snapshot, and result digest; it must not create a replacement event or silently reclassify a different candidate.
- A late acknowledgement from the revoked backup assignment is not a live backup-role acknowledgement. Its independently verifiable durable record may still be retained as evidence or an extra replica, but cannot change the already-selected outcome or authorize a different candidate.
- If a backup has a durable COMMITTED (H+1) candidate whose record proves it chains exactly from the relay's accepted (H) in the same epoch (event ID, base digest, candidate/result digest, sequence, and applicable term/assignment identity all match), it may be promoted with that exact (H+1) state after the old primary is fenced. Do not overwrite it with (H). Republish the same (H+1) snapshot under the new coordinator term before accepting (H+2).
- These are narrow in-flight rules; all other D-070 primary/backup, fencing, degraded-mode, and verified-checkpoint/D-039 requirements remain in force.

### 6. Checkpoint identity, epoch ordering, digest, and relay-cache loss

- Compare `sessionSequence` only within the exact same `sessionEpoch`. Sequence values from different epochs are incomparable; do not rank them globally or choose the checkpoint with the numerically highest sequence across epochs. Different epoch histories require D-039 field-specific reconciliation of all eligible compatible saves.
- A common checkpoint identity is `(campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)`. Do not require different devices' serialized snapshot-payload digests to match. Each saved payload digest remains a local integrity/transport check for that exact payload, not part of semantic checkpoint equality.
- Add permanent `world.claims` owner/event identity to `semanticProjectionV1` so claim ownership changes alter the semantic digest.
- If an active epoch's relay latest-snapshot cache is missing or corrupt, treat the accepted watermark as lost: fence/close that epoch and perform D-039 recovery in a new epoch. A healthy primary, backup, or client may not refill the blank relay cache from its local state. A new sequence-0 baseline is published only after a fresh D-039 session has completed and been accepted.

### 7. Simulator coverage and payload measurement

The host-only deterministic simulator specification must cover at least:
- Distinct claims for one location arriving from split groups, exact-identity deduplication, and legacy-import plus co-op provenance.
- Unprovable PREPARED records, evidence enumeration, participant-selected abandonment, durable tombstones, late evidence, and field/resource-scoped reservation.
- Backup loss after event start, primary-only roll-forward with assignment fencing, and late backup acknowledgement.
- Backup durably committed at (H+1) while the relay remains at (H), followed by exact one-event-ahead promotion.
- WorldState-only critical events, the primary candidate slot, and all critical events in the generic outcome ledger.
- Unresolved outcome carry-over through ordinary D-039 into a later epoch.
- Same-epoch sequence ordering, incomparable cross-epoch sequences, common-checkpoint identity without cross-device payload-digest equality, claim inclusion in the semantic digest, and strict relay-cache-loss recovery.
- Crashes, duplicate/delayed/reordered/lost messages, torn writes, current/`.prev` recovery, and stale terms/assignment generations at every durable-write and message boundary.

The simulator must enforce both safety and conditional liveness. It must never synthesize a commit/abort or personal reward. Liveness may be claimed only under explicit assumptions of eventual evidence/device/network recovery or explicit participant abandonment.

The current estimated full-snapshot payload is approximately 65 KB using rough catalogue counts and per-record assumptions, below the proposed 1 MiB cap. This is an estimate, not a measurement. Measure finalized worst-case schema fixtures and enforce a bounded payload before protocol implementation.

### 8. Scope choices and feasibility caveats

- Ordinary category-B rupee, ammo, and refill rewards remain critical under D-031/D-034 for now. Do not weaken their durability class before the single-player gameplay spike provides evidence.
- The first development-playable milestone may use a fixed primary and omit automatic failover. If that primary is lost, shared play stops/gates pending D-070 recovery; do not imply failover is available. Automatic failover remains a later D-070 target, not removed from the intended complete design.
- A self-hosted Anchor fork is approved as a local development/test option. Production relay hosting remains open; no paid always-on service is required by this decision.
- The zero-loss promise is conditional on at least one valid durable copy surviving. Protected mode expects primary plus designated backup; degraded mode has only the primary. If every durable copy is permanently destroyed, the system cannot promise recovery.
- R2 did not independently re-audit the source facts from Claude's first review; source-level claims not rechecked in R2 retain the evidence/revision caveats recorded in the review packet. Reverify moving source heads before implementation.

### 9. Implementation boundary and next candidate stages

The paper reconciliation is the completed Stage 0 checkpoint. The next candidate task is a deterministic host-only crash-state simulator implementing RFC-004 §10 and this D-072 coverage. It requires separate explicit authorization. After that, the proposed sequence is: prove TASK-004 split-save durable writer/recovery (Checkpoints 5 and 6); run the smallest gameplay-hook spike (one small-key door plus one chest); then develop the network/relay rewrite and two-client fixed-primary prototype; add D-039 claim/merge coverage; and only later add automatic backup promotion, full area-clock coverage, and shared-boss work. The save-writer and gameplay-spike tasks may be parallelized only after each has its own authorization and clear acceptance tests.

No simulator code, save writer, gameplay hook, Anchor protocol, relay implementation, HarkinianPad integration, build, runtime test, merge, or PR is authorized by D-072.


## D-073 — Owner disposition of Claude's third feasibility review (R3)

**Status: Confirmed owner decisions; host-only simulator plan approved as the next task**  
**Date: 2026-12-15**

The owner has considered Claude's Round 3 report ([CLAUDE_FEASIBILITY_REVIEW_REPORT_R3.md](CLAUDE_FEASIBILITY_REVIEW_REPORT_R3.md), added at commit [9b7d420](https://github.com/PCMan369/oot-coop-planning/commit/9b7d42043c75bc595b70259b24cd5b78d7974072)). This record resolves R3-1 through R3-6. Round 3 rechecked branch heads but did not reread source code; prior source-audit evidence retains its recorded revision caveats.

### 1. A revoked backup may be promoted only for its exact durable committed event

- Revoking a backup-assignment generation removes that participant's authority to act as the live backup under the old assignment. It does not erase or invalidate a durable event record already written by that participant.
- After the former primary and old coordinator term are fenced, a role-revoked backup may be promoted only when its independently verified durable COMMITTED record proves the exact canonical state required for promotion.
- The record must match the original event's eventId, source epoch, sequence, descriptor digest, base/result semantic digests, coordinator term, and the backup-assignment generation captured for that event. It must either match the relay's accepted state or prove the exact same permitted H-to-H+1 chain. No later accepted event may be missing.
- A late acknowledgement from the revoked assignment is never a live-role acknowledgement. The matching durable record may be used as evidence and, after exact verification, as the state of a newly installed coordinator/backup role under a new term. It cannot authorize a different event or restore the old assignment.
- A stale H snapshot, merely PREPARED candidate, mismatched event, or mismatched digest is not promotable; use D-070 recovery instead.

### 2. Keep fencing before primary-only finalization

- Retain the D-072 order: revoke/fence the exact old backup-assignment generation **before** the primary performs its primary-only degraded finalization and publication.
- Do not move fencing after finalization. Preventing the old backup from continuing to act under a stale role/term takes priority over removing the short crash window.
- If the primary crashes after fencing but before its finalization write is durable, the event remains unresolved unless available evidence proves the exact commit. A matching durable backup COMMITTED record may prove the same event and permit the promotion in §1. The primary's prepared candidate alone is PREPARED evidence, not commit proof.
- If no available record proves commitment, inspect all available evidence under D-072. Keep the affected resource reservation and permit participant-selected ABANDONED_UNPROVEN only after the required evidence pass and explicit confirmation. Never infer commit or abort.

### 3. A restarted former primary treats its old candidate as evidence only

- After its former coordinator term has been fenced, a restarted primary must not resume that role or automatically finalize, publish, replay, or otherwise act on its saved pendingPrimaryCandidate.
- Preserve the candidate as evidence for the current recovery process. Resolve its event identity against the current epoch, relay/replica records, and eligible current/.prev saves.
- Any promotion or publication must be performed by the currently authorized role under the current term. The former primary rejoins as a follower and preserves its local PlayerState/U/T.

### 4. Bound tombstone storage without forgetting replay protection

- Allocate each origin's critical event a monotonically increasing originEventSequence, scoped to (campaignId, originParticipantId), persisted atomically with its origin PREPARED record and never reset across session epochs.
- Persist a per-origin terminalThroughOriginEventSequence watermark. Advance it only across a contiguous prefix for which every allocated event sequence is terminal (committed, explicitly aborted, or explicitly abandoned). Never advance across an unresolved sequence or a gap.
- Keep out-of-order terminal/abandonment records above the watermark, including their original event identity and outcome. Use a provisional maximum of **256** such records per origin/campaign.
- If the cap is reached and a hole prevents safe compaction, do not delete or expire tombstones. Backpressure that origin's creation of new critical events until the prefix can advance or the unresolved event is resolved. Unrelated participants and local-only play need not be blocked.
- After a terminal record is compacted below the watermark, any late record at or below that watermark is stale and must never auto-replay. Contradictory newly discovered evidence requires explicit reconciliation. D-039 must inspect for pending evidence that conflicts with a reported watermark; it must not blindly let a higher watermark hide an unresolved record.
- The 256-record bound is provisional and must be included in worst-case snapshot sizing and simulator tests. No silent tombstone expiry is permitted.

### 5. Rupee redo records a fixed prepared-time credit

- For a rupee credit, compute the actual amount to apply when PREPARED is durably written: appliedAmount = min(requestedAmount, max(0, walletCapacityAtPrepare - walletValueAtPrepare)).
- Persist the requested amount, fixed appliedAmount, prepared-time wallet value/capacity, and the origin event identity in the private redo. Replay applies that same fixed amount once; it never recalculates the amount against a later wallet value.
- Reserve headroom for that fixed amount. Other credits must respect the reservation; any wallet-capacity change that could invalidate it must wait until the pending event is resolved. Overflow beyond appliedAmount at PREPARED is discarded, not queued.
- If the wallet is full at PREPARED, the fixed applied amount is zero. The shared pickup/event still follows its normal WorldState durability/consumption rule.
- Exact field encoding and the interaction with other typed PlayerState redo operations remain A9 technical work.

### 6. Keep D-060 as the mutable-field tie-break across epochs

- Sequences from different epochs remain incomparable. Do not add an implicit recency ranking or campaign-generation rule in response to R3-6.
- When D-039 leaves a mutable WorldState field unresolved across epoch histories, use the existing agreement/conflict process and D-060 Anchor-admin tie-break. This is a conflict-resolution choice, not a claim that the selected value is newer or more recent.

### 7. Host-only simulator plan approved as the next task

- The owner approves the deterministic host-only crash-state simulator defined in RFC-004 §§10 and 13 as the next task, after this documentation reconciliation is complete.
- This D-073 documentation update does not build or run the simulator. The simulator must remain host-only and must not modify Shipwright, Anchor, HarkinianPad, save-writer/gameplay code, wire protocol, or production relay behavior.
- The simulator must report safety and conditional-liveness results against the RFC matrix before any later implementation stage is considered. TASK-004 Checkpoints 5/6, gameplay hooks, game/network/relay implementation, builds, platform integration, and runtime testing remain separate stages and are not authorized by this decision.

The R3 dispositions are reflected in RFC-004 §13.11 and A9 §6.6. This record supersedes conflicting owner-choice recommendations in the advisory R3 report; the report remains preserved as review evidence.

## D-074 — TASK-004 C5 M2/M3b owner approval and playable-build priority

**Status: Owner-approved implementation direction; not yet owner-verified**  
**Date: 2026-12-19**

The owner approves the proposed M2 and M3b dispositions from Claude's C5 re-review. Approval records the intended policy and implementation direction only; the owner has not independently confirmed that either behavior works. Implementation, review, and relevant test evidence remain required.

### 1. M2 — uncertain legacy write remains fail-closed, with an explicit warning

- Keep the slot unavailable after an INDETERMINATE legacy write. Do not publish save success or dispatch the successful-save hook, and do not permit another write in the same session until the slot has been re-read/reclassified.
- Add a clear user-visible explanation that the save result is uncertain and saving is blocked pending recheck. Do not describe the slot as empty or imply that the attempted save definitely failed or succeeded.
- This is an owner-approved policy, not a claim that the existing or proposed UI behavior has been verified.

### 2. M3b — migration remains developer-only and default OFF, with a visible read-only warning

- Keep the developer-only migration control and its default OFF state. Do not enable migration for ordinary users and do not enable normal runtime split-format writes as part of this change.
- When migration succeeds, clearly tell the user that the slot has been converted to split format and is read-only in this version; gameplay progress made afterward will not be saved until split-format runtime writing is implemented in a separately authorized stage.
- Make the developer setting/control description communicate the same limitation before migration is enabled. The warning must not imply that normal split-save writing is available.
- This is an owner-approved policy, not a claim that the warning has been implemented or verified.

### 3. Priority and deferred review findings

- Prioritize completing M2 and M3b and reaching a playable build quickly. Prefer resolving concrete problems discovered through actual use over expanding theoretical save-sharing/recovery work before a playable milestone.
- Record the remaining findings from Claude's re-review as deferred follow-up work rather than expanding the immediate M2/M3b task: the host-only writer's world.revision increment semantics; SaveManager-level M2 policy coverage; split-copy identity and erase-versus-queued-save race coverage; migration backup-created-but-verification-failed retry handling; preservation/update semantics for split-only completion and gsConsumed metadata; and the possible cost of deep-copying a full JSON save block on each mutation. Revisit these when relevant to the playable milestone or when concrete testing exposes a problem.
- L4 platform durability and L6 startup orphan cleanup remain outside C5 and under their existing later-stage scope. Do not start C6 or broaden runtime split-save writing under this decision.

This decision approves the M2/M3b policy and changes the immediate priority. It does not certify implementation correctness, accept C5, authorize C6, authorize a full game build/link/launch/runtime integration test, or authorize a PR or merge. Build and runtime verification must be separately and explicitly authorized where the existing task boundary requires it.


## D-075 — Staged approval and evidence threshold for the C5 playable-build path

**Status: Owner direction confirmed**  
**Date: 2026-12-19**

The owner confirms that the project should continue through the planned verification path rather than stopping at static/theoretical review. This is not blanket authorization for every build or runtime activity. Request the owner's explicit approval at each main stage before beginning it.

### 1. Evidence threshold for fixing findings

- Fix a finding when evidence shows it is a definite blocker to the next planned step or to the intended playable path, such as a reproducible compile/build failure or a confirmed save/load behavior that prevents safe use.
- Log and defer findings that are theoretical, conditional, speculative, or not yet supported by a reproduction or direct evidence. Do not let those concerns expand the immediate task or hold up progress by default.
- If a finding is uncertain but proceeding could put real save data at risk, stop and explain the risk before testing against real saves. Use disposable copies/sanitized fixtures where applicable.
- A confirmed issue that requires work outside the approved C5/M2/M3b scope is a reason to ask for a separate decision, not permission to silently broaden scope.

### 2. Main-stage approval gates

After M2/M3b implementation and source review, request approval separately before each of these stages:

1. Run the expanded standalone host-test suite at the exact current source tip.
2. Run the targeted syntax-only compilation at that same source tip, including SaveFileStorage.cpp and the selected SaveManager consumers.
3. Perform a full game build and link. This remains outside the existing host-only authorization and requires explicit approval.
4. Launch the resulting build and run the planned limited runtime/playability checks. This requires explicit approval after the build succeeds; do not treat build approval as launch/runtime approval.
5. Review the results and ask for explicit owner acceptance of C5. Do not mark C5 accepted based only on tests passing or on this procedural decision.
6. Ask separately before creating a PR and separately before merging, if those actions are later proposed.

At each gate, report the exact source revision, what the stage will do, known risks/limitations, and what would count as a blocker. Do not advance to the next main stage until its approval is given. If a stage reveals a definite blocker, fix only the in-scope issue and return with the updated evidence; ask again before resuming a later stage when the change materially affects that stage's approval basis.

### 3. Boundaries unchanged

- C6 remains unauthorized. This decision does not enable normal runtime split-save writes, recovery work, platform durability certification, or any Anchor/gameplay/network work.
- The M2 and M3b policies remain as recorded in D-074 and are approved for implementation but not owner-verified.
- The goal is to reach a playable build efficiently and use practical testing to drive subsequent fixes, not to complete every theoretical save-sharing/recovery concern first.


## D-076 — C5 acceptance, C6 deferral, and Enemy AI development priority

**Status: Owner decision confirmed; C5 accepted with documented limitations**
**Date: 2026-12-20**

The owner elects to close TASK-004 Checkpoint 5 and pivot to Enemy AI development rather than continue expanding save-system testing before the core multiplayer/gameplay features are built.

### 1. C5 acceptance

- Accept TASK-004 Checkpoint 5 at Shipwright branch task-004-split-save, exact source SHA  ba543490519985e9929ac0e6e6f8bb104ea96de8.
- The acceptance is based on the Linux x86_64 evidence in TASK-004_CHECKPOINT5_FINAL_REVIEW.md: expanded host suite 5/5, targeted syntax compilation 29/29, the full Linux build at 7a730c5 plus the current-tip incremental rebuild/relink at ba54349, M2/M3b runtime checks, independent legacy-slot loads, partial-save sibling/slot preservation, new-slot save/reload, and legacy copy/source/destination-sidecar verification.
- Carry iOS/iPadOS target compilation and device/runtime verification as documented C5 acceptance limitations; do not perform those tests now.
- Carry legacy-to-split migration runtime behavior as a documented C5 acceptance limitation; do not execute migration now. The migration setting remains developer-only and default OFF.
- The legacy copy runtime path passed, but the in-game legacy erase action was not run. Record this as an additional unverified runtime item rather than claiming a pass; do not hold the C5 closeout for another test cycle.
- This is a bounded milestone acceptance, not a statement that the entire split-save system is production-ready.

### 2. C6 deferred, not canceled

- Defer TASK-004 Checkpoint 6 until after both the core multiplayer and Enemy AI feature milestones have been built.
- C6 remains a required future hardening milestone, not canceled or waived. Its scope includes recovery chains, platform-specific durability/failure testing, atomic split-copy guarantees, copy/erase concurrency, and related crash/recovery validation.
- No C6 implementation or test campaign is authorized by this deferral. Revisit and authorize C6 when the stated multiplayer and Enemy AI milestones are built.

### 3. Save-system safety boundary while C6 is deferred

- Ordinary split-format runtime writes remain disabled; existing split-format slots remain read-only in normal gameplay.
- Legacy-to-split migration remains developer-only and default OFF, and must not be run on normal saves.
- C5 acceptance does not imply verified power-loss durability, recovery, or iOS/iPadOS behavior.
- Any gameplay prototype that needs durable shared WorldState must identify this limitation explicitly; do not bypass the split-write gate or silently add persistence behavior.

### 4. Next development priority

- The next task is TASK-005 — Shared Ordinary Enemy Behavior (Enemy AI), aligned with Phase 6 of ROADMAP.md.
- Begin with a read-only source audit and a focused two-client vertical-slice design. Keep the first slice to representative ordinary enemies; bosses/minibosses and broad world-state features remain later work.
- Use milestone-focused tests during development rather than requiring exhaustive C6-style recovery/durability verification before core gameplay work.
- This decision does not authorize a PR or merge of the C5 source branch; those remain separate owner decisions.

## D-077 — TASK-005 Enemy AI build/review/fix workflow

**Status: Owner-approved development process; initial planning and read-only source audit authorized**
**Date: 2026-12-20**

The owner approves beginning TASK-005 planning and the read-only source audit for Shared Ordinary Enemy Behavior (Enemy AI). The owner selects the following implementation/review process:

1. ChatGPT is the primary implementer and prepares source changes in small, scoped increments.
2. Claude independently reviews a frozen exact source revision and its review packet. Claude is the reviewer, not the implementation owner.
3. ChatGPT verifies every Claude finding against the actual code, approved requirements, and available tests. Findings must be classified as confirmed, non-blocking, false positive, duplicate, or out of scope.
4. ChatGPT implements justified in-scope fixes and adds regression coverage. Material architectural/concurrency changes receive another focused Claude review; trivial edits do not trigger endless review loops.
5. Formal compile/build follows review and fixes on an exact frozen SHA. Runtime/two-client testing follows a successful build using isolated profiles and a bounded acceptance matrix.
6. The owner makes the feature-acceptance decision after reviewing the final evidence.

The detailed process and gates are in TASK-005_EXECUTION_PLAN.md. Beginning planning/audit does not itself authorize source implementation, a full build, launch, runtime tests, protocol changes, or scope expansion. Those gates require the exact design/source revision and scope to be presented before proceeding.

Routine commands within an already approved stage do not require repeated confirmation. New source scope, major stage changes, or risks to real saves/data must be brought back to the owner.

All D-076 boundaries remain in force: C6 is deferred until after core multiplayer and Enemy AI milestones; normal split-format runtime writes remain disabled; migration remains default-OFF; and iOS/iPadOS validation is not part of this first slice.

## D-078 — TASK-005 G1 design approval and Phase B preparation

**Status: G1 design approved; G2 implementation-scope approval pending**  
**Date: 2026-12-20**

The owner approves the Phase A design recommendations and directs Phase B to begin.

1. Use one generic enemy-sync manager with shared identity/state handling and narrow opt-in actor adapters. Do not create a separate networking system for each enemy.
2. Use a red Tektite in Death Mountain Trail (scene 96) as the first vertical slice. Record its exact room and actor-list index from the in-game debug actor listing; do not guess them.
3. Use one area authority/single writer. The first proof keeps that authority connected while the second client joins, leaves, and re-enters. Seamless authority handoff is outside the first slice.
4. Use the four-message family `ENEMY_STATE_REQUEST`, `ENEMY_STATE_SNAPSHOT`, `ENEMY_DAMAGE_REQUEST`, and `ENEMY_STATE_UPDATE`, with sequenced/idempotent updates and session-only late-join snapshots.
5. Use accepted C5 Shipwright SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8` as the base for `task-005-shared-enemy-ai`.

The remote task branch was created at the exact approved base SHA. This records G1 approval and authorizes preparation of the bounded Phase B implementation scope. It does not by itself authorize Shipwright source edits: G2 approval of the named branch/base and bounded scope is still required before implementation starts.

All D-076 limits remain in force: no C6 work, no normal split-format runtime writes, no migration, no persistent enemy state, no iOS/iPadOS qualification, and no PR or merge.


## D-079 — TASK-005 Phase B implementation authorized

**Status: Confirmed**  
**Date: 2026-12-20**

After approving the G1 design under D-078, the owner directed: "Begin phase B." This authorizes the bounded initial implementation of the shared red-Tektite vertical slice on `task-005-shared-enemy-ai`, based on accepted C5 SHA `ba543490519985e9929ac0e6e6f8bb104ea96de8`.

The implementation remains limited to one shared ordinary-enemy slice, session-only state, and local player drops/inventory. This authorization does **not** authorize formal full builds, runtime/two-client testing, C6 work, iOS/iPadOS qualification, a PR, or merge. Those remain gated by independent source review and the later test approvals.


## D-080 — TASK-005 single-player and independent player encounters

**Status: Owner requirement confirmed for the Tektite implementation and all future shared-enemy adapters**  
**Date: 2026-12-21**

The owner requires shared enemy behavior to preserve ordinary single-player gameplay and to support one player fighting an enemy independently during a multiplayer session. An enemy must not require both/all players to be nearby, engage the fight, or remain present for its AI/combat to function.

1. When Anchor co-op is inactive, preserve the original local enemy AI, targeting, and combat path.
2. When only one player is eligible in an area, that player is a complete valid target. A multiplayer session with only one player in the enemy's area must behave like a normal one-player encounter.
3. When several living teammates are present in the same team/scene/room, the authoritative enemy selects one eligible target by proximity. It does not wait for the party or require simultaneous engagement. Target choice may change as player positions change.
4. Players outside the enemy's exact shared area, dead, disconnected, or without a live remote-player actor are not eligible targets.
5. The area authority remains the sole AI/state writer. Its attack must be able to hit the selected remote player even when player-versus-player combat is disabled; this must not enable teammate weapon damage in that mode.
6. Each local/remote player's encounter remains independent of other players' intent to participate. A teammate may remain away from the encounter while another player fights.

For TASK-005's Tektite slice, retain the native local-player AI path when no remote teammate is present in the area. When a teammate is present, select the nearest eligible living player, including the local player, and apply target metrics only during the authoritative Tektite AI action. Continue using one shared enemy authority and the approved four-message state/damage protocol.

This is a gameplay requirement, not approval for authority handoff, broad player collision redesign, persistent state, additional enemy types, full build/runtime testing, PR, or merge. Existing D-076 through D-079 boundaries and G3/G4/G5 gates remain in force.


## D-081 — Preserve native enemy targeting rules (2026-12-21)

**Decision:** Shared Enemy AI should preserve each enemy's default target eligibility rules and behavior as closely as possible. The primary intended change is which eligible player the enemy evaluates as its target, not the enemy's native detection ranges, vertical tolerances, facing-angle gates, attack ranges, action transitions, or combat logic.

For each supported enemy, shared targeting must feed the selected player's position/distance/direction into every relevant native player-relative AI and reaction check. Existing thresholds and rules remain unchanged unless a small, justified adjustment is needed for natural gameplay feel. Such adjustments must be limited, documented, and reviewed; they must not turn target selection into unconditional aggro or otherwise bypass native behavior.

Single-player behavior must remain the native path when Anchor is inactive or no eligible remote player participates in the encounter area. The selected target's metrics must be restored before unrelated actor update work.

**Implementation consequence for Tektite:** The selected target metrics must drive the native AI action function, while preserving the native context of player-local events. Engine-source review clarified that the hammer-ground reaction is triggered by the local player's `actorCtx.unk_02` event, and its 400-unit proximity check is natively measured from that local hammerer. Therefore, the hammer branch must retain/use the local player's distance rather than substituting the selected remote AI target's distance. Ordinary Tektite AI targeting still uses the selected eligible player, with the original distance and angle thresholds unchanged. A remote follower's hammer-ground event is not currently transmitted to the authority and remains a separate design question; do not imply that follower hammer flips are supported.


## D-082 — Automatic enemy discovery before expanding enemy support

**Status: Owner requirement confirmed**  
**Date: 2026-12-22**

Before supporting additional enemy types, the project must design and build an automatic enemy discovery, identity, and registration system. The existing manual scene/room/actor-list CVar pin is prototype-only and must not become the intended workflow.

1. Continue using the red Tektite as the test enemy while designing, implementing, and validating automatic discovery and registration.
2. Do not add another enemy type adapter until the automatic system works for the Tektite without manual scene/room/actor-list CVar configuration.
3. The design must define how supported enemies are discovered, identified consistently across clients, registered to the shared encounter/area authority, and tracked through spawn, removal, defeat, area transitions, and late joins.
4. The design must explicitly define the supported static and dynamic/child-spawned enemy cases before implementation; do not assume that the current static actor-list index scheme is sufficient for all enemy types.
5. This requirement does not change the current one-authority model, approved Tektite message contract, or other existing TASK-005 boundaries. It is a prerequisite to expanding enemy coverage, not authorization for a broad actor-engine or network rewrite.

The low-priority visual issue with the remote red Tektite's shadow height is tracked separately in [TASK-005_IMPLEMENTATION_SCOPE.md](TASK-005_IMPLEMENTATION_SCOPE.md) and does not block functional work.


## D-083 — Authority departure must not freeze a shared enemy encounter

**Status: Owner requirement confirmed by runtime observation**  
**Date: 2026-12-22**

During a two-client Tektite test, the area authority left the shared area and the remaining player's Tektite froze completely. The owner requires this behavior to be fixed; it is not an acceptable authority-handoff limitation.

1. If the current area authority leaves the exact shared area or disconnects while another eligible participant remains, the remaining participant(s) must safely elect/assume a new authority and continue the same logical enemy encounter.
2. The new authority must continue from the latest valid mirrored enemy state. It must not create a duplicate, independently reset the enemy, or resurrect an enemy already defeated/removed.
3. The behavior must be covered for authority room/area departure and disconnect, including the case where the former authority later returns.
4. Keep the initial continuity change bounded to the active shared-enemy area/session. This decision does not authorize a broad Anchor relay/network redesign.
5. This supersedes the earlier initial-slice exclusion of seamless authority handoff in D-078/TASK-005 scope. The immediate source task remains H1–H4 correction; authority continuity is the required next functional task and must be completed before declaring the Tektite slice complete or adding other enemy types.

See the runtime evidence and follow-up requirements in [TASK-005_IMPLEMENTATION_SCOPE.md](TASK-005_IMPLEMENTATION_SCOPE.md).


## D-084 — Pause must not freeze or desynchronize shared enemy encounters

**Status: Owner-reported runtime behavior and required co-op behavior confirmed**  
**Date: 2026-12-22**

The owner reports two pause-related failures in two-client Tektite runtime testing:

1. When the current area authority pauses, the shared Tektite freezes for the other player, even though the authority remains connected and in the area.
2. When the second player pauses, the authority continues simulating the Tektite against the remote Link dummy. The authority view can show Link blinking red as though hit, but Link does not move or lose actual health. The result varies with the follower's state at pause time: pausing while already blinking red makes a Tektite lunge appear not to connect; pausing while not blinking red makes it appear to connect.

The owner requires pause handling to be integrated with shared enemy simulation:

- Pause is local to a client; it must not globally freeze an encounter for another unpaused player.
- If the current authority pauses and another eligible participant remains unpaused in the area, simulation authority must transfer safely so the encounter continues.
- A paused player remains an area/session member, but must not be treated as an active combat target or receive new enemy-contact damage while their local gameplay simulation is paused. Other eligible unpaused teammates remain valid targets under D-080.
- Pause status must be communicated even though the normal `PLAYER_UPDATE` path stops when `Actor_UpdateAll()` is skipped. Resume must restore active eligibility and reconcile the paused client to the latest shared enemy state.
- If all participants pause, preserve the same encounter state until gameplay resumes. Do not reset, duplicate, or end the encounter.
- A former authority that resumes after another client has taken over must reconcile as a follower, not overwrite the current authority with stale state.

Pause must be modeled separately from area membership, disconnect, death, and encounter lifecycle. It affects simulation-authority eligibility and combat-target eligibility, not whether the player remains part of the area session.

The source-supported findings and acceptance cases are recorded in [TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md](TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md) and integrated into [TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md](TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md). This extends D-083; it does not authorize a broad Anchor/relay redesign or an unreviewed packet-contract change.


## D-085 — Approval of coordinated pause, authority-continuity, and discovery implementation

**Status: Owner-approved design and source implementation**  
**Date: 2026-12-22**

The owner explicitly approved `TASK-005_PROTOCOL_AND_DISCOVERY_DESIGN_PROPOSAL.md` and directed implementation. This authorizes the coordinated source work for:

1. Communicating and persisting local pause status so paused players remain area members but are excluded from active combat-target and remote enemy-contact eligibility.
2. Transferring shared-enemy simulation authority to an eligible unpaused participant when the current authority pauses, leaves the area, or disconnects, while preserving the current encounter state and rejecting stale authority updates.
3. Reconstructing the supported red Tektite's executable action/animation state from portable identifiers and state, rather than transmitting process-local function pointers.
4. Automatically identifying/registering static red Tektites and dynamically spawned red Tektites from the native `EnEncount1` Tektite-spawner path, including follower-side spawn suppression/reconciliation and lifecycle state.
5. Retaining the existing four enemy packet types and keeping this first adapter limited to red Tektites. No additional enemy type, broad Actor/Anchor rewrite, PR, or merge is authorized by this decision.

The resulting candidate is `PCMan369/Shipwright`, branch `task-005-auto-discovery-handoff`, exact SHA `50bd464f2bded2b8ce79358d6f8426724b649839`. It has passed static source-consistency inspection only. Both CachyOS builds, host tests, two-client pause/handoff/automatic-discovery runtime tests, and the remaining H2–H4 checks are still required. Claude review is deferred until the candidate has been built and runtime-tested and in-scope failures have been corrected. This decision authorizes implementation, not acceptance or merge.
