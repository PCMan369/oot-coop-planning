# Session World-State Selection Model

This document captures the owner's session-start workflow and the required separation of persisted shared-world and individual-player data. It is a design model, not an implementation specification.

## Persistent save model

Each participant has two distinct, independently serializable save components:

    Player A save:
      WorldState A       <- campaign/shared progression
      PlayerState A      <- A's own inventory and personal progression

    Player B save:
      WorldState B       <- campaign/shared progression
      PlayerState B      <- B's own inventory and personal progression

    Player C save:
      WorldState C
      PlayerState C

    Player D save:
      WorldState D
      PlayerState D

These must be separate data components with independent load/save/replace behaviour. TASK-001 recommends one save container with separate versioned `world` and `player` sections; RFC-001 formalizes that proposal, which remains subject to owner review and implementation testing.

### WorldState — shared campaign data

The working WorldState categories are:

- Shared world clock and day/night cycle.
- Shared current age (child/adult) and time-travel progression.
- Shared campaign/story milestones, dungeon completion, world gates, switches, mechanisms, doors, and boss defeat state.
- Shared room/floor exploration discoveries. This shares discovery information, not ownership of a map or compass item.
- Globally consumed pickup locations and shared pickup-claim records.
- Shared Epona availability/unlock.
- Shared boss encounter state, including identity, health, phase, and defeat.
- Campaign configuration, including the selected Gold Skulltula collection mode.
- Campaign identity, schema/version metadata, and ordered world revision/checkpoint information.

### PlayerState — individual participant data

The working PlayerState categories are:

- The participant's own inventory, rupees, ammunition, equipment, health, and other personal progression.
- Personally owned dungeon maps, compasses, boss keys, and small keys.
- Personal scarecrow-song recordings.
- Personal Gold Skulltula token count and per-location claim record, regardless of the campaign's chosen collection mode.
- Individually claimable story rewards, including each participant's own Spiritual Stone copy.
- The participant's own Epona riding instance/state, separate from other players' horse instances.
- Other personal reward and claim data identified by the field-by-field save audit.

These are approved ownership directions, not a complete mapping of existing SoH fields. The source audit must still identify exact structs, bitfields, flags, serialization, and migration behaviour. Do not infer ownership of an entire existing struct from these examples.

## Session start: select a world source

1. Participants join a room/session.
2. The game identifies compatible world snapshots for the intended campaign and shows who owns each snapshot and when it was saved.
3. The session admin or another authorized decision-maker chooses which participant's WorldState becomes the starting world.
4. The chosen WorldState is treated as the canonical starting snapshot for this session. This is a selection, not an automatic merge of divergent world histories.
5. Before a participant's local world is replaced, show a short summary of meaningful differences between the selected campaign world and that participant's current world. The summary should cover key details such as current age/time, major story milestones, completed dungeons, and important unlocks.
6. Ask that participant to confirm whether to proceed. If a trustworthy comparison summary is too complex to implement initially, a simple confirmation prompt is an acceptable fallback.
7. If the participant declines, do not overwrite their local save or WorldState and do not silently put them into the campaign.
8. If the participant accepts, preserve a recoverable backup of their current WorldState, then apply only the selected campaign WorldState. Their PlayerState remains unchanged.
9. The selected WorldState becomes the canonical starting world, and accepted world changes become shared campaign progress.

The selected source UI should identify the campaign, source participant, save/checkpoint time, and revision. Stale or incompatible snapshots must be clearly identified. The exact selector layout and campaign-branching workflow remain open.

## During the session

    Selected starting WorldState
               |
               v
       Canonical session WorldState
           /      |      |      \
          v       v      v       v
      Player A Player B Player C Player D
      world    world    world    world
      mirror   mirror   mirror   mirror

      Player A events -> PlayerState A only
      Player B events -> PlayerState B only
      Player C events -> PlayerState C only
      Player D events -> PlayerState D only

Shared events update the canonical WorldState and are replicated/checkpointed to participant world components. Examples include shared time/age changes, dungeon switches, consumed unique pickup locations, unlocked doors, shared boss damage/defeat, and story milestones.

Personal events update only the affected participant's PlayerState. Examples include earning rupees, using ammunition, receiving a personal item, taking damage, learning a scarecrow song, owning/spending a key, or claiming an individual reward. A personal event may cause a separate shared world effect: for example, spending a personal small key changes that player's key count, while the resulting unlocked door is shared.

The system must ensure that a WorldState update cannot accidentally copy a teammate's personal inventory or overwrite the local player's profile.

## Specific campaign rules

### Shared clock and age

- All players use one campaign day/night cycle.
- Child/adult age and time-travel progression are shared; players do not independently remain in different ages.
- Exact clock advancement, pause, and simultaneous time-changing action rules remain technical design questions.

