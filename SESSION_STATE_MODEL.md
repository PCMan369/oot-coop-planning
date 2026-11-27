# Session World-State Selection Model

This document captures the owner's proposed session-start workflow and turns it into a testable working model. It is a design note, not an implementation spec.

## Saved data before the session

Each participant has two independent saved layers:

```text
Player A:  World snapshot A  +  Player profile A
Player B:  World snapshot B  +  Player profile B
Player C:  World snapshot C  +  Player profile C
Player D:  World snapshot D  +  Player profile D
```

The world snapshot contains campaign progress. The player profile contains that participant's personal progression and inventory.

## Session start

1. Participants join a room/session.
2. The game displays the available world snapshots for the campaign/participants.
3. The session admin or designated decision-maker selects which participant's world snapshot to use.
4. That snapshot becomes the canonical starting world for this session.
5. The selected world layer is applied to every participant's world-state copy. Their player profiles are not changed.

This is a selection operation, not a merge of divergent world histories. The selected world is the source of truth for the session. Automatic merge rules are not part of the first design.

## During the session

```text
                    Shared world events
                           |
                           v
                 Canonical session world
                    /    |    \\
                   v     v     v
             Player A  Player B  Player C ...
             world     world     world
             mirror    mirror    mirror

Player-specific changes stay separate:
Player A events -> Player profile A
Player B events -> Player profile B
Player C events -> Player profile C
```

Shared events (for example, a dungeon switch, consumed chest location, or unlocked door) update the canonical world and are replicated/checkpointed to participants' world mirrors. Personal events (for example, earning rupees, receiving Deku Nuts, collecting personal items, or holding keys) update only the affected player's profile.

## Reconnecting after missing a session

A returning player receives:

- The latest canonical/shared world snapshot.
- Their own saved player profile.

They do **not** receive the inventory, currency, ammo, keys, or personal progression of the player whose world snapshot was selected or of any teammate.

## Why this matches the no-paid-hosting constraint

The existing Anchor relay currently holds team state in memory and is not a permanent database. A local world-state mirror on each participant's device can provide durable copies without requiring a paid always-on database. The relay can coordinate the live session, but it must not be the sole durable copy of campaign progress.

This needs additional engineering: reliable checkpointing, conflict/version metadata, atomic writes, crash recovery, and a clear source-selection screen. A source snapshot should display its owner, save time, campaign identity, and progress summary. Preserving a pre-apply backup is strongly recommended.

## Example: four players, one absent

- Session 1: A/B/C/D play together and reach 1/3 of a dungeon.
- Session 2: A/B/C continue and reach 2/3. D is absent.
- Session 3: A/B/C/D start again. The admin selects the latest world snapshot (normally one of A/B/C's synchronized copies).
- D's world layer is brought to 2/3. D's personal profile remains unchanged by what A/B/C earned during Session 2.

The test case must also cover the reverse mistake: choosing D's stale 1/3 snapshot should be visibly identified as old and should require deliberate confirmation, with a backup available.
