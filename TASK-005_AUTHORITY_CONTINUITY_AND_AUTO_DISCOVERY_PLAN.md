# TASK-005 — Authority continuity and automatic enemy discovery plan

**Status:** Coordinated source-design plan; no Shipwright source files changed by this document. D-084 pause observations are integrated; pause-only `PLAYER_UPDATE` extension is the leading transport candidate pending relay-path verification.  
**Date:** 2026-12-22  
**Shipwright candidate:** `task-005-tektite-corrections` at `b68a18c8e6a0c74c68015afdd70e62429480912a`  
**Runtime evidence:** [TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md](TASK-005_RUNTIME_TEST_REPORT_2026-12-22.md)

## 1. Goal and boundaries

The red Tektite remains the only supported test enemy while two system requirements are completed:

1. **Authority continuity (D-083):** when the area authority leaves the room/area or disconnects, a remaining participant takes over and continues the same logical encounter from the latest valid mirrored state.
2. **Automatic discovery and registration (D-082):** supported enemies are found and assigned stable identities automatically. The current scene/room/actor-list-index CVar pin is prototype-only and must be removed before the Tektite slice is accepted or another enemy adapter is added.

Preserve D-080: one eligible player is sufficient; an encounter cannot depend on all teammates being nearby or alive. Do not add a party quorum. Preserve D-081 native enemy behavior and player-local event context. Keep state session-only; do not write enemy state to SaveContext. Do not broaden this into a general Anchor/relay redesign.

The two changes should be designed together. A handoff implementation tied to the current one-actor `mSelectedEntityId` and manual pin would likely need to be reworked when automatic discovery introduces multiple entries and stable lifecycle identities.

## 2. Source findings on the current candidate

The following findings are from the candidate source branch above.

### 2.1 Why the current authority departure freezes the follower

- `EnemySyncManager::Update()` only runs initial election while `mAuthorityClientId == 0`. Once an authority ID has been selected, the manager does not check whether that client is still online or remains in the exact team/scene/room.
- `BeforeTektiteUpdate()` keeps a follower's Tektite from executing its normal action function while it has mirrored state. When the authority disappears, the follower retains the stale authority ID, so it remains a follower and continues suppressing local AI.
- `AnchorClient` already exposes the inputs used by `IsAreaMember()`: online/save-loaded state, team, scene, and room. The design should use this exact-area roster to detect explicit departure first. Whether a separate heartbeat/lease is necessary depends on verifying how promptly the roster reflects a lost connection.

Relevant code: [EnemySyncManager.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/EnemySyncManager.cpp), [Anchor.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/Anchor.cpp).

### 2.2 A new authority needs a real Tektite promotion/resume path

A simple authority-ID change is insufficient.

- `ApplyTektiteState()` copies the `action` byte, action variables, pose arrays, and several Actor fields to the follower.
- It does **not** copy `EnTite::actionFunc`. The Tektite update calls that function pointer to execute AI. The follower therefore has a mirrored action label but can retain its locally initialized action function.
- It also does not currently reproduce the full `SkelAnime` runtime state or `BodyBreak` state. Which of those fields are required for a seamless takeover must be audited against every supported Tektite action.
- `EnTite_ResumeLocalBehavior()` deliberately resets the enemy to idle (or restarts the death sequence). It is a cleanup/fallback helper, not a continuity-preserving promotion method.

A Tektite adapter needs an explicit promotion operation that restores a valid executable action and all continuation-critical state before the new authority starts ticking AI. It must not reset an active attack, stun, flip, recoil, or death sequence to idle. Clear stale collision-hit flags during promotion so a previous frame's collision cannot be applied twice.

Relevant code: [z_en_tite.h](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/overlays/actors/ovl_En_Tite/z_en_tite.h), [z_en_tite.c](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c).

### 2.3 Existing state and packet behavior that handoff must preserve

- Followers retain per-entity `latestState`, sequence, health, and defeated/removed flags from the current authority's snapshots and updates.
- The current state update is accepted only when the packet sender equals `mAuthorityClientId` and the packet epoch matches `mAreaEpoch`. This is a useful stale-sender fence, but all clients need to agree on the new authority and new term before accepting its updates.
- The current `mAreaEpoch` is created from the authority client ID and a local counter. It currently serves as an authority/session epoch. The next design should distinguish the stable area-session identity from the authority generation/term, or otherwise prove that the current epoch scheme can fence old owners and simultaneous claims.
- A takeover must carry forward each entity's latest state, sequence high-water mark, and defeated/removed tombstones. It must not construct a fresh enemy or clear a defeat record.
- Current snapshots are sent as replies to a state request. A takeover design must define how every current area member learns the new authority and receives the takeover checkpoint before normal updates continue.