### Exploration, dungeon items, and keys

- Dungeon room/floor exploration discoveries are shared.
- Map and compass item ownership is personal, and each participant may claim the same map/compass reward location once for their own copy (D-026).
- Dungeon maps, compasses, and boss keys are personal PlayerState data.
- Small keys follow D-004: the first claimant receives the key personally, the pickup location becomes globally consumed, and the unlocked door is shared.
- Shared discovery must not accidentally award a map/compass item or copy a teammate's keys.

### Gold Skulltulas

The campaign stores one selected collection mode, shared consistently across all clients:

1. **Shared pickup mode:** First collector receives one token in their own personal count; the location is then globally consumed for everyone.
2. **Individual pickup mode:** Each participant may collect the same location once and receive a token in their own personal count.

In both modes, token counts are personal. The mode is a group/campaign choice, not an independent per-player option. New campaigns default to individual mode; the group may change it only before the first claim, which locks the choice (D-027–D-028). When a legacy save founds a shared-mode campaign, its existing `gsFlags` seed the shared consumed-location set while the founder's token count remains personal (D-029).

### Story rewards and bosses

- Shared dungeon/story completion is recorded once in WorldState.
- Rewards intended for each player are represented by individual claim records and stored in that player's PlayerState.
- Example: player A completes a dungeon and defeats its boss. The dungeon completion and boss defeat become shared. Players B/C/D can later visit the completed dungeon and each claim their own Spiritual Stone copy without repeating the boss fight. Each player can claim their own copy once.
- A boss is one shared encounter with synchronized health, phases, and defeat state. Each eligible player receives their own personal reward.

### Epona and scarecrow songs

- Epona's availability/unlock is shared campaign progression.
- Each participant has their own riding instance/state; the design does not require one shared horse position controlled by all players.
- Scarecrow-song recordings remain personal to the player who learned/recorded them.

## Reconnecting after missing a session

A returning player receives:

- The latest compatible canonical WorldState, subject to the joining confirmation and backup flow.
- Their own saved PlayerState.

They do not receive the inventory, currency, ammunition, keys, equipment, health, scarecrow songs, or personal reward ownership of the player whose world snapshot was selected or of any teammate.

## Example: four players, one absent

- Session 1: A/B/C/D play together and reach 1/3 of a dungeon.
- Session 2: A/B/C continue and reach 2/3. D is absent.
- Session 3: A/B/C/D start again. The admin selects the latest compatible world snapshot, normally one of A/B/C's synchronized copies.
- D reviews the campaign-world change summary and confirms. D's WorldState is brought to 2/3. D's PlayerState remains D's own and is not modified by what A/B/C earned during Session 2.
- If D declines, D's local save remains untouched.

## Durability and recovery constraints

**Anchor room/server lifetime is not campaign lifetime.** The durable source of truth is persisted save data on participant devices: the shared WorldState component and each participant's own PlayerState component. Anchor's room, team cache, and packet queue are temporary coordination/transport facilities. The campaign must remain recoverable after everyone disconnects, a room is closed, the relay restarts, or the relay removes an inactive room.

The intended recovery path is:

1. During a session, each accepted shared-world change is assigned an ordered campaign revision/event identity.
2. The canonical world and participant world mirrors are checkpointed to durable local storage according to a defined commit/acknowledgment policy.
3. On a later session, a participant's saved WorldState can be selected as the new session source.
4. Only that WorldState is copied to the other participants. Each local PlayerState remains unchanged.
5. A missing or stale participant can catch up from the selected durable world snapshot, without querying a historical room on the relay.

A server-side database is not required for this design. Avoid making a paid or always-on host a requirement. A campaign export/import file can be an additional recovery/backup tool, but it should not be the only normal persistence mechanism if every participant already has local durable save storage.

The implementation still needs to define and test:

- What constitutes a committed world change, and when it is considered safely saved.
- Whether a world change is checkpointed to the authoritative participant first, then mirrored, or requires acknowledgments from multiple participant devices before being committed.
- How frequently the full snapshot is written versus journaling/replaying individual world events.
- Atomic writes and recovery if the app or machine crashes during a checkpoint.
- Backups before selected world replacement and rollback after a mistaken selection.
- Campaign identity, source owner, monotonically ordered revision/generation metadata, and visible stale-snapshot detection.
- Idempotent event application and snapshot catch-up when an event is missed.
- Host/admin handoff if the person coordinating the session disconnects.

Anchor's current queue is not durable and is bounded. New session recovery must use the local persisted snapshots, not depend on that queue surviving.

## Important scope boundary

Do not implement a generic "copy the host's whole save" operation. The required operation is specifically:

    target.WorldState = selectedSource.WorldState

while preserving:

    target.PlayerState = target.PlayerState

This is a conceptual contract, not a final code/API name.
