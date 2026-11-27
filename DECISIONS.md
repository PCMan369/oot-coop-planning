# Confirmed Decisions

Only owner-confirmed requirements belong here. New ideas belong in OPEN_QUESTIONS.md until approved.

## D-001 — Separate shared world state from player state

**Status: Confirmed**  
**Date: 2026-11-27**

Store and synchronize campaign/world progression separately from each player's personal progression.

- **World state** is shared by the campaign and includes shared exploration/progression, such as world and dungeon flags, opened/consumed pickup locations, shared mechanisms, door state, and boss/world completion state.
- **Player state** remains personal. A shared-world update must not copy another player's rupees, Deku Nuts, other ammunition, items, equipment, health, or other personal progression.
- The precise field-by-field schema remains to be designed and tested; the categories above are the working separation.

## D-002 — Choose a world-state source at session start

**Status: Confirmed concept; exact UI and overwrite timing remain open**  
**Date: 2026-11-27**

At the beginning of a group session, ask which participant's saved world state should be used. The session admin/host, or another authorized person, chooses the source. That selected world snapshot becomes the starting shared world for the session. The selected world progression is then synchronized to the other participants' world-state copies, while their player-state copies remain untouched.

This is intended to make a returning/absent player catch up on world progression without receiving another player's personal items or currency.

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

**Status: Confirmed as an approach; individual settings remain undecided**  
**Date: 2026-11-27**

For uncertain or intentionally different behaviours, consider a setting that selects normal Ship of Harkinian behaviour versus the co-op-specific behaviour. These should be synchronized as campaign/session configuration so players do not run contradictory rules. Do not make core guarantees such as unique key pickups and player/world save separation optional.

Suggested labels: SoH behaviour and Co-op behaviour. The precise wording and per-feature list are not final.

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

Each participant's persistent save data must keep the shared world state and that participant's personal player state as separately serialized, independently replaceable components.

- A session-start world selection replaces/synchronizes only the participants' **world-state component**.
- Each participant's **player-state component** remains their own and must not be overwritten by the selected world owner's player data.
- During a session, accepted shared-world changes update the canonical campaign state and are checkpointed to participant world-state copies.
- A returning participant receives the latest world-state component while retaining their own player-state component.
- The exact field mapping, serialization schema, migration, and whether the components occupy separate physical files or separate records/sections in one save container remain open technical decisions.
- Existing whole-SaveContext synchronization/merge behaviour must be audited and replaced or adapted; it is not the desired long-term save boundary.


## D-011 — Campaign durability must not depend on Anchor room/server lifetime

**Status: Confirmed design requirement**  
**Date: 2026-11-27**

Anchor rooms and the relay server are temporary session infrastructure, not the permanent home of campaign progress.

- The persistent WorldState and each participant's persistent PlayerState are the durable campaign data.
- Closing a room, everyone disconnecting, or restarting the relay must not erase progress that has already been successfully checkpointed to participant saves.
- A new session must be able to select a participant's saved WorldState and rebuild the session while preserving every participant's own PlayerState.
- The project does not require a permanent server-side database merely to preserve campaign progress.
- Changes that have not yet been durably checkpointed may be lost in a crash or sudden shutdown. The implementation must define and test an acceptable checkpoint/acknowledgment strategy.
