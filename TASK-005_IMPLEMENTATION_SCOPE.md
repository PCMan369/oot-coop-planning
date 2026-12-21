# TASK-005 — Phase B bounded implementation scope

**Status:** Revised shared-target implementation committed at `d904f0c3fa23ce0e89430d22331d9728d8db08c6`; frozen for third independent Claude review. The previous host test passed 1/1 at 45 assertions; two solo-target assertions have since been added and have not yet been rerun. No Shipwright game build or runtime test has been run.  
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

At the prior frozen revision, the host protocol test passed 1/1 with 45 assertions using GNU C++ 14.2.0. Two solo-target assertions have since been added; the current 47-assertion suite has not yet been rerun. This host test does not compile the Shipwright game target or the manager/Tektite/DummyPlayer adapter. Formal build and two-client runtime tests remain behind G4/G5 and are not authorized yet.

## 7. Explicit exclusions and stop conditions

Out of scope: other enemy types, blue Tektites, bosses/minibosses, seamless authority failover, shared loot/inventory/rewards, persistent enemy saves, SaveContext/split-save changes, C6, mobile qualification, four-player testing, broad Anchor/relay redesign, and PR/merge.

Stop and return to the owner if correct Tektite mirroring requires a broad actor-engine rewrite, a change to the approved authority/message contract, durable save writes, or a larger network-thread redesign.

## 8. Phase B implementation status

The owner authorized Phase B under D-079 and then confirmed the single-player/independent-encounter requirement under D-080. The revised implementation is committed on `task-005-shared-enemy-ai` at `d904f0c3fa23ce0e89430d22331d9728d8db08c6` and frozen for a third independent review. See [TASK-005_CLAUDE_REVIEW_3.md](TASK-005_CLAUDE_REVIEW_3.md). The previous host test passed 1/1 with 45 assertions; two single-player/solo-target assertions were added afterward and the current suite has not yet been rerun. No Shipwright game build or runtime test has been run. Formal build/runtime testing, PR, and merge remain gated.
