# Session World-State Selection Model

This document captures the owner's proposed session-start workflow and the required separation of persisted shared-world and individual-player data. It is a design model, not an implementation specification.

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

These must be separate data components with independent load/save/replace behaviour. They may ultimately be stored as separate files or as separate records/sections inside one save container; the physical layout is not decided yet.

The shared WorldState includes campaign progression such as world/dungeon flags, shared mechanisms and doors, consumed pickup-location claims, and shared boss/world completion. The personal PlayerState includes that player's own inventory, rupees, ammunition, equipment, health, and individually owned items such as small keys. The precise field-by-field classification remains an open technical task.

## Session start: select a world source

1. Participants join a room/session.
2. The game identifies compatible world snapshots for the intended campaign and shows who owns each snapshot and when it was saved.
3. The session admin or another authorized decision-maker chooses which participant's WorldState becomes the starting world.
4. The chosen WorldState is treated as the canonical starting snapshot for this session. This is a selection, not an automatic merge of divergent world histories.
5. The selected world component is applied to each participant's saved world component. Each participant's own PlayerState is preserved exactly.
6. The session begins from that canonical world, and accepted world changes become the new shared campaign progress.

Before replacing a participant's world component, preserve a recoverable backup. Showing save time, campaign identity, revision/progress summary, and warning about an older snapshot is a strongly recommended safeguard. Exact UI and confirmation rules remain open.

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

      (each world component is a copy/checkpoint)

    Player A events -> PlayerState A only
    Player B events -> PlayerState B only
    Player C events -> PlayerState C only
    Player D events -> PlayerState D only

Shared events (for example, a dungeon switch, consumed chest/key location, unlocked door, or defeated boss) update the canonical world state and are replicated/checkpointed to participants' world components. Personal events (for example, earning rupees, using Deku Nuts, receiving a personal item, taking damage, or owning/spending a key) update only the affected player's player component, except that an associated world effect such as an unlocked door is shared.

The system must ensure that a world-state update cannot accidentally copy a teammate's personal inventory or overwrite the local player's profile.

## Reconnecting after missing a session

A returning player receives:

- The latest canonical/shared WorldState.
- Their own saved PlayerState.

They do **not** receive the inventory, currency, ammo, keys, equipment, health, or personal progression of the player whose world snapshot was selected or of any teammate.

## Example: four players, one absent

- Session 1: A/B/C/D play together and reach 1/3 of a dungeon.
- Session 2: A/B/C continue and reach 2/3. D is absent.
- Session 3: A/B/C/D start again. The admin selects the latest compatible world snapshot, normally one of A/B/C's synchronized copies.
- D's WorldState is brought to 2/3. D's PlayerState remains D's own and is not modified by what A/B/C earned during Session 2.

## Durability and recovery constraints

**Anchor room/server lifetime is not campaign lifetime.** The durable source of truth is persisted save data on participant devices: the shared WorldState component and each participant's own PlayerState component. Anchor's room, team cache, and packet queue are temporary coordination/transport facilities. The campaign must remain recoverable after everyone disconnects, a room is closed, the relay restarts, or the relay removes an inactive room.

The intended recovery path is:

1. During a session, each accepted shared-world change is assigned an ordered campaign revision/event identity.
2. The canonical world and participant world mirrors are checkpointed to durable local storage according to a defined commit/acknowledgment policy.
3. On a later session, a participant's saved WorldState can be selected as the new session source.
4. Only that WorldState is copied to the other participants. Each local PlayerState remains unchanged.
5. A missing or stale participant can catch up from the selected durable world snapshot, without querying a historical room on the relay.

A server-side database is **not required** for this design. Avoid making a paid or always-on host a requirement. A campaign export/import file can be an additional recovery/backup tool, but it should not be the only normal persistence mechanism if every participant already has local durable save storage.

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
