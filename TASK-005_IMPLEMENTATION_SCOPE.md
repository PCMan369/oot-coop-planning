# TASK-005 — Phase B bounded implementation scope

**Status (updated 2026-12-26):** The respawn actor-teardown correction at `c080498eacfd201b0d4d0595dd9a1b12705dcdfa` passed owner-reported two-client builds and focused respawn checks in both directions. The initial-snapshot retry candidate is on `task-005-reentry-handshake` at `adb53a4c8695de10fe37fd25a39bbc8715a7d33f`; its standalone `enemy_sync_tests` host suite passed 1/1. The owner subsequently reported both-client build/launch and a focused gameplay smoke test passed: shared enemy visibility and damage, synchronization through one player's leave, and enemy visibility after death/respawn. The target SHA is inferred from the active task instructions rather than separately echoed by the owner in that test report; exact commands/toolchains/logs were not supplied. This is smoke-test evidence, not exhaustive re-entry or solo-fallback validation. The candidate is ready for the planned read-only Claude review. See [the regression and re-entry report](TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md). Older candidate statuses below are historical checkpoints.
**Date:** 2026-12-20  
**Design authority:** G1 approved by the owner on 2026-12-20.  
**Source base:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`  
**Implementation branch:** `task-005-shared-enemy-ai`

## 1. In-game result

The first slice is one shared **red Tektite** in Death Mountain Trail (scene 96).

- Both players see one enemy moving and reacting as the same encounter.
- Either player can hit it. An accepted hit changes its health once, and both players see the same reaction/state.
- When it is defeated, both clients agree it is gone. The encounter cannot be undone by a late or returning client.
- A player who joins after the encounter starts receives the current enemy state rather than a fresh duplicate.
- If Player B leaves and returns while Player A remains in the area, B sees the same live or defeated enemy state.
- Original single-player AI/targeting remains the fallback whenever Anchor co-op is inactive or no remote teammate is present in the enemy's area.
- In a multiplayer area, one living player is sufficient. The authority chooses the nearest eligible living player in the same team/scene/room, whether local or remote; no party quorum or simultaneous engagement is required.
- A teammate may stay away from the encounter while another player fights. Players outside the exact area, dead, disconnected, or lacking a live remote-player actor are excluded from target selection.
- The authority still advances one AI instance and one attack collider. Remote players can receive enemy-aligned damage even when PvP is disabled; that mode must continue to block teammate weapon damage.

This replaces the former authority-player-only targeting limitation. Selected-player metrics are applied before `EnTite_CheckDamage()` and stay active through the authoritative Tektite AI action, so player-relative damage reactions and AI decisions use the same target. The engine's local-player metrics are restored immediately after the action, before the remaining movement/update path. Existing Tektite distance/angle thresholds are unchanged. If no remote teammate is present in the area, the native local-player metrics and ordinary single-player path are left untouched.

The exact test room and static actor-list index will be recorded from the in-game debug actor listing before runtime testing. They will not be guessed from the scene number. Sync stays inactive until both TestTektiteRoom and TestTektiteActorListIndex are configured to the observed values.

## 2. Approved architecture boundary

- One generic enemy-sync manager and one shared packet/state path.
- One common identity/lifecycle registry using ObjectExtension metadata; do not change the raw `Actor` structure layout.
- One narrow red-Tektite adapter for the actor-specific state needed to mirror its movement, action, hit reaction, and death.
- The area authority is the only client that advances authoritative Tektite AI and accepts damage outcomes. Other clients mirror its state.
- Initial authority discovery uses a team request exchange before a 90-frame no-response claim. Once selected, authority remains sticky for that area session; there is no seamless authority handoff.
- The initial two-client proof keeps the selected authority connected while the other player joins, leaves, and re-enters. Seamless authority handoff is not part of this slice; if the authority leaves, continuity is not guaranteed.
- Actor/game state changes and packet handlers run on the game thread. Do not read or mutate live Actor state from the network thread.

## 3. Message contract

Use the four approved message types:

1. `ENEMY_STATE_REQUEST` — a joining client asks for the current state of the area.
2. `ENEMY_STATE_SNAPSHOT` — the current area authority replies directly with live enemy records, defeated-instance tombstones, the area/session identity, and the sequence high-water mark.
3. `ENEMY_DAMAGE_REQUEST` — a client reports a locally detected hit for validation/application by the area authority. Each request has a unique request ID.
4. `ENEMY_STATE_UPDATE` — the authority publishes sequenced changes, including accepted damage, Tektite state/transform updates, spawn/removal, and defeat.

Every message is bound to the exact team, session/area, and enemy identity. The authority rejects duplicate request IDs, stale sequence numbers, wrong-area requests, and requests for an already-defeated instance. Damage requests are acknowledged and retried with bounded attempts; duplicate retries receive the stored outcome without applying damage again. The authority samples state each game frame but suppresses unchanged state broadcasts. A snapshot is sent by the live area authority; do not reuse `UPDATE_TEAM_STATE` or rely on durable relay storage.

## 4. Enemy identity and limits

- First support is for statically placed red Tektites in the selected scene/room.
- Static identity includes the session/area key, actor-list index, actor ID, and actor params. The first slice requires the exact room and actor-list index via TestTektiteRoom and TestTektiteActorListIndex; unset values disable synchronization.
- Dynamic/child-spawned enemies and blue Tektites are excluded from the first slice.
- Keep defeated instances as session-only tombstones while the shared area encounter remains active. No SaveContext writes or persistent enemy world state.

## 5. Expected implementation files

Keep the diff to the smallest practical set, expected to be:

- `soh/soh/Network/Anchor/Anchor.h`
- `soh/soh/Network/Anchor/Anchor.cpp`
- `soh/soh/Network/Anchor/HookHandlers.cpp`
- `soh/soh/Network/Anchor/DummyPlayer.cpp` for remote-player enemy-hit collision handling
- A single `EnemySyncManager` header/source pair under `soh/soh/Network/Anchor/`
- One focused packet implementation under `soh/soh/Network/Anchor/Packets/` (or split only if it materially improves clarity)
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c` and `.h` for the narrow adapter
- soh/soh/Network/Anchor/EnemySyncProtocol.h for reusable pure protocol checks.
- enemy_sync_tests/CMakeLists.txt and enemy_sync_tests/tests/EnemySyncProtocolTest.cpp for standalone host tests of identity, area/pinned room, authority, sequence, duplicate request, and tombstone logic.