Do not add a new packet type or change the packet contract silently. If the design needs a new authority-claim/heartbeat/checkpoint message, bring that contract back for owner approval before implementing it.

### 2.4 Why the current discovery is manual and why spawn timing matters

- `RegisterCurrentTektite()` is gated to scene 96 and the `TestTektiteRoom` / `TestTektiteActorListIndex` CVars. It selects one actor and sets `mSelectedEntityId`; it is not an automatic registry of all supported enemies.
- `HookHandlers.cpp` currently connects Anchor to `OnSceneSpawnActors`, per-frame update, `OnActorKill`, and `OnActorDestroy`. It does not currently use the generic `OnActorSpawn` hook for enemy registration.
- In `Actor_UpdateAll()`, static setup actors receive their `ActorListIndex` after `Actor_SpawnEntry()` returns; `OnSceneSpawnActors` then runs. That makes the post-scene-spawn scan a suitable place to discover static actors by stable index.
- Runtime `Actor_Spawn()` initializes `ActorListIndex` to `-1` and invokes `OnActorSpawn` before returning. `Actor_SpawnAsChild()` assigns `parent` / `child` only after `Actor_Spawn()` returns. A child registration callback cannot assume the parent pointer is available at the first spawn hook.
- `Actor_Delete()` invokes `OnActorDestroy` before actor memory is freed and before `ObjectExtension_Free()`; ObjectExtension can therefore hold per-actor metadata, but cleanup must not retain freed Actor pointers.
- `OnActorKill` is not universally equivalent to enemy defeat. It is used for ordinary removal/cleanup too. A generic registry needs adapter-specific defeated-versus-removed semantics.

