# Proposed Co-op Roadmap

This is an ordering proposal based on the confirmed decisions and current repository audit. It is not authorization to begin every phase without review.

## Phase 0 — Baseline and reproducible test setup

- Pin and document the exact Shipwright, libultraship, HarkinianPad, and Anchor revisions used by each build.
- Build and launch the current Anchor-enabled iOS/iPadOS app.
- Establish two-client testing first, then four-client test scenarios.
- Record which packets, save fields, actors, and world interactions already synchronize.
- Identify a small repeatable test save/campaign that does not contain copyrighted game data in Git.

**Exit condition:** We can reproduce the same baseline and distinguish existing functionality from missing co-op features.

## Phase 1 — Campaign/player data model and compatibility identity

- Define a durable campaign ID and per-player identity/profile.
- Define separate `WorldState` and `PlayerState` schemas.
- Define pickup-location identifiers and claim records.
- Define network protocol and campaign-save schema versions.
- Add exact multiplayer-version compatibility checks across platforms.
- Design snapshots, checkpoints, rollback, and migration strategy before large-scale state sync.

**Exit condition:** A test harness can serialize, validate, save, restore, and compare world and player data independently.

## Phase 2 — Session creation and world-source selection

- On session start, show each participant's available world snapshot.
- Show useful metadata: owner, campaign identity, save/checkpoint time, schema version, and progress summary.
- Let the session admin/authorized selector choose the initial world snapshot.
- Preserve a backup before propagating the selected snapshot.
- Make the selected snapshot the canonical session world and synchronize only the world layer to the group.
- Reject incompatible campaign/schema revisions safely.

**Exit condition:** Starting from Player A's world snapshot updates all participant world copies without modifying any player profile.

## Phase 3 — Durable shared-world persistence and reconnect

- Ensure shared world progress survives everyone disconnecting, client restarts, and Anchor server restarts.
- Do not depend on Anchor's current in-memory room/team cache as the only long-term save.
- Checkpoint accepted shared events and snapshots.
- On reconnect, apply the latest canonical world state to the returning player's world layer while restoring that player's own personal layer.
- Add safe recovery for interrupted saves and older snapshots.

**Exit condition:** Reproduce the four-player absent-player example across separate sessions, including a complete server restart.

## Phase 4 — Item claims, small keys, and doors

- Make each pickup location a stable, globally claimed ID.
- Resolve simultaneous claims authoritatively so only one player receives a unique pickup.
- Keep the item/key award in the claimant's personal inventory.
- Keep the location empty for all players afterward.
- When a player spends a small key, debit only that player's personal key count and synchronize the unlocked door as shared world state.
- Test absent owners and ensure keys are not silently moved or duplicated.

**Exit condition:** Concurrent pickup tests and key/door tests satisfy D-004.

## Phase 5 — Shared dungeon exploration and mechanisms

- Support players taking separate dungeon branches/rooms.
- Synchronize appropriate shared switches, doors, barriers, chests, and mechanisms.
- Ensure world flags remain consistent when players enter a room at different times.
- Handle actor reinitialization when a player enters a scene after another player changed it.

**Exit condition:** A dungeon can be explored concurrently without forcing player position/room synchronization.

## Phase 6 — Shared ordinary enemies

- Assign stable identities to relevant enemies.
- Synchronize spawn/despawn, health/damage, death, and essential actor state.
- Define authority for enemy state and duplicate damage events.
- Test multiple players attacking the same enemy and players entering/leaving the area.
- Expand to more complicated enemy logic only after simple enemies are reliable.

**Exit condition:** Ordinary enemies behave as one shared world entity for all present players.

## Phase 7 — Bosses and minibosses

- Synchronize boss identity, health, phases, vulnerability, attacks, and defeat state.
- Define behavior when a player dies, disconnects, or enters late.
- Award shared world completion while keeping player-specific rewards governed by the item rules.

**Exit condition:** Representative boss fights complete reliably with two and four players.

## Phase 8 — Full quest progression and edge cases

- Cover story flags, dungeon completion, quest items, age changes, cutscenes, transitions, and other progression gates.
- Resolve which rewards are per-player, globally unique, or governed by an SoH/co-op setting.
- Test save/load, death, scene transitions, host loss, reconnect, and simultaneous actions.
- Treat randomizer support as a separate compatibility effort unless explicitly brought into scope.

**Exit condition:** A vanilla campaign can be completed cooperatively without manual save editing or out-of-band state synchronization.

## Phase 9 — Cross-platform compatibility and self-build experience

- Build the same commit/release for Windows, Linux x86_64, macOS Intel/Apple Silicon, and iOS/iPadOS.
- Add a guided desktop self-build start page and platform-specific scripts.
- Add cross-platform handshake tests and enforce one multiplayer release/protocol version.
- Validate mixed sessions, such as Windows + CachyOS + Mac + iPad.
- Keep platform-specific code isolated from shared gameplay/network rules.

**Exit condition:** The same tagged multiplayer version works across all confirmed target platforms and family members can build their own desktop copies.

## Phase 10 — Release readiness

- Document setup, legal game-data import, controller configuration, hosting, backups, and troubleshooting.
- Create regression saves and a release test checklist.
- Publish source tags and matching build instructions.
- Keep mobile distribution/signing guidance separate from the desktop build workflow.