Avoid changing `z64actor.h`, creating a new test framework, or adding a broad generic actor framework. The existing client-version check should be moved off the network-thread map-read path only if needed to safely process the new messages; do not turn this slice into a broad Anchor thread-safety rewrite.

## 6. Acceptance evidence for this slice

Use EAI-01 through EAI-08 from the Phase A audit:

- EAI-01: ordinary single-player Tektite behavior is unchanged.
- EAI-02: two clients in the same exact area see one logical instance.
- EAI-03: one hit produces one consistent health/reaction update.
- EAI-04: duplicate/retried/near-simultaneous hit requests do not double-apply.
- EAI-05: defeat and despawn are shared; local effects/drops remain local and do not merge player inventory.
- EAI-06: a late entrant receives current live/defeated state without a duplicate.
- EAI-07: B leaves/re-enters while authority A stays; no duplicate or resurrection.
- EAI-08: transition/unload does not apply old state to a later actor or leave stale actor references.
- EAI-09: with Anchor disabled, the original local Tektite AI and combat path remain unchanged.
- EAI-10: with Anchor enabled but no teammate in the enemy's area, a one-player encounter behaves normally.
- EAI-11: in one shared area, one player can fight while a teammate stays distant; the enemy targets the nearest eligible living player without waiting for the teammate.
- EAI-12: when the remote teammate is the nearest eligible target, the Tektite attacks that player and the player receives enemy damage with PvP disabled, while teammate weapon damage remains blocked.

