# TASK-005 — Phase A Source Audit and Vertical-Slice Proposal

**Audit status:** Phase A complete; G1 approved under D-078; Phase B initial implementation frozen for independent review under D-079.  
**Audit date:** 2026-12-20.  
**Scope:** Read-only inspection of the approved planning records and live GitHub source. No Shipwright, HarkinianPad, libultraship, or Anchor source changes were made. No build or runtime test was run.

## 1. Executive conclusion

Google's proposal has the right architectural direction: build one shared enemy synchronization core and avoid duplicating networking logic in dozens of enemy actors.

The proposal needs one important refinement. The generic `Actor` structure exposes useful common state, but it does **not** contain enough information to make every enemy's AI, hit reaction, animation, and death behavior generic. The right architecture is:

- One generic enemy-sync manager and one packet/state contract.
- Generic actor hooks for registration, transform/state observation, authority decisions, damage event routing, and lifecycle bookkeeping.
- A small per-enemy adapter only where the actor's private state machine, collider layout, damage handling, or spawn behavior requires it.
- No per-enemy networking implementation and no broad actor framework for the first slice.

The first vertical-slice candidate is a **red Tektite on Death Mountain Trail (scene 96)**. It uses the common actor health fields and `Actor_ApplyDamage`; it has an explicit enemy-defeat hook; and the red variant avoids the blue Tektite's water-specific update path. Its movement and hit reactions are still player-relative and actor-specific, which makes it a useful first test of the core plus a narrow adapter.

The recommended source base remains the accepted C5 revision `ba543490519985e9929ac0e6e6f8bb104ea96de8`, subject to owner approval at G1.

## 2. Live source pins and baseline

The following live refs were checked on 2026-12-20:

| Component | Branch / ref | Exact SHA | Finding |
|---|---|---|---|
| Shipwright accepted C5 | `task-004-split-save` | `ba543490519985e9929ac0e6e6f8bb104ea96de8` | Accepted C5 code; preferred baseline. |
| Shipwright Anchor/iOS line | `anchor-ios-networking` | `ad4168a4e46be941e51965c6b9ad7ad891310030` | HarkinianPad's older Shipwright pin. |
| Shipwright develop | `develop` | `a353b6e7ceaf7e48e2b06ffda58a871ddffbb2ef` | Not the preferred task base. |
| HarkinianPad active IPA branch | `codemagic/anchor-ios-unsigned-ipa` | `e0d0b63e59340627034c7ae11ae8e840a30bed34` | Active branch at audit time. |
| HarkinianPad Shipwright lock | `sources.lock.json` | `ad4168a4e46be941e51965c6b9ad7ad891310030` | Still pins Anchor/iOS Shipwright, not accepted C5. |
| libultraship submodule | `libultraship` | `3aef4880ed40ad6f5a080c78b41da2c957cd3cfd` | Gitlink in accepted C5 tree; matches HarkinianPad lock. |
| Torch submodule | `torch` | `2ab12fe9660aec04e02ee89fe81baed304a1a1d6` | Gitlink in accepted C5 tree; matches HarkinianPad lock. |
| Anchor relay | `main` | `55971905898c5716d9e14896034b02d676eeda36` | Current generic relay inspected. |

A live GitHub compare showed the accepted C5 SHA is **42 commits ahead and 0 behind** the Anchor/iOS SHA. Therefore, the proposed C5 base preserves the existing Anchor integration while adding the C5 save work; it is not a choice between two divergent source lines.

The accepted C5 tree contains gitlinks for libultraship `3aef4880...` and Torch `2ab12fe...`. HarkinianPad's lockfile still points to Shipwright `ad4168a4...`, so this first slice must not claim mobile compatibility. Cross-platform qualification remains deferred under D-076.

**Provisional new branch:** `task-005-shared-enemy-ai`, created only after G1 approval. Do not work directly on `develop`, `anchor-ios-networking`, or the accepted C5 branch.

**Local checkout limitation:** GitHub refs and repository trees were verified remotely. The owner's local working-tree cleanliness and local submodule checkout state cannot be inspected through the connected GitHub repository view; verify them before creating the task branch.

