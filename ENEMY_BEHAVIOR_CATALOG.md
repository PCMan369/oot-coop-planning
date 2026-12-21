# Ocarina of Time Enemy Behavior Catalog

**Status:** First-pass proposed classifications; owner review required before these become implementation requirements.  
**Catalog basis:** GameWith's Ocarina of Time enemy database, which labels its current list as **84 items**. Accessed 2026-12-20.  
**Purpose:** Track one proposed primary co-op behavior type for every entry in that 84-entry list.

## Important scope notes

- This file preserves the source's **84 entries**, not a claim that OoT has exactly 84 unique enemy actor archetypes. The source splits some location-specific appearances/variants into separate entries (for example, Stalfos, Iron Knuckles, Leevers, Bubbles, and False Doors). Those are retained separately so the source roster can be reconciled without silently dropping anything.
- The source list includes ordinary enemies, minibosses, bosses, and special entries. Classification does **not** pull bosses/minibosses into TASK-005's current ordinary-enemy implementation scope.
- These are proposed primary classifications based on each entry's most characteristic combat loop. Secondary mechanics are noted in the rationale, but do not create extra primary types.
- Environmental traps/hazards are a separate future design track, not a seventh enemy behavior type. Entries in this 84-item source that are clearly trap-like are retained for count/reconciliation but marked deferred rather than forced into an enemy category. Blade Traps and Floor Spikes are not entries in this particular 84-item list; they belong in the later hazard inventory.
- The six types describe **how an enemy behaves in co-op**, not six networking architectures. All types must still support both players as valid combat participants.
- No enemy is to be forced into a category. Entries marked **OWNER DECISION REQUIRED** remain unclassified until the owner decides how to handle them.

## The six agreed primary behavior types

1. **Proximity Aggressors:** Mobile enemies that actively pursue or close on nearby players, with target choice that can change during the encounter. A rooted enemy that only triggers an attack when a player enters its range belongs under Reactive & Defensive instead.
2. **Sticky Duelists:** Enemies that deliberately commit to one opponent for a meaningful stretch of combat.
3. **Ranged & Area-Control:** Enemies that primarily threaten players with projectiles, beams, gaze/scream effects, or control of space.
4. **Scripted & Phase-Based:** Bosses and special encounters driven by authored sequences, phases, telegraphs, and vulnerability windows.
5. **Ambush & Evasive:** Enemies that hide, burrow, drop in, teleport, disappear, retreat, or attack opportunistically.
6. **Reactive & Defensive:** Enemies that hold a position or follow a fixed routine, then react when a player enters a trigger range or performs a relevant action; guarding, countering, and changing vulnerability are also included. They do not primarily pursue a selected player.

## Classification summary

| Status / primary type | Entries |
|---|---:|
| Proximity Aggressors | 23 |
| Sticky Duelists | 11 |
| Ranged & Area-Control | 9 |
| Scripted & Phase-Based | 17 |
| Ambush & Evasive | 12 |
| Reactive & Defensive | 6 |
| Owner decision required / unclassified | 2 |
| Player-specific collectible track | 1 |
| Ambient hazard / obstacle | 1 |
| Deferred environmental hazards | 2 |
| **Total source entries** | **84** |

That leaves **78 provisionally classified** under the six agreed enemy behavior types. The two unclassified entries are Sharp the Elder and Flat the Younger. Shabom is moved to the separate Ambient Hazard / Obstacle bucket; Gold Skulltula remains in the player-specific collectible track. Flying Tile and Flying Pot remain deferred to the separately planned environmental-hazard work.
 
## Full 84-entry catalog