Verification at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`: the full `soh` target built successfully on both the CachyOS MacBook and desktop; standalone EnemySyncProtocol host tests passed. The two-client runtime test confirmed both clients connected, identified the same red Tektite, observed shared targeting and movement/state, and observed shared enemy damage/death state. A focused follow-up reproduced H1: the remote player receives the hit reaction but loses no health, while the authority-side player takes normal Tektite damage. H4's authority-camera/culling scenario and H3's hammer-distance scenario have not yet been runtime-tested. These results validate the tested prototype scenario, not automatic enemy discovery or broader enemy support. No source changes were made during testing.

## 7. Explicit exclusions and stop conditions

Out of scope for the current Tektite slice: other enemy adapters, blue Tektites, bosses/minibosses, shared loot/inventory/rewards, persistent enemy saves, SaveContext/split-save changes, C6, mobile qualification, four-player qualification, broad Anchor/relay redesign, and PR/merge. Bounded authority continuity is now required work under D-083, not an exclusion. Automatic discovery/identity/registration is required before expanding enemy support under D-082.

Stop and return to the owner if correct Tektite mirroring requires a broad actor-engine rewrite, a change to the approved authority/message contract, durable save writes, or a larger network-thread redesign.

## 8. Phase B implementation and test status

The owner authorized Phase B under D-079 and confirmed the single-player/independent-encounter requirement under D-080. The revised implementation is committed on `task-005-shared-enemy-ai` at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`. The exact tested revision built successfully on both CachyOS systems, passed the standalone EnemySyncProtocol host tests, and passed the initial two-client shared-targeting/movement/enemy-damage-and-death test. A focused follow-up confirmed that a remote player can receive the Tektite hit reaction without losing health (H1). The code review and engine-source checks are recorded in [TASK-005_CLAUDE_REVIEW_3.md](TASK-005_CLAUDE_REVIEW_3.md) and the subsequent review notes. No source modifications have been made since the tested commit. The prototype remains deliberately limited to a manually pinned red Tektite in scene 96; automatic discovery/registration is not implemented.


## 9. Focused Tektite corrective pass — implementation checkpoint

Keep this pass restricted to the existing red-Tektite prototype. Preserve its working shared targeting, movement/state mirroring, enemy damage/death synchronization, single-player fallback, and native targeting thresholds.

Candidate source branch: `task-005-tektite-corrections`  
Candidate SHA: `b68a18c8e6a0c74c68015afdd70e62429480912a`  
Baseline branch/SHA remains unchanged: `task-005-shared-enemy-ai` / `d904f0c3fa23ce0e89430d22331d9728d8db08c6`.  
Read-only independent review packet: [TASK-005_CLAUDE_REVIEW_4.md](TASK-005_CLAUDE_REVIEW_4.md).

- **H1 — remote-player damage:** corrective code now reads actual Tektite toucher damage/effect, subtracts dummy bumper defense, applies the existing Ivan co-op multiplier when enabled, and converts damage into the receiver's eight-health-unit packet scale. A Tektite damage value of 8 is sent as packet damage 1. The previous dummy weapon damage table is no longer used for enemy contact.
- **H2 — collision scope:** enemy-aligned AC acceptance is gated to the active pinned Tektite encounter, current area authority, exact area membership, live dummy actor, and current selected remote target. The post-hit path rechecks the active registered attacker and selected recipient. Player-aligned attacks still use the existing dummy weapon damage table when PvP is enabled; PvP-off player weapon damage remains blocked. Other enemies in the pinned room may still react to the dummy due to engine type-bit matching, but must not forward damage packets; this same-room reaction limitation is accepted for the one-enemy prototype.
- **H3 — hammer reaction:** `EnTite_CheckDamage` now receives the local player's XZ distance separately for the native 400-unit hammer-ground test. Selected-target metrics stay active for normal damage reactions and the Tektite AI action.
- **H4 — authority camera culling:** the active registered authoritative Tektite may register its MID_LUNGE attack independent of its own camera culling flag. Dummy player actors have update culling disabled so their AC collider continues to update off-camera; draw culling is not disabled.
- **M1 — linkage/build:** the exact corrective candidate `b68a18c8e6a0c74c68015afdd70e62429480912a` successfully completed full `soh` builds on both the desktop and Chromebook (Jasper Lake).
- **H5 — authority departure/handoff (confirmed by two-client runtime test):** when the authority leaves the area, the remaining follower's Tektite freezes. The same freeze occurs when the authority pauses (D-084). This is no longer an accepted limitation; a bounded authority re-election/state-continuity fix with pause-aware eligibility is required after the outstanding H2–H4 checks.
- **H6 — target switching/eligibility polish:** leave current nearest-target behavior unchanged for now; revisit only if later runtime testing demonstrates a real problem. Paused-player eligibility is not optional polish; it is required under D-084.