References:
- [Accepted C5 revision](https://github.com/PCMan369/Shipwright/tree/ba543490519985e9929ac0e6e6f8bb104ea96de8)
- [Anchor/iOS source revision](https://github.com/PCMan369/Shipwright/tree/ad4168a4e46be941e51965c6b9ad7ad891310030)
- [HarkinianPad active branch](https://github.com/PCMan369/harkinianpad/tree/codemagic/anchor-ios-unsigned-ipa)
- [HarkinianPad source lock](https://github.com/PCMan369/harkinianpad/blob/codemagic/anchor-ios-unsigned-ipa/sources.lock.json)
- [libultraship pin](https://github.com/chrissotraidis/libultraship/tree/3aef4880ed40ad6f5a080c78b41da2c957cd3cfd)
- [Anchor relay](https://github.com/garrettjoecox/anchor/tree/55971905898c5716d9e14896034b02d676eeda36)

## 3. Evaluation of the generic Actor proposal

### What the generic core can do

The actual Shipwright files are `soh/include/z64actor.h` and `soh/src/code/z_actor.c` (not `Actor.h` / `Actor.cpp`). The shared `Actor` structure exposes common fields including:

- `world.pos`, `world.rot`, `shape.rot`, `velocity`, `speedXZ`, and `gravity`.
- `colChkInfo.health`, `colChkInfo.damage`, and `colChkInfo.damageEffect`.
- Actor ID, category, room, home transform, and lifecycle function pointers.

Useful generic lifecycle hooks already exist in GameInteractor:

- `OnActorSpawn`, `OnActorInit`, and `OnActorUpdate`.
- `ShouldActorUpdate`.
- `OnActorKill` and `OnActorDestroy`.
- `OnEnemyDefeat`.

They are invoked centrally from the actor engine / GameInteractor hook layer, so the synchronization system can subscribe once rather than registering network code in every enemy actor.

The existing `ObjectExtension` facility can attach synchronization metadata to an Actor pointer without changing the shared Actor struct layout. The existing `ActorListIndex` extension is an example of this pattern.

Relevant source:
- [Actor structure](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/include/z64actor.h#L223-L280)
- [Actor update loop and scene actor indexing](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/code/z_actor.c#L2580-L2705)
- [Actor spawn and child-spawn paths](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/code/z_actor.c#L3328-L3465)
- [Actor deletion and ObjectExtension cleanup](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/code/z_actor.c#L3470-L3525)
- [GameInteractor actor hook API](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Enhancements/game-interactor/GameInteractor_Hooks.h#L30-L45)
- [GameInteractor hook dispatch](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Enhancements/game-interactor/GameInteractor_Hooks.cpp#L133-L200)
- [ObjectExtension implementation](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/ObjectExtension/ObjectExtension.h)

### Where the generic-only assumption breaks

**Damage is not automatically applied to health by the generic collision layer.** `CollisionCheck_ApplyDamage()` reads the actor's damage table, computes a pending damage amount/effect, and writes `colChkInfo.damage` / `damageEffect`. The enemy's own update function normally consumes that pending hit, applies health changes, and selects the reaction. For example, Tektite uses `EnTite_CheckDamage()`; Deku Baba uses a custom `EnDekubaba_UpdateDamage()` path that directly computes and assigns health.

**Actor_Kill is not a death event.** It is also used for invalid or unwanted actors, scene/lifecycle cleanup, and other removals. It cannot by itself create a reliable shared-death tombstone. `OnEnemyDefeat` is a better semantic hook where an actor calls it, but that call is not a universal guarantee for every enemy.

**AI state is not part of Actor.** The base Actor fields do not contain an enemy's private `actionFunc`, animation state, collider layout, or target-selection rules. Actor_UpdateAll calculates `xzDistToPlayer` and `yawTowardsPlayer` using each client's local player before calling the actor update. Independent client AI can therefore choose different targets and produce divergent movement/action states even when the base transform is replicated.

**Collider hit state is actor-owned.** Enemies inspect their own collider's `AC_HIT` flag and then react. A generic remote damage message cannot assume that setting `colChkInfo.health` alone will trigger the right stun, recoil, death animation, or other state transition.

Relevant source:
- [Generic collision damage calculation](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/code/z_collision_check.c#L2995-L3035)
- [Tektite damage and AI update](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c#L846-L961)
- [Deku Baba custom damage path](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/overlays/actors/ovl_En_Dekubaba/z_en_dekubaba.c#L1035-L1116)
- [Tektite death, local drop, defeat hook](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c#L745-L777)
- [Generic Actor_Kill](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/src/code/z_actor.c#L1203-L1209)

### Recommended architecture

Use a single `EnemySyncManager` (name provisional) in Shipwright:

1. Register eligible `ACTORCAT_ENEMY` actors centrally and attach an `EnemySyncMetadata` record using ObjectExtension. Do not add a separate network implementation to each enemy.
2. Give every shared enemy a session-scoped entity ID and area key.
3. Elect one writer/simulator per active shared area. Other clients treat its health, accepted damage outcomes, death state, and transform as authoritative. The precise election / handoff rule is a G1 owner decision; do not silently equate Anchor room admin with gameplay authority.
4. Send authoritative state changes through one packet family with monotonic sequence/revision numbers. Use transform snapshots only as often as needed; do not begin with unconditional full per-frame actor replication.
5. Apply replicated hits through a generic actor/collision adapter. Add a small enemy-specific adapter only when the actor's private collider or action state prevents a correct generic reaction.
6. Keep loot, player inventory, and personal reward ownership outside shared enemy state. Local death visuals and local drops can remain local, provided the shared defeated state cannot be undone by another client.

This keeps the core generic while acknowledging the parts that are genuinely actor-specific.

## 4. Stable identity and lifecycle findings

The proposed identity `(sceneId, roomId, actorId, spawnIndex)` is a good starting point, but the existing source has two distinct spawn paths:

- Scene setup actors receive an `ActorListIndex` in `Actor_UpdateAll()` after `Actor_SpawnEntry()` returns. The `OnActorSpawn` hook runs inside `Actor_Spawn()`, before this index is assigned. Register static scene actors after the scene actor list has been indexed (for example, from `OnSceneSpawnActors`), not by assuming the index exists inside OnActorSpawn.
- `Actor_Spawn()` initializes the index to `-1`. Runtime-spawned actors, transition actors, and many child actors therefore need another identity path. `Actor_SpawnAsChild()` sets the parent pointer only after `Actor_Spawn()` (and its OnActorSpawn hook) has returned.

Recommended identity:
- Static placed enemy: `(sessionEpoch, areaKey, actorListIndex, actorId, params)`.
- Dynamic enemy: authority-assigned monotonic entity ID scoped to the session/area, with parent/spawner identity added later if needed.
- Store identity and lifecycle metadata outside the raw Actor struct initially.

A defeated enemy should remain as a tombstone in the area registry for as long as at least one participant remains in that shared area. A returning client can then reconcile its locally spawned static actor against the authoritative tombstone instead of resurrecting it.

## 5. Anchor and relay audit

### Shipwright client path

- `Network::ReceiveFromServer()` reads and frames null-terminated JSON on its network thread.
- `Anchor::OnIncomingJson()` enqueues incoming packets under a mutex.
- `OnGameFrameUpdate` invokes `ProcessIncomingPacketQueue()`, where packet handlers run on the game thread.
- Outgoing JSON is queued under a mutex and drained by `ProcessOutgoingPackets()` on the network thread.
- New packet types must be added to the central `ProcessIncomingPacketQueue()` dispatcher and handled on the game thread.

**Existing thread-safety concern:** `Anchor::OnIncomingJson()` reads the `clients` map for client-version filtering before it queues the packet. Client map updates are performed by game-thread packet handlers such as `HandlePacket_AllClientState()` and `HandlePacket_UpdateClientState()`. The map is a normal `std::map` and no shared lock protects this read/write path in the inspected code. Treat this as a potential data race. The narrowest likely fix is to move the version check into the game-thread dispatcher; verify the other map access paths before changing it. Do not add new network-thread reads of Actor or PlayState memory.

### Area identity and late joining

- `UPDATE_CLIENT_STATE` includes `sceneNum`, `curRoomNum`, and `entranceIndex`.
- `PLAYER_UPDATE` is sent every frame to clients in the same scene, but its payload currently contains scene and entrance, not current room.
- `HandlePacket_PlayerUpdate()` updates scene and entrance but not `curRoomNum`.
- `HandlePacket_AllClientState()` also does not copy `curRoomNum` into the local client record, while `HandlePacket_UpdateClientState()` does.

The new enemy system should use an explicit game-area key, not scene alone. For the first slice, restrict synchronization to the same exact scene/room. Ensure remote client room metadata is current before using it for area authority/election.

### Relay behavior

The Anchor Go relay is a transport/cache, not a game-state authority:

- Packets with `targetClientId` are forwarded to one client.
- Packets with `targetTeamId` are forwarded to that team; `addToQueue: true` also stores an event in the team's in-memory queue.
- The team event queue is capped at 512 entries. Room state/team state are process-memory data; inactive rooms are cleaned after five minutes. The packet limit is 8 MiB.
- The relay's special `REQUEST_TEAM_STATE` / `UPDATE_TEAM_STATE` flow returns a SaveContext snapshot and queued save events. The Shipwright handler merges inventory and other save fields. **Do not reuse this as the enemy snapshot mechanism**: it is the wrong state boundary and risks mixing player-owned data into enemy synchronization.

Recommended first-slice late-join flow: the joining client sends a team-scoped `ENEMY_STATE_REQUEST`; the current area authority replies directly to that client with an `ENEMY_STATE_SNAPSHOT` containing the area's live enemy records, tombstones, and a sequence high-water mark. Subsequent authority events carry higher sequence numbers. This needs no durable relay database and does not depend on C6 or split-save runtime writes, provided an existing participant/authority remains in the area.

References:
- [Network receive / JSON queue](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Network.cpp)
- [Anchor queue and dispatch](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/Anchor.cpp#L43-L180)
- [Anchor scene/client hooks](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/HookHandlers.cpp#L56-L103)
- [Player update packet](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp)
- [Client area state packet](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/Packets/UpdateClientState.cpp)
- [All-client state handling](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/Packets/AllClientState.cpp)
- [Team-state save merge](https://github.com/PCMan369/Shipwright/blob/ba543490519985e9929ac0e6e6f8bb104ea96de8/soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp)
- [Relay client routing](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go)
- [Relay team queue](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/team.go)
- [Relay room broadcast](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/room.go)
- [Relay limits and inactivity timeout](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/server.go)

## 6. First vertical-slice proposal

### Enemy and area

**Recommended candidate:** one normal/red Tektite on **Death Mountain Trail**, scene ID 96.

Why:
- Tektite uses `Actor.colChkInfo.health` and the common `Actor_ApplyDamage()` helper.
- `EnTite_CheckDamage()` processes the normal collision-hit path and chooses the hit reaction.
- The red variant avoids the blue Tektite-specific water/ripple branch in `EnTite_Update()`.
- `EnTite_FallApart()` emits the explicit `OnEnemyDefeat` hook before `Actor_Kill()`, which gives the core a semantic defeat signal.
- Body-break fragments and collectible drops remain local effects/rewards; they are not part of the shared enemy record.

The Tektite still has its own action state and targets the local player through the common actor update pre-calculation. A small Tektite adapter may be required to keep the authoritative action/animation transition coherent; this is exactly the kind of narrow exception the generic-core proposal allows.

The scene mapping in the Shipwright asset text maps scene 96 to Death Mountain Trail. The exact room and static ActorListIndex of the chosen Tektite are not encoded as readable actor rows in the source tree; confirm the instance with the existing in-game/debug actor tools when preparing the runtime route. Do not guess the spawn index.

Candidate comparison:
| Candidate | Generic fit | Complication | Disposition |
|---|---|---|---|
| Red Tektite | Common Actor health, Actor_ApplyDamage, generic transform, explicit defeat hook. | Player-relative AI/action state; local body-break/drop effects. | **Preferred first slice.** |
| Deku Baba | Common Actor fields and rooted placement. | Custom direct health calculation and multi-state lunge/head/death behavior. | Good fallback, but needs more actor-specific damage handling. |
| Keese | Common Actor health and Actor_ApplyDamage. | Flying behavior and target selection vary with each local player; multiple fire/ice/perch variants. | Possible later generic rollout. |
| Octorok | Common Actor health fields. | Spawns a separate projectile actor from the same actor implementation. | Avoid for the first slice. |

### Minimal protocol/state proposal

One packet family, not one protocol per enemy:

- `ENEMY_STATE_REQUEST`: area key and request ID.
- `ENEMY_STATE_SNAPSHOT`: area key, snapshot sequence, live enemy records, and defeat tombstones.
- `ENEMY_DAMAGE_REQUEST`: attacker ID, enemy entity ID, request ID, area key, and hit/damage data needed for authority validation.
- `ENEMY_STATE_UPDATE`: authoritative, sequenced state event (spawn, accepted damage/health, transform update, defeated/despawned).

Every message should carry a protocol version, session/area identity, entity ID, and monotonic sequence or request ID as appropriate. The authority validates area/entity identity and alive state, rejects duplicate/stale requests, applies the accepted outcome once, and broadcasts the resulting state. The initial slice should not introduce durable enemy persistence.

The exact authority election and the generic-to-Tektite adapter boundary must be approved at G1. For the first proof, use two same-team clients in one exact area, Client A remains the area authority, and Client B joins/leaves/re-enters while A remains present. Authority handoff can be designed separately unless testing reveals it is essential to the first slice.

### Initial acceptance observations

Use the existing scene/debug warp path and two isolated client profiles/saves. Test with the same exact build and same room/team:

- EAI-01: single-player Tektite behavior remains normal with co-op inactive.
- EAI-02: both clients see one logical Tektite identity, with no duplicate.
- EAI-03: one hit from either client produces one authoritative health result on both.
- EAI-04: duplicate/retried and near-simultaneous hit requests do not double-apply.
- EAI-05: both agree on death/defeat; local visual effects and local drops are not network-copied.
- EAI-06: Client B joining an active encounter receives current state/tombstone without resurrection.
- EAI-07: Client B leaves and re-enters while authority Client A stays; no duplicate/resurrection.
- EAI-08: scene transition while an encounter is active does not apply stale events to a new actor reusing local memory.

Do not test a last-player-exits-and-later-restarts scenario as if it were persistent: first-slice state is session-only and no enemy state is written to saves. If all participants leave, the area registry can be discarded and the normal game spawn lifecycle applies on a future visit.

## 7. Explicit exclusions and stop conditions

- No bosses or minibosses.
- No broad enemy catalogue rollout.
- No per-frame replication of every Actor or every animation joint.
- No general Anchor relay redesign or durable relay database.
- No save persistence for enemy records; no normal split-format writes or migration.
- No C6 work, mobile qualification, four-player proof, or exhaustive network failure campaigns.
- No player inventory/reward replication through enemy state.
- No Shipwright source edits, protocol changes, branch creation, build, or runtime launch before G1/G2 and the later exact-SHA gates.

## 8. G1 approval items

Owner review is needed for these bounded design choices:

1. Accept the generic `EnemySyncManager` + ObjectExtension core with small opt-in actor adapters, rather than separate sync code per enemy.
2. Approve the first candidate: one red Tektite on Death Mountain Trail (scene 96); the exact room/spawn index will be recorded after the local debug actor listing is available.
3. Approve one area authority/single-writer model for the first slice and the stated limited authority handoff scope.
4. Approve the four-message packet family and the session-only late-join snapshot flow.
5. Approve the accepted C5 SHA as the base for `task-005-shared-enemy-ai`.

Until those choices are approved, Phase B implementation and all builds/runtime tests remain blocked.
