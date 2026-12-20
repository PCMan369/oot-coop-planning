# Proposed Co-op Roadmap

This is an ordering proposal based on the confirmed decisions and current repository audit. It is not authorization to begin every phase without review.

## Latest development direction — C5 accepted; Enemy AI is next (2026-12-20)

TASK-004 C5 is accepted under D-076 at Shipwright ba543490519985e9929ac0e6e6f8bb104ea96de8, with the platform, migration, and erase-test limitations recorded in TASK-004_CHECKPOINT5_FINAL_REVIEW.md. The owner has chosen to stop expanding save-system validation for now and move into gameplay development.

The next task is TASK-005, Shared Ordinary Enemy Behavior (Enemy AI), aligned with Phase 6 below. Start with a source audit and a small two-client vertical slice using existing developer tools.

C6 is deferred—not canceled—until after both core multiplayer and Enemy AI feature milestones are built. While C6 is deferred, normal split-format runtime writes remain disabled and migration remains default-OFF. Do not bypass this boundary from gameplay code.

## Latest planning checkpoint — D-039 field merge contract consolidated (2026-12-15)

The paper-only D-039 planning checkpoint is complete. [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md) consolidates the approved merge rules and identifies the remaining source/schema gates. No implementation was started. The existing proposed sequence remains: TASK-004 Checkpoints 5/6 first (separate authorization required), then the smallest gameplay-hook spike, then network/relay and fixed-primary work; D-039 merge-engine implementation follows its claim/schema/area/milestone prerequisites and requires its own authorization.

## Latest validation checkpoint — host-only deterministic simulator complete (2026-12-15)

The owner-approved host-only RFC-004 §§10/13 simulator is implemented. All 56 named §10.3 scenarios pass, along with 18 simulator-specific unit tests and Python compilation. The owner independently reran the scenario matrix and unit tests on CachyOS after updating to planning-repo main commit `912d093`; both passed (56/56 and 18/18). Read [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md) for the exact modeled behavior, test results, safety/conditional-liveness interpretation, and limitations.

This is a successful **design-model** checkpoint, not production readiness. The simulator uses in-memory durable slots and a deterministic message scheduler; it does not prove filesystem/power-loss durability, real networking, gameplay integration, platform lifecycle, production canonicalization, or finalized worst-case snapshot sizing. D-039 conflicts outside its implemented field subset fail closed. Claude Round 3 did not repeat the original source audit, so live source pins must be reverified before later source work.

The next stages still require separate authorization and evidence:
1. TASK-004 durable split-save writer and recovery (Checkpoints 5 and 6), including real filesystem flush semantics and verified `.prev`.
2. A minimal gameplay-hook spike (one small-key door plus one chest) to verify all relevant reward/spend paths and synchronous hook cost.
3. A fixed-primary two-client prototype with self-hosted relay, after choosing a common desktop/iOS source line and completing platform/lifecycle prerequisites.
4. Remaining D-039 claim/merge implementation, followed by production relay/network, promotion/failover, clocks, and boss work in later stages.

Automatic failover remains a full-design goal. The first development-playable milestone may omit automatic failover only if primary loss gates shared play pending D-070 recovery. **Simulator completion does not authorize any of these later stages.**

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