**Current verification:** the standalone EnemySyncProtocol host suite passes with 63 assertions under GNU C++ 14.2.0 using `-Wall -Wextra -Wpedantic -Werror`. The exact corrective candidate also built fully on both CachyOS systems. H1 remote health damage and knockback passed runtime testing with both authority directions. H2 collision isolation, H3 hammer-distance, and H4 off-camera/culling runtime checks remain open; the candidate has not yet had its deferred Claude review. Detailed runtime evidence: [TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md](TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md).

The candidate build and the two-direction H1 damage/knockback runtime check are now complete. Before treating the corrective pass as fully verified, run the remaining focused two-client checks: (1) unrelated enemy collisions do not forward damage; (2) PvP-on player-aligned damage still works and PvP-off teammate weapons remain blocked; (3) hammer reaction uses the local hammerer's distance; (4) authority-off-camera remote target still receives Tektite attacks; and (5) existing shared targeting/state/death behavior remains intact. Keep exact source SHAs frozen for each gate. The next required system work is automatic enemy discovery/identity/registration coordinated with bounded authority continuity and pause-aware simulation/target eligibility. Design the stable identity/lifecycle registry first so handoff state and pause-resume reconciliation use the same records.

## 10. Deferred visual cleanup

**Low priority; does not block functional work.** The owner confirms the red Tektite shadow-height defect is consistently present on the second player's/follower's view and never on the first player's/authority's view in the tested two-client setup. The shadow follows the Tektite horizontally but remains at approximately its starting height. Track this for a later visual-cleanup pass: investigate remote Tektite floor/background-height updates and correct the shadow's vertical tracking. Do not spend time on this while authority continuity and automatic enemy discovery/registration remain outstanding.

## 11. Automatic enemy discovery/registration prerequisite

Per D-082, do not expand support to additional enemy types until an automatic enemy discovery, identity, and registration system has been designed and implemented/validated using the red Tektite as the test enemy. The current manually configured scene/room/actor-list CVar pin is prototype-only. The future system must remove that manual runtime configuration; its identity, lifecycle, authority, and supported static/dynamic spawn behavior must be designed before implementation. Tektites remain the test case while this system is developed. Source audit has identified a concrete dynamic case: red Tektites spawned as children by `EnEncount1` using randomized/player-relative spawn positions. The design specifies authority-issued spawn IDs/transforms for this case. Source audit confirms `EnEncount1_Update()` decrements its timer before calling the spawn-specific update function, and `EnTite_Destroy()` decrements the parent `curNumSpawn`; the planned follower path suppresses only the local Tektite spawn decision and increments `curNumSpawn`/`totalNumSpawn` once when an authority-issued child is created, preserving the rest of the parent actor update.


## 12. Required authority continuity after owner leaves area

**Runtime failure reproduced/observed; required functional correction.** During two-client testing, the current area authority left the shared area. The remaining client (Player 2) retained follower status and its Tektite stopped updating completely. A separate pause test confirmed that pausing the current authority produces the same shared freeze even though it remains online and in the area. The current sticky authority assignment is therefore insufficient for D-080/D-083/D-084.

This supersedes the earlier acceptance of no authority handoff as an initial-slice limitation. A remaining eligible player must be able to assume authority and continue the same logical enemy from its latest mirrored state rather than freezing, creating an independent duplicate, or resurrecting a defeated enemy. The candidate now builds on both CachyOS systems, and remote damage/knockback has passed in both authority directions; H2–H4 focused runtime checks remain open. Authority continuity and pause-aware simulation are required functional system fixes and must be completed before declaring the Tektite slice complete. This is not authorization for a broad Anchor redesign; keep the handoff protocol bounded to the active enemy area/session and add explicit disconnect, room-leave, pause, resume, late-return, and re-entry tests.


## 13. Runtime validation update — 2026-12-22

The coordinated next-step source audit and implementation outline is [TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md](TASK-005_AUTHORITY_CONTINUITY_AND_AUTO_DISCOVERY_PLAN.md).

The exact candidate `task-005-tektite-corrections` / `b68a18c8e6a0c74c68015afdd70e62429480912a` built successfully on both the desktop and Chromebook (Jasper Lake). The owner tested the remote-player damage and knockback correction in both directions:

- Desktop authority, Chromebook target: actual remote health decreased and knockback/slide reaction occurred.
- Chromebook authority, Desktop target: the same remote health-loss and knockback behavior worked after roles were reversed.