| # | Source entry | Proposed primary behavior type | Why this is the best fit | Scope note |
|---:|---|---|---|---|
| 1 | Mad Scrub | Ranged & Area-Control | Hides and attacks with a projectile, then withdraws. | Ordinary enemy |
| 2 | Deku Baba | Reactive & Defensive | Rooted in place; it waits for a player to enter its trigger range, then lunges. It does not pursue or dynamically select a target. | Ordinary enemy; see Big and Withered variants below |
| 3 | Gohma Larva | Proximity Aggressors | Small enemies that close in and attack nearby players. | Ordinary enemy |
| 4 | Deku Scrub | Ranged & Area-Control | Uses cover and spits projectiles rather than pursuing in melee. | Ordinary enemy |
| 5 | Skull Kid | Ambush & Evasive | Uses projectile attacks but its distinctive combat pattern is sudden repositioning around the player. | Ordinary enemy |
| 6 | Wallmaster | Ambush & Evasive | Drops in from above to grab a player and retreat with them. | Ordinary enemy |
| 7 | Amy, Fourth Born | Scripted & Phase-Based | Poe Sister encounter; uses a defined encounter pattern rather than ordinary roaming AI. | Miniboss |
| 8 | Beth, Third Born | Scripted & Phase-Based | Poe Sister encounter; uses a defined encounter pattern rather than ordinary roaming AI. | Miniboss |
| 9 | Jo, Second Born | Scripted & Phase-Based | Poe Sister encounter; uses a defined encounter pattern rather than ordinary roaming AI. | Miniboss |
| 10 | Floormaster | Ambush & Evasive | Uses concealment/repositioning and can split into smaller hands that pursue players. | Ordinary enemy |
| 11 | Wolfos | Sticky Duelists | Circles a target and commits to close-range attacks. | Ordinary enemy |
| 12 | Meg, Firstborn | Scripted & Phase-Based | Poe Sister encounter; uses a defined encounter pattern rather than ordinary roaming AI. | Miniboss |
| 13 | Stalfos (Forest Temple) | Sticky Duelists | A deliberate melee opponent that blocks, counters, and commits to one player. | Ordinary enemy |
| 14 | Gohma | Scripted & Phase-Based | Boss encounter with distinct attack and vulnerability phases. | Boss |
| 15 | Phantom Ganon | Scripted & Phase-Based | Boss encounter with authored tells, attack cycles, and phase changes. | Boss |
| 16 | Beamos | Ranged & Area-Control | Stationary ranged threat that tracks players and controls a line/area with its beam. | Ordinary enemy |
| 17 | Armos | Reactive & Defensive | Activates when disturbed, then reacts to the player's proximity with defensive/aggressive movement. | Ordinary enemy |
| 18 | Torch Slug | Proximity Aggressors | Closes distance and attacks through contact/flame pressure. | Ordinary enemy |
| 19 | Baby Dodongo | Proximity Aggressors | Rushes toward nearby players and attacks through contact/explosion. | Ordinary enemy |
| 20 | Fire Keese | Proximity Aggressors | Flying contact attacker that swoops toward nearby players. | Ordinary enemy |
| 21 | Red Bubble | Proximity Aggressors | A roaming flame-skull contact attacker; its basic threat is approaching/ crossing the player's space. | Ordinary enemy |
| 22 | Red Tektite | Proximity Aggressors | Jumps toward nearby players and attacks at close range. | Ordinary enemy |
| 23 | Dodongo | Proximity Aggressors | Engages nearby players with close-range movement and attacks. | Ordinary enemy |
| 24 | Flying Tile | DEFERRED — ENVIRONMENTAL HAZARD | Triggered environmental object that launches at a player; keep out of the six enemy behavior types pending the separate hazard track. | Hazard — deferred |
| 25 | False Door (Fire Temple) | Ambush & Evasive | Mimic door that reveals its threat when approached/interacted with. | Ordinary enemy |
| 26 | Dinolfos | Sticky Duelists | Armored melee fighter that deliberately engages one opponent. | Ordinary enemy |
| 27 | Flare Dancer | Scripted & Phase-Based | Miniboss built around repeated movement, exposure, and vulnerability cycles. | Miniboss |
| 28 | Lizalfos | Sticky Duelists | Agile melee fighter that engages a specific opponent and trades attacks. | Ordinary enemy |
| 29 | King Dodongo | Scripted & Phase-Based | Boss with a repeating telegraphed attack cycle and vulnerability windows. | Boss |
| 30 | Volvagia | Scripted & Phase-Based | Boss whose attacks and target choices are tied to authored emergence/attack cycles. | Boss |
| 31 | Stinger | Proximity Aggressors | Flying/underwater contact attacker that closes on nearby players. | Ordinary enemy |
| 32 | Biri | Proximity Aggressors | Small electric jellyfish that threatens players by moving into contact range. | Ordinary enemy |
| 33 | Bari | Proximity Aggressors | Larger electric jellyfish that threatens players by moving into contact range. | Ordinary enemy |
| 34 | Shabom (`En_Bubble`) | AMBIENT HAZARD / OBSTACLE | Bounces along random vectors without pursuing, selecting, or reacting to a player. It is not part of the six-type combat AI roster; multiplayer handling should make its ordinary collider interact with either player's hurtbox so either player can pop it or take contact damage. | Separate ambient hazard/obstacle track; not the environmental-trap catalog |
| 35 | Tailpasaran | Proximity Aggressors | Aquatic enemy that moves around and closes on nearby players. | Ordinary enemy |
| 36 | Ice Keese | Proximity Aggressors | Flying contact attacker that swoops toward nearby players. | Ordinary enemy |
| 37 | Shell Blade | Reactive & Defensive | Protects its weak point with its shell and counterattacks when players approach. | Ordinary enemy |
| 38 | Blue Tektite | Proximity Aggressors | Jumps toward nearby players and attacks at close range. | Ordinary enemy |
| 39 | Freezard | Ranged & Area-Control | Controls space with a freezing breath/area attack rather than pursuing one target in melee. | Ordinary enemy |
| 40 | Spike | Reactive & Defensive | Rolls toward players but retracts its spikes and becomes temporarily inert when struck. | Ordinary enemy |
| 41 | Octorok | Ranged & Area-Control | Uses projectiles from range and makes players manage cover/positioning. | Ordinary enemy |
| 42 | White Wolfos | Sticky Duelists | Variant of Wolfos with the same committed close-range duel pattern. | Ordinary enemy |
| 43 | Dark Link | Sticky Duelists | The defining encounter is a direct one-on-one duel that mirrors the player's combat. | Miniboss |
| 44 | Big Octo | Scripted & Phase-Based | Miniboss with a fixed arena pattern, movement cycle, and exposed weak-point window. | Miniboss |
| 45 | Barinade | Scripted & Phase-Based | Boss encounter with distinct stages and attack/vulnerability cycles. | Boss |
| 46 | Morpha | Scripted & Phase-Based | Boss encounter built around tentacle attacks, target selection, and vulnerability windows. | Boss |
| 47 | Leever (Mirage Desert) | Ambush & Evasive | Burrows underground and reappears near the player; hit-and-run ambush behavior. | Ordinary enemy |
| 48 | Green Bubble (Forest Temple) | Proximity Aggressors | Roaming flame-skull contact attacker; its main threat is moving through player space. | Ordinary enemy |
| 49 | Guay | Proximity Aggressors | Flying enemy that swoops toward nearby players. | Ordinary enemy |
| 50 | Flying Pot | DEFERRED — ENVIRONMENTAL HAZARD | Disguised pot that launches at the player when triggered; keep out of the six enemy behavior types pending the separate hazard track. | Hazard — deferred |
| 51 | White Bubble | Proximity Aggressors | Roaming skull contact attacker; its main threat is moving through player space. | Ordinary enemy |
| 52 | Like Like | Proximity Aggressors | Slowly closes on a player and attacks at close range by swallowing them. | Ordinary enemy |
| 53 | Anubis | Reactive & Defensive | Its movement and fire attacks respond to the player's movement/actions, making reaction rules its defining behavior. | Ordinary enemy |
| 54 | False Door (Spirit Temple) | Ambush & Evasive | Mimic door that reveals its threat when approached/interacted with. | Ordinary enemy |
| 55 | Leever (#2) | Ambush & Evasive | Same burrow/reappear hit-and-run pattern as the Mirage Desert Leever entry. | Ordinary enemy |
| 56 | Iron Knuckle (Spirit Temple) | Sticky Duelists | Heavy armored melee opponent that commits to one player and attacks deliberately. | Ordinary / elite enemy |
| 57 | Iron Knuckle (#2) | Sticky Duelists | Same heavy, committed melee pattern as the other Iron Knuckle entries. | Ordinary / elite enemy |
| 58 | Gerudo Thief | Sticky Duelists | Close-range fighter who directly engages the player in a duel. | Ordinary enemy |
| 59 | Twinrova | Scripted & Phase-Based | Boss encounter with coordinated, authored attack phases and target cues. | Boss |
| 60 | Gibdo | Ranged & Area-Control | Its gaze/paralysis effect controls player movement at range, followed by a close-range grab. | Ordinary enemy |
| 61 | Blue Bubble | Proximity Aggressors | Roaming contact attacker; its main threat is moving through player space and applying its effect on contact. | Ordinary enemy |
| 62 | Green Bubble (Bottom of the Well) | Proximity Aggressors | Same roaming flame-skull contact pattern as the Forest Temple entry. | Ordinary enemy |
| 63 | Keese | Proximity Aggressors | Flying enemy that swoops toward nearby players. | Ordinary enemy |
| 64 | ReDead | Ranged & Area-Control | Its scream/gaze controls players in range, then it closes for a grab. | Ordinary enemy |
| 65 | Sharp the Elder | OWNER DECISION REQUIRED | The cited enemy database includes him, but another OoT enemy guide describes the composer brothers as non-combat characters who explain the Sun's Song. No combat behavior type assigned. | Non-combat / scope review |
| 66 | Poe (Graveyard) | Ambush & Evasive | Ghost enemy that uses evasive movement/vanishing and opportunistic attacks. | Ordinary enemy |
| 67 | Big Poe | Ambush & Evasive | Evasive ghost encounter; its primary pattern is appearing, withdrawing, and avoiding direct engagement. | Ordinary enemy / special encounter |
| 68 | Poe (Hyrule Field) | Ambush & Evasive | Ghost enemy that uses evasive movement/vanishing and opportunistic attacks. | Ordinary enemy |
| 69 | Flat the Younger | OWNER DECISION REQUIRED | The cited enemy database includes him, but another OoT enemy guide describes the composer brothers as non-combat characters who explain the Sun's Song. No combat behavior type assigned. | Non-combat / scope review |
| 70 | Dead Hand | Scripted & Phase-Based | Its encounter follows a defined sequence: the hands initiate a grab, the body emerges, it approaches the held player, exposes its head, then retreats and repeats. The hands are linked encounter mechanics. | Miniboss |
| 71 | Stalfos (Shadow Temple) | Sticky Duelists | Same deliberate melee duel pattern as the Forest Temple Stalfos entry. | Ordinary enemy |
| 72 | Bongo Bongo | Scripted & Phase-Based | Boss encounter with a set arena, multi-part attack patterns, and vulnerability windows. | Boss |
| 73 | Stalchild | Proximity Aggressors | Approaches and attacks nearby players when its spawn conditions are met. | Ordinary enemy |
| 74 | Gold Skulltula | SEPARATE — PLAYER-SPECIFIC COLLECTIBLE | Its defeat/collection progress is tied to each player's save flags, not the shared ordinary-enemy combat catalog. Existing Anchor hooks check local Gold Skulltula flags for the relevant actor/token forms. | Separate collectible/progression track; no behavior type |
| 75 | Skulltula family — `En_St` ceiling Skulltula; `En_Sw` standard wall Skulltula | Ambush & Evasive | Both standard combat variants use elevated/wall or ceiling positioning and engage from that position. Classify by actor ID and params, not just the lore name. Exclude Gold `En_Sw` variants and `En_Si` Gold Skulltula Token from shared combat AI; those remain player-specific collectible/progression actors. | Ordinary combat variants: `En_St`, standard `En_Sw`; collectible variants: Gold `En_Sw` and `En_Si` |
| 76 | Skullwalltula | Ambush & Evasive | Uses wall-clinging positioning and threatens players who approach or climb past it. | Ordinary enemy |
| 77 | Peahat Larva | Proximity Aggressors | Small spawned attackers that pursue/close on nearby players. | Ordinary enemy |
| 78 | Peahat | Proximity Aggressors | Flying enemy that pursues players and attacks at close range. | Ordinary enemy |
| 79 | Moblin | Reactive & Defensive | Patrols a defined route and charges when it detects a player in its lane; this is a conditional guard response, not a committed melee duel. | Ordinary enemy; distinct from the Club/Great Moblin |
| 80 | Great Moblin | Ranged & Area-Control | The OoT Club Moblin variant holds a position and uses club shockwaves to control the approach lane; it is not a mobile duelist. | Ordinary / elite enemy; Club Moblin variant |
| 81 | Business Scrub | Ranged & Area-Control | Uses cover and ranged nut attacks to keep players at a distance. | Ordinary enemy |
| 82 | Iron Knuckle (Ganondorf's Castle) | Sticky Duelists | Same heavy, committed melee pattern as the other Iron Knuckle entries. | Ordinary / elite enemy |
| 83 | Ganondorf | Scripted & Phase-Based | Final boss encounter with authored stages, attack cycles, and transitions. | Boss |
| 84 | Ganon | Scripted & Phase-Based | Final boss encounter with authored stages, attack cycles, and transitions. | Boss |

## Owner decisions needed

### Sharp the Elder and Flat the Younger

The 84-entry source includes both composer brothers. They are graveyard characters encountered through an interaction, rather than ordinary combat opponents, so they do not clearly fit any of the six behavior types.

**Owner decision:** Keep both in this 84-entry tracking file as non-combat/special entries with no behavior type, or remove them from the enemy behavior roster while retaining a note that the source list includes them?

## Additional variants and separate tracking

### Deku Baba variants not listed separately in the 84-entry source

- **Big Deku Baba:** Its attack pattern is reported to match the standard Deku Baba, so it shares the **Reactive & Defensive** classification.
- **Withered Deku Baba:** It remains rooted and only harms a player on contact; it does not lunge or pursue. Track it as a **Reactive & Defensive** variant, with contact-only behavior noted separately.

These two variants are supplemental roster notes and do not change the 84-entry source count.

### Shabom — ambient hazard / obstacle

Shabom (`En_Bubble`) is not a combat-AI enemy. It moves along random vectors without targeting or reacting to players. Keep its movement independent of enemy target selection; multiplayer only needs its ordinary collider to interact with both players' hurtboxes so either player can pop it or take contact damage. This is distinct from the separate environmental-trap work (Blade Traps, Flying Pots, Floor Spikes, etc.).

### Skulltula actor-family classification

- `En_St` — ceiling Skulltula: **Ambush & Evasive**.
- `En_Sw` — standard wall Skulltula: **Ambush & Evasive**.
- `En_Sw` Gold variant and `En_Si` Gold Skulltula Token: **player-specific collectible / progression**, not shared combat AI.

Classify these by actor ID and params, not by lore name alone. Existing Anchor handling of `En_Sw` / `En_Si` collected state does not imply that standard `En_St` or standard `En_Sw` combat variants are already synchronized.

### Gold Skulltula — already handled separately

The current project branch already has player-local Gold Skulltula checks in Anchor's `ShouldActorUpdate` hooks for `ACTOR_EN_SW` and `ACTOR_EN_SI`, using the local save's `GET_GS_FLAGS`. `En_Sw` covers Skullwalltula and Gold Skulltula forms; `En_Si` is the Gold Skulltula Token actor. This is player-specific collected-state/visibility handling, not shared combat AI. Keep Gold Skulltula out of the six-type classification decision.

The ordinary ceiling Skulltula (`En_St`) is a separate actor from `En_Sw`; this existing Gold Skulltula handling should not be generalized to every Skulltula enemy.

## How to maintain this file

When an enemy is reviewed:
1. Keep its source entry and row number so the 84-entry source list remains auditable.
2. Confirm or revise its primary type based on its actual in-game behavior.
3. Record secondary mechanics in the rationale, not as extra primary types.
4. If it does not fit any of the six types, leave it unclassified and ask the owner before creating a new type or forcing a fit.
5. Record owner-approved changes in the relevant decision/task record before implementation planning depends on them.

## Sources

- [GameWith — Ocarina of Time Enemy List and Locations](https://gamewith.ai/legend-of-zelda-ocarina-of-time/en/enemies) — source for the 84-entry inventory and its displayed names.
- [Zelda Central — Ocarina of Time Enemies](https://zeldacentral.com/games/ocarina-of-time/enemies/) — identifies the Composer Brothers (Flat and Sharp) as a non-combat interaction.
- [Zelda Dungeon — Skull Kid](https://www.zeldadungeon.net/wiki/Skull_Kid) — supports the combination of projectile attacks and evasive repositioning.
- [Zelda Dungeon — Shell Blade](https://www.zeldadungeon.net/wiki/Shell_Blade) — describes the defensive shell/weak-point and counterattack behavior.
- [Zelda Dungeon — Ocarina of Time Enemies](https://zeldadungeon.net/wiki/Ocarina_of_Time_Enemies) — separately groups Flying Pot and Flying Tile under traps, supporting their deferral from enemy combat types.
- [Triforce Wiki — Spike](https://triforcewiki.com/wiki/Spike_%28enemy%29) — describes Spike retracting its needles after being attacked.
- [Zelda Wiki — Deku Baba](https://www.zeldawiki.wiki/wiki/Deku_Baba) — distinguishes standard, Big, and Withered variants and documents their attack differences.
- [Zelda Dungeon — Shabom](https://www.zeldadungeon.net/wiki/Shabom) — describes Shabom's random movement paths and contact threat.
- [Zelda Wiki — Moblin](https://zeldawiki.wiki/wiki/Molblin) and [Club Moblin](https://zeldawiki.wiki/wiki/Club_Moblin) — distinguish maze-patrolling charging Moblins from stationary shockwave Club Moblins.
- [Zelda Dungeon — Dead Hand](https://www.zeldadungeon.net/wiki/Dead_Hand) — documents the grab/emergence behavior; [Bottom of the Well walkthrough](https://www.zeldadungeon.net/wiki/Walkthrough%3ABottom_of_the_Well_%28Ocarina_of_Time%29) describes the repeated hand/body vulnerability sequence.
- [CloudModding — Skulltula actor variants](https://wiki.cloudmodding.com/oot/Skulltulas) — distinguishes ceiling `En_St` from wall/Gold `En_Sw`; [Gold token actor](https://wiki.cloudmodding.com/oot/En_Si) documents the token actor.
- [Project source — Anchor player-local Skulltula checks](https://github.com/PCMan369/Shipwright/blob/task-005-shared-enemy-ai/soh/soh/Network/Anchor/HookHandlers.cpp#L360-L380) and [En_Sw actor initialization](https://github.com/PCMan369/Shipwright/blob/task-005-shared-enemy-ai/soh/src/overlays/actors/ovl_En_Sw/z_en_sw.c#L230-L245).

**Roster-count caveat:** Other community enemy indexes group variants differently and include additional traps or environmental hazards, so their page counts differ. This catalog's number 84 is explicitly tied to the GameWith list above, not presented as a universal official count.
