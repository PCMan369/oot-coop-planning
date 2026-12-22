# TASK-005 — Pause/co-op enemy runtime observations and source audit

**Date:** 2026-12-22  
**Shipwright source examined:** `PCMan369/Shipwright`, candidate `task-005-tektite-corrections` at `b68a18c8e6a0c74c68015afdd70e62429480912a`  
**Runtime observations:** Owner-reported two-client Anchor testing; this report records observations and source-supported causes, not a completed fix.

## 1. Runtime observations

### 1.1 Authority pauses

When the first player / current area authority opens the pause menu, the shared Tektite freezes for the other player. It resembles the already documented authority-departure freeze, but pause is a separate trigger: the authority remains connected and in the area, but its local game simulation is paused.

### 1.2 The follower / second player pauses

When Player 2 pauses:

- Player 2 sees the local game as paused.
- On the authority player's screen, the Tektite continues acting as though it is engaging Link.
- Link may appear to blink red as though being hit, while not moving or losing actual health.

Two variations were observed:

1. Player 2 pauses while already blinking red after a previous hit. The Tektite jumps toward him, but appears not to connect.
2. Player 2 pauses while not blinking red. The Tektite appears to connect with the hit.

The differing red/non-red outcomes are recorded as observations. They are not yet proof of a specific invincibility-timer or collision-order defect.

## 2. Source-confirmed pause and update behavior

### 2.1 The local pause stops gameplay actors

In `z_play.c`, `isPaused` is set from `pauseCtx.state` or `pauseCtx.debugState`. While paused, the gameplay-frame increment and the normal collision/actor update block are skipped. `KaleidoScopeCall_Update()` continues to update the pause menu.

This explains the authority-side freeze: its Tektite actor and normal attack/collision simulation cannot advance while that local game is paused.

