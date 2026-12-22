# TASK-005 — Phase B bounded implementation scope

**Status:** Tektite prototype at `d904f0c3fa23ce0e89430d22331d9728d8db08c6` has passed full `soh` builds on both CachyOS systems, standalone EnemySyncProtocol host tests, and an initial two-client runtime test. A focused follow-up reproduced the remote-player zero-damage issue (H1). A Tektite-only corrective pass for H1–H4 is next; no source changes have been made since the tested commit.  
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

Out of scope: other enemy types, blue Tektites, bosses/minibosses, seamless authority failover, shared loot/inventory/rewards, persistent enemy saves, SaveContext/split-save changes, C6, mobile qualification, four-player testing, broad Anchor/relay redesign, and PR/merge.

Stop and return to the owner if correct Tektite mirroring requires a broad actor-engine rewrite, a change to the approved authority/message contract, durable save writes, or a larger network-thread redesign.

## 8. Phase B implementation and test status

The owner authorized Phase B under D-079 and confirmed the single-player/independent-encounter requirement under D-080. The revised implementation is committed on `task-005-shared-enemy-ai` at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`. The exact tested revision built successfully on both CachyOS systems, passed the standalone EnemySyncProtocol host tests, and passed the initial two-client shared-targeting/movement/enemy-damage-and-death test. A focused follow-up confirmed that a remote player can receive the Tektite hit reaction without losing health (H1). The code review and engine-source checks are recorded in [TASK-005_CLAUDE_REVIEW_3.md](TASK-005_CLAUDE_REVIEW_3.md) and the subsequent review notes. No source modifications have been made since the tested commit. The prototype remains deliberately limited to a manually pinned red Tektite in scene 96; automatic discovery/registration is not implemented.


## 9. Focused Tektite corrective pass — next work

Keep this pass restricted to the existing red-Tektite prototype. Preserve its working shared targeting, movement/state mirroring, enemy damage/death synchronization, single-player fallback, and native targeting thresholds.

- **H1 — remote-player damage (confirmed by runtime follow-up):** the dummy collision reaches the victim and produces a hit reaction, but the packet carries zero health damage. Correct the enemy-hit payload using the actual Tektite toucher data and the packet receiver's damage scaling. Do not derive enemy damage from the dummy's player-weapon damage table.
- **H2 — collision scope (confirmed code-scope issue):** enemy collision acceptance must be enabled only for the active, registered, pinned Tektite encounter when this client is the area authority and the exact area/client conditions are met. Also filter the post-collision attacker before sending a remote damage packet. The post-hit filter alone is insufficient because an unrelated enemy can still react to the dummy collision. The residual possibility of other enemies in the pinned room making the dummy reactive is an explicitly accepted prototype limitation; unrelated scenes/rooms must not be enabled.
- **H3 — hammer reaction (confirmed code issue):** keep the native 400-unit hammer-ground reaction check tied to the local player who generated the hammer event, rather than the currently selected remote AI target. A remote follower's hammer-ground event not reaching the authority is a separate design gap; do not add a new packet/message contract without separately reviewing that scope.
- **H4 — authority camera culling (source-confirmed; focused runtime case still pending):** verify the case where the authority looks away from or moves far from the Tektite while the teammate fights it. Ensure the registered shared Tektite can register its attack independently of the authority camera's draw/culling state, without globally changing actor culling behavior. Also verify whether the remote dummy's collider continues updating in this case.
- **M1 — linkage:** the successful full builds on both systems resolve the earlier include/linkage concern for the tested revision.
- **H5 — authority departure/handoff (confirmed by two-client runtime test):** when the authority leaves the area, the remaining follower's Tektite freezes. This is no longer an accepted limitation: it violates D-080's independent-encounter requirement. Record as a required follow-up after the H1–H4 correction pass; implement and test a safe authority re-election/state-continuity path before treating the shared encounter as complete.
- **H6 — target switching/eligibility polish:** leave the current nearest-target behavior unchanged for now; revisit only if later runtime testing demonstrates a real problem.

After the correction pass, rerun the standalone host tests and full builds, then run focused two-client tests for remote health loss, unrelated-enemy collision isolation, hammer reaction, authority-camera culling, and the already-passing shared targeting/damage/death path. Keep the exact source SHA frozen for each review/test gate.

## 10. Deferred visual cleanup

**Low priority; does not block functional work.** On the remote client's view, the red Tektite's shadow followed the Tektite horizontally but remained at approximately the Tektite's starting height. The Tektite's shadow appeared correct on the authority/local player's view. Track this for a later visual-cleanup pass: investigate remote Tektite floor/background-height updates and correct the shadow's vertical tracking. Do not spend time on this while the functional H1–H4 corrections and automatic enemy synchronization work remain outstanding.

## 11. Automatic enemy discovery/registration prerequisite

Per D-082, do not expand support to additional enemy types until an automatic enemy discovery, identity, and registration system has been designed and implemented/validated using the red Tektite as the test enemy. The current manually configured scene/room/actor-list CVar pin is prototype-only. The future system must remove that manual runtime configuration; its identity, lifecycle, authority, and supported static/dynamic spawn behavior must be designed before implementation. Tektites remain the test case while this system is developed.


## 12. Required authority continuity after owner leaves area

**Runtime failure reproduced/observed; required functional correction.** During two-client testing, the current area authority left the shared area. The remaining client (Player 2) retained follower status and its Tektite stopped updating completely. The current sticky authority assignment is therefore not sufficient for the D-080 requirement that a player can continue an encounter independently.

This supersedes the earlier acceptance of no authority handoff as an initial-slice limitation. A remaining eligible player must be able to assume authority and continue the same logical enemy from its latest mirrored state rather than freezing, creating an independent duplicate, or resurrecting a defeated enemy. The current request prioritizes H1–H4 corrections first; authority continuity is the next required functional fix and must be completed before declaring the Tektite slice complete or beginning additional enemy adapters. This is not authorization for a broad Anchor redesign; keep the handoff protocol bounded to the active enemy area/session and add explicit disconnect, room-leave, and re-entry tests.
