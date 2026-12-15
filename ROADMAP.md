# Proposed Co-op Roadmap

This is an ordering proposal based on the confirmed decisions and current repository audit. It is not authorization to begin every phase without review.

## Current pre-implementation feasibility checkpoint — 2026-12-15

D-071's three independent Claude review rounds have been received and considered. D-072 records the R2 owner dispositions; D-073 records the R3 dispositions. RFC-004 §13 and A9 §6 now contain the paper reconciliation, including the new promotion, crash, tombstone, and deterministic rupee-redo cases. Round 3 rechecked branch heads but did not reread source code, so source pins must still be reverified before source work.

The owner has approved the deterministic host-only crash-state simulator specified in RFC-004 §§10 and 13 as the next task. It must prove the expanded safety cases and conditional liveness before any event protocol is implemented. The simulator has not been started by this documentation checkpoint and must not modify Shipwright, Anchor, HarkinianPad, save-writer/gameplay code, wire protocol, builds, or runtime behavior.

After simulator results are reviewed, separately authorize and prove:
1. TASK-004 durable split-save writer and recovery (Checkpoints 5 and 6), including power-loss flush semantics and verified `.prev`.
2. A minimal gameplay-hook spike (one small-key door plus one chest) to verify every relevant reward/spend is intercepted and the synchronous hook cost is practical.
3. A fixed-primary two-client development prototype with a self-hosted relay, after choosing one common desktop/iOS source line and completing platform/lifecycle prerequisites.
4. D-039 claim/merge coverage, then backup promotion/failover, clocks, and boss work in later stages.

Automatic failover may be omitted only from the first development-playable milestone; primary loss then gates shared play pending D-070 recovery. The complete design still targets automatic failover. The host-only simulator plan is approved as the next task; this reconciliation commit does not start it. Do not begin later stages from this roadmap without separate explicit authorization.

## Phase 0 — Baseline and reproducible test setup

- Pin and document the exact Shipwright, libultraship, HarkinianPad, and Anchor revisions used by each build.
- Build and launch the current Anchor-enabled iOS/iPadOS app.
- Establish two-client testing first, then four-client test scenarios. Prefer two local instances on one PC with separate save/config profiles; verify port and single-instance behavior.
- Reuse existing Shipwright/SoH warp and debug tools. Create only a few reusable test saves/scenarios and automate state tests where practical.
- Add co-op-specific developer controls only when existing tools cannot cover a repeated test. Gate any temporary tools out of release builds.
- **Strict scope limit:** no polished debug panel or large test framework. If isolated dual-instance launching plus existing debug tools are sufficient, stop there and return to gameplay work. Do not spend substantial owner time building testing infrastructure.
- Record source identity, test results, and repeatable failures in BUILD_HISTORY.md and TROUBLESHOOTING.md.

**Exit condition:** A repeatable, low-effort two-client test can verify core changes without replaying long sections of the game.

## Phase 1 — Persistent world/player save model and compatibility identity

- TASK-001's save-system audit is complete; use `SAVE_SYSTEM_AUDIT.md` as evidence and finish/review RFC-001's field/bit ownership table.
- Current proposal: retain one save container with separate versioned `world` and `player` sections using ownership-mask serializers. Confirm the RFC and validate migration/round-trip behavior before implementation; do not treat the draft as approved or implemented.
- Map the confirmed shared clock/day-night and shared age/time-travel progression into WorldState.
- Map personal scarecrow songs, maps, compasses, boss keys, small keys, personal reward claims, and individual collectible counts into PlayerState where appropriate.
- Define shared exploration discoveries, Epona unlock, campaign Skulltula mode, global pickup claims, and per-player reward claims in the correct state layer.
- Define a durable campaign ID, participant identity/profile ID, and world revision/generation metadata.
- Define network protocol, world-save schema, and player-save schema versions.
- Design snapshot validation, atomic writes, backups, rollback, and migration before large-scale state sync.

**Exit condition:** A test harness can serialize, validate, save, restore, and compare world and player components independently. Updating one component cannot change the other.

## Phase 2 — Session creation and WorldState reconciliation

- On session start/resume, collect compatible saved WorldState snapshots from every participating player in the same campaign. No participant, including the host or session starter, is selected as the whole-world authority.
- Show provenance and compatibility metadata for the contributing snapshots: participant, campaign identity, save/checkpoint time, schema/mask versions, revision, and progress summary.
- Merge the inputs using explicit field-specific rules, retaining the greatest valid shared progress represented across all participants. For example, merge A/C dungeon completion from one save with A/B from another to produce A/B/C.
- Do not use blanket numeric maximum or bitwise OR. Define conflict rules for mutable/non-monotonic fields; do not silently choose one participant's snapshot when conflicts occur.
- Reject incompatible or unrelated campaign snapshots safely and visibly; never blend different campaign identities.
- Before each participant applies the merged result, show a summary of meaningful differences and ask them to confirm. A simple confirmation prompt is an acceptable first implementation if a detailed comparison is too complex.
- Preserve a recoverable backup of each accepting participant's current WorldState before applying the merged result.
- Apply only the merged WorldState; preserve every target's existing PlayerState and local U/T data.
- A participant who declines must not have their local save or WorldState overwritten.