Source: [z_play.c — pause gate and gameplay update](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/code/z_play.c#L1121-L1142), [z_play.c — pause-menu update](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/code/z_play.c#L1232-L1235).

### 2.2 Remote player updates stop during that player's pause

- `Player_Update()` calls `GameInteractor_ExecuteOnPlayerUpdate()`.
- Anchor's `OnPlayerUpdate` hook calls `SendPacket_PlayerUpdate()`.
- `PLAYER_UPDATE` contains the remote player's position/rotation, `stateFlags1`, and `invincibilityTimer`, among other visual/player fields.
- The normal player actor update does not run while the local game is paused, so that normal packet path stops too.
- The packet has no explicit pause-state field.
- On the authority client, `DummyPlayer_Update()` uses the last received `stateFlags1` and `invincibilityTimer` to decide whether to register its AC collision. The current target selection excludes dead players but has no paused-player condition.

Sources: [z_player.c — Player_Update hook](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/overlays/actors/ovl_player_actor/z_player.c#L12322-L12323), [HookHandlers.cpp — Anchor player hook](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/HookHandlers.cpp#L89-L101), [PlayerUpdate.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp#L34-L86), [DummyPlayer.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/DummyPlayer.cpp#L105-L260), [EnemySyncManager.cpp — target eligibility](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/EnemySyncManager.cpp#L878-L948).

This is a strong source-supported explanation for stale remote pose and collision eligibility while Player 2 is paused. The precise reason the two red/non-red cases differ remains unconfirmed.

### 2.3 Damage packet behavior remains a runtime trace item

The existing `DAMAGE_PLAYER` handler changes local Link damage/reaction state when the packet is processed, but this source audit has not established whether its incoming packet queue is processed on every paused frame on the receiving client. Verify that ordering separately rather than assuming that a paused player either can or cannot receive the packet immediately.

Source: [DamagePlayer.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/Packets/DamagePlayer.cpp).

## 3. Required pause-aware co-op behavior

Treat pause as a per-client gameplay-availability state, not a global team pause and not an area departure.

1. If the current authority pauses while at least one other participant remains unpaused in the area, the shared encounter must continue under an eligible unpaused simulation authority. The paused authority remains an area/session member and must reconcile from the current shared state when it resumes.
2. A paused follower must not remain an active AI target or receive new enemy-contact damage while its local game is paused. Other eligible unpaused players remain valid targets under D-080.
3. Pause state must be communicated independently of the normal `PLAYER_UPDATE` path, because that path stops when the player actor update stops. Resume must explicitly restore active eligibility.
4. Paused clients remain area members; do not convert pause to disconnect, room departure, defeat, or session teardown.
5. If all participants pause, no participant needs to advance the enemy during that interval. Preserve the current encounter state and resume it once a participant becomes active again. This must not create a new enemy or reset its health/state.
6. The old authority must not automatically reclaim ownership on resume if another client has safely taken over. It should apply the current authority's latest checkpoint and remain a follower unless a later valid election changes ownership.

## 4. Acceptance tests to add

- Authority pauses while the other client remains active: the Tektite continues under the active client, with no duplicate or reset.
- Authority resumes: it reconciles to the current encounter state and does not overwrite the new authority with stale state.
- Player 2 pauses while not blinking red: the authority does not continue treating the paused dummy as an active target or applying enemy hits.
- Player 2 pauses while blinking red / inside the previous hit reaction: same paused-target behavior; no different phantom collision outcome.
- Player 2 resumes: fresh position and active combat eligibility are restored.
- Reverse the authority/follower roles and repeat.
- Both clients pause, then resume: state is retained and exactly one authority continues the same encounter.
- Pause during an enemy lunge/hit window and during authority handoff: no duplicate damage, stale collider hit, or lost encounter state.

## 5. Implementation design notes

- Keep three concepts separate: **area membership**, **simulation-authority eligibility**, and **combat-target eligibility**. Pausing affects the latter two but does not remove the client from the area session.
- Current source has an `OnKaleidoUpdate` hook that runs from the pause-menu update path. It is a candidate place to publish pause status while the ordinary player update is stopped. The first normal `PLAYER_UPDATE` after resume can clear the paused state. Confirm server relay and hook ordering before choosing the packet shape.
- Prefer extending an already-routed client/player status path with an explicit pause bit if that can be done without overwriting stale pose data. Otherwise propose a minimal pause-status message and verify Anchor relay support. Do not silently add a packet type or change the message contract.
- A paused authority needs a clean temporary authority transfer/checkpoint with a generation/term fence. The pause status cannot merely stop its heartbeat while leaving a sticky owner ID in place.
- This work must integrate with D-082 automatic identity/registration and D-083 authority continuity; do not create a pause-only ownership mechanism tied to the current CVar-pinned single Tektite.

## 6. Scope and evidence boundary

No Shipwright source changes or runtime fixes are included in this report. The two pause behaviors are confirmed runtime observations. The local simulation pause gate and the stopped normal player-update path are source-confirmed. The exact red/non-red hit divergence and paused-client damage-packet processing order still need focused instrumentation/runtime verification.


## 7. Additional source audit — member liveness and proposed pause status transport

The existing Anchor roster already provides explicit disconnect and area-state inputs:

- The server sends `ALL_CLIENT_STATE` to all connected clients when a client connects or disconnects. The handler updates the client map and removes IDs missing from the latest list.
- `PLAYER_UPDATE` normally refreshes `sceneNum` and `curRoomNum` every player-update frame; `UPDATE_CLIENT_STATE` also carries these fields on scene-state events.
- The existing `AnchorClient` JSON conversion uses defaulted `value()` reads, so an optional pause bool can be added compatibly without requiring it to exist in older cached client-state snapshots.
- Anchor does not currently register `OnKaleidoUpdate`, but `KaleidoScopeCall_Update()` executes that hook while the pause menu is updating.

The leading implementation design is an optional pause-only variant of the already routed `PLAYER_UPDATE` packet. On pause entry, `OnKaleidoUpdate` publishes a small message with the sender's scene/target client and `paused=true`, marked as pause-only so the receiving handler updates only `AnchorClient.isPaused` and does not overwrite the last valid position, state flags, or animation. The first normal `PLAYER_UPDATE` after resume carries `paused=false`. This reuses the existing packet type/target routing and avoids a new relay type; confirm server forwarding and queue ordering before implementation.

Source: [AllClientState.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/Packets/AllClientState.cpp), [UpdateClientState.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/Packets/UpdateClientState.cpp), [JsonConversions.hpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/JsonConversions.hpp), [KaleidoScopeCall_Update](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/code/z_kaleido_scope_call.c#L56-L64), [GameInteractor hook table](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Enhancements/game-interactor/GameInteractor_HookTable.h#L84-L90).

Explicit disconnect has an existing roster path, so no new heartbeat is required solely to detect a client removed by the server. A lease may still be needed for a silent but connected network stall; verify that separately. A room transition is distinct from pause: it updates through current scene/room state, whereas pause must not remove the player from area membership.



## 8. Relay-path verification — Anchor server

The Anchor server implementation in `garrettjoecox/anchor/client.go` was inspected on 2026-12-22. Its generic packet handler checks whether `targetClientId` exists; if so, it looks up that client in the room, forwards the packet directly with `sendPacket()`, and returns before team or room broadcast handling. The routing path does not branch on `type` and does not require a full normal `PLAYER_UPDATE` field set.

Therefore the proposed pause-only `PLAYER_UPDATE` with `targetClientId` can use the existing server relay without a server modification. This closes the relay-source-audit question, but not end-to-end runtime verification: the client must branch on `pauseStatusOnly` before attempting to parse ordinary pose fields, and both pause entry and resume ordering still need testing.

Source: [garrettjoecox/anchor/client.go, targeted packet routing](https://github.com/garrettjoecox/anchor/blob/main/client.go#L65-L100).