Relevant code: [z_actor.c](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/src/code/z_actor.c), [HookHandlers.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/Network/Anchor/HookHandlers.cpp), [ObjectExtension.h](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/ObjectExtension/ObjectExtension.h), [ActorListIndex.cpp](https://github.com/PCMan369/Shipwright/blob/task-005-tektite-corrections/soh/soh/ObjectExtension/ActorListIndex.cpp).

## 3. Target architecture

### 3.1 Adapter-driven discovery, not “sync every enemy actor”

Use a small opt-in adapter registry keyed by actor type (and, where needed, params/subtype). The generic manager discovers only actors that have an explicitly supported adapter. An adapter should provide the actor-specific operations the manager cannot safely infer:

- actor eligibility/subtype classification;
- identity and spawn mode;
- state capture and application;
- promotion/resume from mirrored state;
- defeat versus ordinary removal classification;
- actor-specific cleanup or collision behavior when needed.

This keeps one shared registry/protocol while avoiding assumptions that every actor in `ACTORCAT_ENEMY` has the same state or lifecycle.

### 3.2 Stable identity and lifecycle

**Static scene actors**

- Scan after scene setup actors have been spawned and their `ActorListIndex` values assigned.
- Build identity from the area/session identity plus scene, actor-list index, actor ID, and params. Include the relevant room scope; explicitly handle actors whose `room == -1` rather than accidentally assigning a different logical identity in each current room.
- Discover every matching supported actor, not just a single selected index. Multiple identical actor types in one room must remain distinct.

**Runtime/dynamic and child-spawned actors**

Do not use a raw pointer, `ActorListIndex == -1`, or incidental actor-list order as a cross-client identity.

The design must choose and document the supported spawn modes:

1. **Deterministic mirrored spawn:** when the game reliably creates the same child/dynamic enemy on every client, derive its ID from a stable parent entity ID plus a deterministic spawn slot/ordinal and actor subtype. Registration must be deferred until the parent relationship is established.
2. **Authority-issued spawn:** when a spawn is not guaranteed to happen identically on every client, the authority assigns a unique session/area entity ID and sends enough spawn metadata for followers to create or reconcile exactly one actor.

An adapter must declare which mode it supports. Unclassified dynamic spawns remain local-only rather than being incorrectly merged. Before implementation, inspect the actual spawn patterns for Tektites and their spawners and choose the first supported dynamic case explicitly.

**Lifecycle**

- Register once; deduplicate repeated discovery of the same live Actor.
- Track actor pointer metadata only as a local lookup, never as network identity.
- Distinguish defeated tombstones from non-defeat removal/room unload.
- Retain tombstones while at least one participant remains in the shared area; discard session-only state when the last participant leaves, consistent with the no-persistent-save boundary.
- Reconcile late joins from a full snapshot, including live records and tombstones.
- Remove ObjectExtension and pointer-map entries before actor memory is freed.

### 3.3 Authority continuity and fencing

- Keep one authority per exact team/scene/room encounter. The set of eligible authority candidates is based on online, save-loaded clients in that exact area. Combat-target eligibility (including whether Link is dead) remains a separate rule from simulation-authority eligibility.
- If the current authority is no longer an area member or is offline, begin a bounded deterministic election among remaining area participants. All remaining clients must derive the same winner; one remaining participant must be able to claim authority without a quorum.
- Do not use a short absence of state updates alone as proof that the authority is gone: the current authority only sends state updates when state changes. Prefer authoritative client-roster departure information; add a heartbeat/lease only if source verification shows that roster updates are insufficient.
- The winner takes over the existing registry and latest mirrored checkpoint. It must preserve entity IDs, current actor state, sequence high-water marks, and tombstones, then publish a takeover checkpoint to area members.
- Introduce an authority generation/term or equivalent fencing rule so updates from the former authority are rejected even if it later reconnects. A returning former authority becomes a follower and applies the current authority's snapshot; it must not reclaim the encounter or resurrect stale state.
- If every participant leaves the area, the current session-only encounter ends. A future visit follows the normal game spawn path; no persistence is added.

### 3.4 Pause-aware authority and combat eligibility

Treat pause as a third availability dimension, separate from area membership and alive/connected state.

- The current pause gate in `z_play.c` stops gameplay-frame advancement, collision processing, and `Actor_UpdateAll()` on that client. A paused area authority therefore cannot continue running the enemy adapter even if Anchor networking remains connected.
- A remote follower's ordinary `PLAYER_UPDATE` is emitted from `OnPlayerUpdate`, which is called at the end of `Player_Update()`. That actor path does not run during local pause. Its last pose, `stateFlags1`, and `invincibilityTimer` therefore remain stale on other clients; there is currently no pause field in `PLAYER_UPDATE`.
- Add an explicit pause-status signal. `OnKaleidoUpdate` is invoked from `KaleidoScopeCall_Update()` while the pause UI is updating; Anchor does not currently register an `OnKaleidoUpdate` hook. A promising minimal design is to extend the existing routed `PLAYER_UPDATE` type with a pause-only payload variant: send `paused=true` from the pause-menu hook without overwriting the last valid pose/state, and let the first ordinary `PLAYER_UPDATE` after resume send `paused=false`. This avoids inventing a new relay message type and avoids sending the full pose/skeleton payload every paused frame. Verify Anchor server forwarding of this optional payload and hook order before implementation.
- A paused follower remains an area member but is excluded from enemy target selection and enemy-contact collision eligibility. Resume restores eligibility from fresh player state. The current `PrepareTektiteAITarget()` checks dead/area/live-dummy eligibility but has no pause check; `ShouldDummyAcceptEnemyCollision()` likewise has no pause-state field.
- If the current authority pauses and another area member remains unpaused, perform the same fenced handoff as D-083, using the most recent mirrored enemy checkpoint. The paused old authority remains a member and later rejoins as a follower. The current `Update()` has no way to distinguish pause from a connected authority that is still eligible, and its sticky authority ID is never replaced; the pause status must participate in the same deterministic election/lease logic as room departure.
- If all participants are paused, retain the shared state without requiring any client to simulate until one resumes. Do not destroy the encounter or treat pause as area exit.
- The authority's state heartbeat/lease must distinguish paused status from network failure; do not infer disconnect from a paused actor that is intentionally not updating. If all participants are paused, suspend simulation ownership without ending the encounter, then elect/activate one unpaused participant on resume.

Runtime observation details: [TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md](TASK-005_PAUSE_RUNTIME_OBSERVATIONS_2026-12-22.md).

### 3.5 Promotion state requirements for Tektite

Before the follower is allowed to run Tektite AI as the new authority, the adapter must restore enough data to continue the current phase correctly. Audit and test at least:

- action enum **and** executable action-function mapping;
- action-specific timers/state variables;
- current animation identity, frame, speed, and morph/loop state needed to resume;
- movement, velocity, gravity, transform, health, and flip/stun/recoil state;
- relevant body-break/death-sequence progress;
- collision flags and attack-registration state, without replaying a hit or registering duplicate attack effects.

A cleanly defined phase-boundary resume may be acceptable only if it demonstrably preserves the same logical enemy, health, and lifecycle without resetting or duplicating an attack/death. Prefer a true current-state continuation.

## 4. Acceptance tests

### 4.1 Authority continuity

1. Authority changes room while the Tektite is active; the remaining player takes over and the enemy continues moving/attacking.
2. Authority disconnects while the Tektite is active; same expected result.
3. Former authority returns; it receives the new snapshot and remains a follower.
4. Handoff during an airborne lunge, stun/recoil, and flipped state resumes valid behavior.
5. Handoff after defeat/removal preserves the tombstone; no duplicate or resurrection.
6. With multiple remaining area members, all clients agree on one deterministic authority.
7. With only one participant remaining, the encounter continues as a normal one-player encounter.
8. Delayed/stale updates from the old authority cannot overwrite the new authority's state.

### 4.2 Pause-aware simulation and combat eligibility

1. Authority pauses while another area participant remains active; the active client takes over and the Tektite continues without reset.
2. The former authority resumes, reconciles to the current snapshot, and remains a follower without overwriting newer state.
3. Player 2 pauses while not blinking red; the authority stops treating the paused dummy as an active target and does not apply a new enemy-contact hit.
4. Player 2 pauses while blinking red after a previous hit; the same exclusion applies, without the previous inconsistent lunge/collision result.
5. Player 2 resumes; a fresh player update restores current pose and combat-target eligibility.
6. Reverse authority/follower roles and repeat both follower-pause variants.
7. Both clients pause, then resume; the same enemy state is retained and exactly one active simulation authority continues it.
8. Pause during an enemy lunge/hit window and during authority handoff; no duplicate damage, stale collider hit, or lost encounter state.

### 4.3 Automatic discovery and identity

1. Red Tektite discovery works in scene 96 without either test CVar.
2. Every supported static Tektite in a room is discovered, not only one configured index.
3. Matching clients derive the same identity for each static actor.
4. The first explicitly supported runtime/child-spawn mode follows its identity policy and produces exactly one shared logical instance.
5. Spawn, destroy, defeat, room transition, late join, and re-entry preserve correct live state/tombstones.
6. Repeated spawn/registration and actor pointer reuse do not duplicate or inherit stale metadata.
7. A room-independent actor (`room == -1`) has a stable identity and correct participant scope.

### 4.4 Existing corrective-pass checks still open

The candidate's two-direction H1 result does not close the remaining runtime verification:
- H2: unrelated enemy collision isolation and PvP-on/off behavior.
- H3: hammer-ground distance remains local to the hammering player.
- H4: off-camera authority attack registration and dummy collision updates.

## 5. Proposed work sequence

1. Finish the current candidate's remaining H2–H4 focused runtime checks or explicitly record any case that cannot yet be tested. Keep the tested candidate SHA frozen.\n2. Complete the pause-path transport audit and add pause-state propagation to the coordinated source design. The current best candidate is a pause-only variant of the already-routed `PLAYER_UPDATE`, published from `OnKaleidoUpdate` and cleared by the first normal update after resume; verify relay behavior before implementation.
3. **Complete the coordinated design/source audit** for authority terms, roster liveness, full Tektite promotion state, static identity, dynamic/child spawn modes, and room-independent actors. Do not start a second enemy adapter.
4. **Implement the automatic registry foundation using Tektite only.** Remove the scene/room/index CVar dependency; discover all supported static Tektites and establish the selected dynamic/child spawn policy. Keep actor-specific behavior in the adapter.
5. **Implement bounded authority continuity and pause-aware ownership on that stable registry.** Add deterministic replacement, state takeover/promotion, fencing of old-owner packets, and return/rejoin handling.
6. Add pure protocol/identity/pause regression tests, build the exact candidate on both CachyOS systems, and run the two-client matrix above.
7. Follow the owner's workflow: ChatGPT implementation/build/runtime validation first; then one read-only Claude review of the frozen tested SHA; ChatGPT independently checks the findings and fixes only justified issues before another exact-SHA build/test.

## 6. Decisions required before source implementation

- **Authority election:** confirm the deterministic candidate ordering (the current initial tie helper favors lower client ID) and whether the Anchor roster is sufficiently prompt for disconnect detection or needs an explicit lease.
- **Dynamic/child spawn support:** confirm which spawn mode is required for the first automatic-registration milestone. The design must specify both deterministic mirrored and authority-issued behavior, but the first implementation can remain limited to the explicitly selected supported case if the other is deliberately documented as local-only until enabled.
- **Room-independent actors:** define whether `room == -1` enemies are synchronized as scene-wide encounters or assigned to a room-specific encounter based on player/actor location.
- **Protocol change:** if a new claim, heartbeat, takeover-checkpoint, or pause-status message is necessary, present its exact fields, ordering, and rejection rules before editing the packet contract.\n- **Pause-status transport:** confirm whether the existing routed `PLAYER_UPDATE` or client-state path can carry pause/resume cleanly, or whether a dedicated small status message is needed. Avoid sending a full pose update repeatedly just to announce a pause.

No new enemy type, persistent enemy save state, broad Anchor redesign, PR, or merge is included in this plan.