**Exit condition:** Divergent compatible snapshots combine all approved shared progress (including the A/C plus A/B example) into one merged campaign WorldState, which each accepting participant can apply without modifying any player component; declining leaves that participant's local data untouched. The field-by-field merge table and mutable-field conflict rules must be approved before runtime implementation.

## Phase 3 — Durable shared-world persistence and reconnect

- Treat Anchor rooms, team cache, and event queue as temporary transport/session infrastructure, not durable campaign storage.
- Persist accepted shared-world changes into participant-local WorldState components. Preserve each participant's own PlayerState.
- Define a revisioned checkpoint/acknowledgment policy and acceptable crash-loss window before building higher-level gameplay features.
- Use atomic writes, recoverable backups, and snapshot validation. Ensure no server-side database or paid always-on host is required for campaign durability.
- On reconnect or new room creation, reconcile every participating player's compatible saved WorldState using D-039 field-specific merge rules; detect stale/incompatible snapshots and missing events without choosing one latest snapshot as whole-world authority.
- Ensure the session can be recreated after all clients disconnect, the room expires, or the Anchor server restarts.
- Add safe recovery for interrupted saves and older snapshots.

**Exit condition:** Reproduce the four-player absent-player example across separate sessions, including a complete server restart and with no persistent server database, while proving each returning player's personal save is unchanged and already checkpointed world progress survives.

## Phase 4 — Item claims, small keys, Skulltulas, and doors

- Make globally unique pickup locations stable, globally claimed IDs.
- Resolve simultaneous claims authoritatively so a unique pickup cannot be awarded twice.
- Keep unique item/key awards in the claimant's personal inventory while consuming the shared pickup location.
- Implement both approved Gold Skulltula modes: first-claim global consumption, or one personal claim per participant at the same location. New campaigns default to individual mode; the group may change the mode only before the first claim, which locks it (D-027–D-028). Synchronize the selected campaign rule to all clients.
- When a legacy save founds a shared-mode campaign, seed the shared consumed-location set from its existing `gsFlags` while keeping the founder's token count personal (D-029).
- Allow every participant to claim the same map or compass reward location once for their own copy (D-026).
- Keep a player's small-key count personal. When that player spends a key, debit only their inventory and synchronize the unlocked door as shared WorldState.
- Support the per-player reward-claim model for collectibles that are individually claimable.
- Test absent owners and ensure keys, tokens, and rewards are not silently transferred or duplicated.

**Exit condition:** Concurrent pickup tests, both Skulltula modes, and key/door tests satisfy D-004 and D-018.

## Phase 5 — Shared dungeon exploration and mechanisms

- Support players taking separate dungeon branches/rooms.
- Synchronize appropriate shared switches, doors, barriers, chests, and mechanisms.
- Synchronize room/floor exploration discoveries while retaining personal map/compass item ownership.
- Ensure world flags remain consistent when players enter a room at different times.
- Handle actor reinitialization when a player enters a scene after another player changed it.

**Exit condition:** A dungeon can be explored concurrently without forcing player position/room synchronization, and map/compass ownership remains personal.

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
- Make boss/dungeon completion shared while recording and distributing each participant's personal reward claim separately.
- Allow an eligible participant to claim their personal reward after the shared boss is already defeated, without respawning/replaying the boss.

**Exit condition:** Representative boss fights complete reliably with two and four players; each eligible participant can claim their own reward once.

## Phase 8 — Full vanilla quest progression and edge cases

- Cover shared story flags, dungeon completion, shared age/time-travel progression, shared day/night time, and player-specific cutscenes or reward claims.
- Implement shared Epona unlock with independent player riding instances.
- Keep scarecrow songs personal.
- Implement the remaining unresolved bottle, trade-item, and unusual quest-reward classifications from the reviewed ownership table; do not reopen personal heart/health, wallet, equipment, song, or heart-piece rules already confirmed in D-024.
- Test save/load, death, scene transitions, host loss, reconnect, and simultaneous actions.
- Complete the vanilla campaign cooperatively before beginning Randomizer compatibility.

**Exit condition:** A vanilla campaign can be completed cooperatively without manual save editing or out-of-band state synchronization. Randomizer support remains deferred.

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