This is a two-direction runtime pass for H1's remote damage delivery and associated hit reaction. It does not quantify the exact health decrement. The detailed report is [TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md](TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md).

The owner also confirms that the remote shadow-height defect consistently affects the second player's/follower's view and never the first player's/authority's view. It remains deferred visual cleanup.

**Current priority after this validation:**

1. Design and implement the automatic Tektite registry/identity foundation under D-082, removing the manual scene/room/actor-index CVar pin. Then implement D-083/D-084 authority continuity and pause-aware simulation ownership on that stable registry. A new authority must continue from the latest mirrored state, preserve tombstones and sequence ordering, reject old-owner updates, and handle area departure, disconnect, pause, and former-owner return without duplicates or resurrection.
2. The pause-status transport must be source-audited before implementation. The leading option is a pause-only optional variant of the already-routed `PLAYER_UPDATE`: publish `paused=true` during `OnKaleidoUpdate` without overwriting pose data, and clear it with the first ordinary `PLAYER_UPDATE` after resume. Verify relay forwarding and update ordering; avoid a new packet family unless necessary.
3. Coordinate registry, authority-term, pause-status, snapshot, and lifecycle changes before source implementation. Keep the implementation bounded; any new message type or broad Anchor redesign returns for owner review.

H2 collision-isolation, H3 hammer-distance, and H4 off-camera/culling runtime checks are still explicitly unverified. Do not imply they passed from the H1 two-direction result.


## 14. Pause synchronization — runtime issue and required behavior

The owner reports two reproducible pause-related failures: (1) pausing the current authority freezes the shared Tektite for the other player; (2) pausing Player 2 leaves the authority simulating attacks against stale remote Link state, with inconsistent apparent hit behavior depending on whether Player 2 was already blinking red. Full observations and source links are in [TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md](TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md).

Source inspection confirms that the local pause gate in `z_play.c` skips the gameplay-frame increment and normal collision/actor update path, so the authority's enemy actor cannot advance. The normal `PLAYER_UPDATE` originates from `OnPlayerUpdate` at the end of `Player_Update()`; that path stops while paused. The packet carries pose, player state flags, and invincibility timer but no pause bit. The remote dummy and target-selection paths therefore retain stale eligibility/state while the follower pauses. The precise red/non-red hit variation and incoming damage-packet processing during pause remain to be verified.

Required behavior under D-084:

- Pause remains local; it does not globally pause co-op world simulation for an unpaused teammate.
- If the current authority pauses and another participant remains active, simulation transfers to an unpaused participant using the same continuity/fencing model as D-083.
- A paused follower remains in the area session but is excluded from enemy target selection and enemy-contact collision until resume.
- Pause/resume state must be transmitted outside the ordinary Player_Update-only path; the `OnKaleidoUpdate` hook is a candidate for announcing pause state. Confirm the relay/path before changing the packet contract.
- When all clients pause, retain the encounter state until one resumes.
- A paused authority that resumes after a takeover reconciles as a follower; it must not overwrite the new authority's state. The initial source candidate is to publish pause state through the existing PLAYER_UPDATE routing path using the pause-menu OnKaleidoUpdate hook, but relay and ordering must be confirmed.

Add runtime coverage for authority pause/resume, follower pause both while blinking red and while not blinking red, reverse roles, and both clients paused/resumed. D-084 extends D-083 and is part of the same coordinated implementation; it is not a separate pause-only authority system.


## 8. December 22 implementation candidate — pause, handoff, and automatic discovery

