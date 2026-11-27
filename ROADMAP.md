# Proposed Co-op Roadmap

This is an ordering proposal based on the confirmed decisions and current repository audit. It is not authorization to begin every phase without review.

## Phase 0 — Baseline and reproducible test setup

- Pin and document the exact Shipwright, libultraship, HarkinianPad, and Anchor revisions used by each build.
- Build and launch the current Anchor-enabled iOS/iPadOS app.
- Establish two-client testing first, then four-client test scenarios.
- Record which packets, save fields, actors, and world interactions already synchronize.
- Identify a small repeatable test save/campaign that does not contain copyrighted game data in Git.
- Start recording build results and repeatable issues in BUILD_HISTORY.md and TROUBLESHOOTING.md.

**Exit condition:** We can reproduce the same baseline and distinguish existing functionality from missing co-op features.

## Phase 1 — Persistent world/player save model and compatibility identity

- Audit SoH's save creation, serialization, load/save hooks, slots, and platform-specific storage.
- Define independently serializable WorldState and PlayerState components in each participant's persisted save data. Decide whether they live in separate files or separate sections/records in one container based on the code audit.
- Define a complete field-by-field ownership map. Do not guess whether a field is shared or personal.
- Define a durable campaign ID, participant identity/profile ID, and world revision/generation metadata.
- Define globally unique pickup-location IDs and claim records.
- Define network protocol, world-save schema, and player-save schema versions.
- Design snapshot validation, atomic writes, backups, rollback, and migration before large-scale state sync.

**Exit condition:** A test harness can serialize, validate, save, restore, and compare world and player components independently. Updating one component cannot change the other.

## Phase 2 — Session creation and world-source selection

- On session start, show compatible world snapshots available from participants.
- Show useful metadata: owner, campaign identity, save/checkpoint time, schema version, revision, and progress summary.
- Let the session admin/authorized selector choose the initial world snapshot.
- Preserve a recoverable backup of each participant's current world component before replacement.
- Apply only the selected source's WorldState to participants; preserve every target's existing PlayerState.
- Make the selected snapshot the canonical session world and synchronize only the world layer to the group.
- Reject incompatible campaign/schema revisions safely; visibly warn about stale snapshots and require deliberate confirmation if the owner approves that UX.

**Exit condition:** Starting from Player A's world snapshot updates all participant world components without modifying any player component.

## Phase 3 — Durable shared-world persistence and reconnect

- Treat Anchor rooms, team cache, and event queue as temporary transport/session infrastructure, not durable campaign storage.
- Persist accepted shared-world changes into participant-local WorldState components. Preserve each participant's own PlayerState.
- Define a revisioned checkpoint/acknowledgment policy and acceptable crash-loss window before building higher-level gameplay features.
- Use atomic writes, recoverable backups, and snapshot validation. Ensure no server-side database or paid always-on host is required for campaign durability.
- On reconnect or new room creation, recover from the latest compatible participant WorldState snapshot; detect stale revisions and missing events.
- Ensure the session can be recreated after all clients disconnect, the room expires, or the Anchor server restarts.
- Add safe recovery for interrupted saves and older snapshots.

**Exit condition:** Reproduce the four-player absent-player example across separate sessions, including a complete server restart and with no persistent server database, while proving each returning player's personal save is unchanged and already checkpointed world progress survives.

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