The owner approved `TASK-005_PROTOCOL_AND_DISCOVERY_DESIGN_PROPOSAL.md` and authorized implementation on 2026-12-22. The source candidate is [`task-005-auto-discovery-handoff`](https://github.com/PCMan369/Shipwright/tree/task-005-auto-discovery-handoff), exact HEAD `a0d80689a128a56cecef766b01969944a965ecfa`, based on the previously tested corrective SHA `b68a18c8e6a0c74c68015afdd70e62429480912a`.

The candidate implements pause-state signaling and persistence, paused-player target/collision exclusion, portable Tektite action/animation state for authority promotion, authority terms and same-area takeover, static red-Tektite registration, authority-issued dynamic IDs for red Tektites created by supported `EnEncount1` Tektite spawners, follower-side spawn suppression/reconciliation, and teardown-safe live-state retention. The existing four enemy packet types are retained. The manual scene/room/actor-index CVar pin is removed from the manager. Scope remains intentionally limited to red Tektites and the native EnEncount1 Tektite-spawner path; it is not a generic adapter for all enemy types.

Static source-consistency inspection checked the key declarations and call paths, verified there is one `OnSceneSpawnActors` definition, verified the old test CVar pin is absent from the manager, and verified pause persistence, authority-term checks, static/dynamic registration, portable AI metadata, teardown handling, and host-test additions. **These are source inspection results only. No full build, host-test execution, or two-client runtime test has been performed at this candidate SHA.**

The previous runtime evidence at `b68a18c` is not automatically transferable to this candidate. The candidate must first build on both CachyOS systems and pass the standalone host suite. Then run pause/resume and both authority departure/disconnect/return tests; verify follower pause behavior in both hit-flashing states; verify automatic static and dynamic discovery without test CVars, late join, spawn counters/no duplicates, and death/removal across handoff; re-run single-player/no-peer behavior and the open H2–H4 checks. Only after those gates pass should the exact frozen SHA be sent to Claude for read-only review. The follower-only shadow defect remains deferred.

See [TASK-005_IMPLEMENTATION_CANDIDATE_2026-12-22.md](TASK-005_IMPLEMENTATION_CANDIDATE_2026-12-22.md) for changed files, limitations, and the complete runtime matrix.


## 15. December 24 respawn regression and re-entry handshake update

See [TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md](TASK-005_RUNTIME_REGRESSION_AND_REENTRY_HANDSHAKE_2026-12-24.md) for exact owner-reported observations, SHAs, and verification boundaries.

- The owner built and launched both clients at `c080498eacfd201b0d4d0595dd9a1b12705dcdfa`. Player 1 respawn, Player 2 respawn, remote visibility, normal attacks, and damage from both players all passed.
- Intermittent area re-entry synchronization was observed once or a few times. The owner retested quick and delayed leave/return with both players; those retests worked. The intermittent issue remains a reported but currently non-reproducible defect, not a closed acceptance case.
- A likely race was found in initial discovery: a returning client can self-elect after its first 90-frame discovery window while its first snapshot request remains pending. If the request reached the server before the remote peer's cached area metadata was current, the current authority may not answer; self-election then fences that authority before the request gets its existing retry.
- The new bounded correction on `task-005-reentry-handshake` at `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` adds exactly one 90-frame retry opportunity before self-election. If no snapshot is accepted after the second window, the same local authority fallback remains available. No packet schema, pause, combat, AI, or takeover-term semantics changed.
- Protocol host assertions were added for the retry gates. At the time this section was first written, the candidate was still unverified. Follow-up owner reports on 2026-12-26 record a 1/1 standalone host-suite pass plus two-client build/launch and focused smoke-test pass; see the dated verification entries below. Solo fallback and repeated/bidirectional re-entry regression coverage remain unverified.
- This correction is intentionally separate from the passing respawn change. Preserve `c080498` as the respawn-tested ancestor; do not rewrite it or fold in unrelated changes.


## 16. December 26 host-test update

The owner ran the standalone protocol test suite on exact source SHA `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` after correcting the working directory. Result: `100% tests passed, 0 tests failed out of 1`. This is one host test executable containing the protocol assertions; it is not a full-game build or runtime test. The candidate still needs full `soh` builds on both CachyOS clients and the focused area re-entry/solo-fallback runtime checks.


## 17. December 26 build and gameplay smoke-test update

The owner subsequently reported building and launching the two clients and completing a short synchronization smoke test on the active re-entry-handshake candidate. Reported checks:
- Both clients saw the same enemy.
- Both players could attack that shared enemy.
- Synchronization continued to work when one player left.
- Both clients saw the enemy after death/respawn.

The active source SHA is recorded as `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` based on the task context; the owner did not separately restate `git rev-parse HEAD` in this report. Build commands, toolchain versions, and logs were not supplied. Treat this as owner-reported smoke-test evidence, not as a complete re-entry regression, solo-fallback test, or comprehensive gameplay certification. This is sufficient for the planned read-only Claude review, not for claiming exhaustive validation.
