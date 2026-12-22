# TASK-005 — Proposed protocol extensions for automatic discovery, handoff, and pause

**Status:** Design proposal only. The existing Anchor server relay path for targeted `PLAYER_UPDATE` payloads has now been source-verified; no server/relay changes appear necessary for pause status. No Shipwright source changes are authorized by this document.  
**Date:** 2026-12-22  
**Base candidate:** `PCMan369/Shipwright` / `task-005-tektite-corrections` / `b68a18c8e6a0c74c68015afdd70e62429480912a`  
**Related owner requirements:** D-082 (automatic discovery), D-083 (authority continuity), D-084 (pause handling).

## 1. Design goals

- Keep the existing four enemy message types: `ENEMY_STATE_REQUEST`, `ENEMY_STATE_SNAPSHOT`, `ENEMY_DAMAGE_REQUEST`, and `ENEMY_STATE_UPDATE`.
- Keep the current `epoch` as the stable area-session identity. Do not change it whenever authority changes.
- Add a separate monotonic `authorityTerm` to fence former authorities.
- Keep one authoritative simulation writer for each active shared area; elect only from unpaused area members.
- Keep pause separate from area membership. A paused client remains in the area session but cannot be the active simulation authority or a combat target.
- Automatically register all supported static Tektites and the first supported dynamic/child-spawned Tektites from `EnEncount1`.
- Transfer the latest enemy records, tombstones, sequence state, and damage-request deduplication state on takeover.

## 2. Pause status: reuse the existing PLAYER_UPDATE route

No new packet type is proposed for pause status.

### 2.1 Normal player update

Extend ordinary `PLAYER_UPDATE` with:

```json
{
  "type": "PLAYER_UPDATE",
  "isPaused": false,
  "sceneNum": 96,
  "curRoomNum": 0
}
```

The existing position, animation, state flags, invincibility, and other fields remain unchanged.

### 2.2 Pause-only player update

Register an Anchor callback for the existing `OnKaleidoUpdate` hook. On pause entry, send a small `PLAYER_UPDATE` variant to the same recipients:

```json
{
  "type": "PLAYER_UPDATE",
  "pauseStatusOnly": true,
  "isPaused": true,
  "sceneNum": 96,
  "curRoomNum": 0,
  "targetClientId": 1234,
  "quiet": true
}
```

The receiver must detect `pauseStatusOnly` first and update only `AnchorClient.isPaused`. It must not apply default values to pose, state flags, animation, or invincibility data. Send on the pause-state transition, not every menu frame. The first normal `PLAYER_UPDATE` after resume explicitly sends `isPaused=false`.

Add `isPaused` to `AnchorClient` with a false default and read it with a defaulted `value()` in `JsonConversions.hpp`, so older `ALL_CLIENT_STATE` snapshots remain parseable.

**Relay verification — passed by source inspection:** the current Anchor server `client.go` checks for `targetClientId` before `targetTeamId` or room broadcast, forwards the packet directly to that client in the same room, and returns. It does not validate the packet type or require a full `PLAYER_UPDATE` payload. Therefore a pause-only variant with `targetClientId` can use the existing server relay without a server change. This verifies routing semantics, not runtime end-to-end behavior; the client receiver must still branch on `pauseStatusOnly` before reading normal pose fields. Source: [Anchor client.go](https://github.com/garrettjoecox/anchor/blob/main/client.go#L65-L100).

## 3. Enemy session identity and authority generation

### 3.1 Keep area epoch stable

Treat the current enemy `epoch` as an area-session ID:

- It is created when the first authority claims a new shared area session.
- It remains unchanged when authority transfers or pauses.
- It changes only when the old area session is legitimately discarded (for example, the last participant leaves and a later visit starts a fresh session).

### 3.2 Add authorityTerm

Add an unsigned `authorityTerm` to enemy request/snapshot/update messages.

- Initial authority starts at term 1.
- Each successful takeover increments the term by exactly one.
- Each authority-originated update and snapshot carries both `authorityClientId` and `authorityTerm`.
- Each `ENEMY_DAMAGE_REQUEST` carries the term the requester believes is current.
- The receiver accepts ordinary state updates and damage requests only for the current area epoch and current term, from the current authority where applicable.
- A returning former authority cannot publish with its stale term.

Do not overload the existing `epoch` as both session ID and authority term. The current follower snapshot logic resets entry sequences when epoch changes; changing the epoch during takeover would unnecessarily reset important per-entry ordering.

## 4. Deterministic authority election and takeover

### 4.1 Candidate eligibility

Separate three predicates:

**Area member:** online, save-loaded, same Anchor team, same scene and room. Pause does not remove area membership.

**Simulation-authority candidate:** an area member who is not paused. Being dead is not, by itself, a reason to remove the client from simulation authority; target eligibility remains a separate rule.

**Combat target:** an area member who is online, save-loaded, alive, has a live dummy actor where remote, and is not paused.

### 4.2 Election

- When the current authority disconnects, leaves the exact area, or reports paused, determine eligible unpaused members from the same roster on every client.
- Preserve the current deterministic lower-client-ID tie-break: the lowest eligible client ID becomes the candidate.
- A remaining single unpaused participant is sufficient; no quorum.
- If all members are paused, suspend simulation authority (no active writer) while retaining the session, entries, and tombstones. When one resumes, that participant becomes the eligible candidate.
- If a network stall occurs without a server disconnect event or pause indication, use the existing normal `PLAYER_UPDATE` cadence as a liveness signal and a bounded timeout. Pause must be an explicit state and must not be misclassified as a network stall.

### 4.3 Takeover snapshot

Use the existing `ENEMY_STATE_SNAPSHOT` as the takeover checkpoint; do not add an authority-transfer message initially.

The new authority sends a direct snapshot to every current area member, including:

- stable `epoch`;
- new `authorityClientId`;
- `authorityTerm = previousTerm + 1`;
- per-entity state records and each record's sequence high-water mark;
- live, defeated, and removed lifecycle states;
- bounded damage request IDs and their recorded outcomes needed to avoid reapplying a request whose acknowledgement may have been lost;
- any dynamic spawn identity/parent information required to recreate the same logical actor.

A client accepts a higher term only when:
1. it is exactly the next term;
2. the sender is an active unpaused member in the exact area;
3. the sender is the deterministic election winner based on the locally known roster/pause states;
4. the snapshot epoch matches the current area session.

After the takeover snapshot is accepted, ordinary `ENEMY_STATE_UPDATE` packets from the new authority are accepted at the new term. Packets from the previous owner are rejected even if they arrive late. A former authority that resumes requests/applies the current snapshot and remains a follower.

**Open risk to test:** pause updates, roster changes, and takeover snapshots may be observed in different orders. Add a bounded election/claim stabilization rule or a targeted resynchronization path if two clients can derive different winners during the transition. Do not solve split-brain by adding a party quorum.

## 5. Automatic enemy registry and identity

### 5.1 Adapter registry

Use a generic registry core with opt-in actor adapters. An adapter provides subtype eligibility, static/dynamic classification, capture/apply, promotion, and defeat/removal semantics. The manager must not synchronize every actor in `ACTORCAT_ENEMY`.

### 5.2 Static Tektites

- Scan after scene actor setup; `ActorListIndex` is assigned after each static spawn and before `OnSceneSpawnActors`.
- Discover every supported red Tektite, not one CVar-selected index.
- Static ID is derived from session/area identity plus scene, actor-list index, actor ID, params, and the chosen room-scope rule.
- Remove the `TestTektiteRoom` and `TestTektiteActorListIndex` dependency from normal operation.

### 5.3 Dynamic child Tektites from EnEncount1

The first explicitly supported dynamic case is a red Tektite created by the `EnEncount1` Tektite spawner via `Actor_SpawnAsChild()`.

That spawner chooses timing based on the local player's proximity and chooses spawn positions with a randomized offset and floor raycast. Therefore, do not assume independently running spawners on multiple clients create matching children.

Proposed behavior:

1. Give the spawner a stable source ID. For a statically placed spawner, derive it from its scene actor-list identity.
2. Only the area authority advances the supported Tektite-spawn logic for that spawner.
3. On spawn, the authority assigns a monotonic area-session entity ID and publishes a spawn event in the existing `ENEMY_STATE_UPDATE` stream. The record contains child actor ID/params, parent spawner entity ID, room, world position/rotation, and initial captured state.
4. The follower locates the matching spawner by its stable source ID and creates/reconciles the child through `Actor_SpawnAsChild()`, preserving the parent relationship needed by `EnTite_Destroy()`.
5. Add a narrow guard inside `EnEncount1_SpawnTektites()` so a non-authority follower still runs `EnEncount1_Update()` and its ordinary timer cadence, but skips only the local randomized child-spawn decision. Do not freeze the entire `EnEncount1` actor with `ShouldActorUpdate`; that would also stop its timer and any unrelated update behavior.
6. On the authority, the existing function increments `curNumSpawn` and `totalNumSpawn` after a successful child spawn. When a follower processes the authoritative spawn record, it creates the matching child with `Actor_SpawnAsChild()` and increments those same two counters exactly once. The existing `EnTite_Destroy()` decrements the parent's `curNumSpawn` on each local child destruction, keeping concurrent-child accounting aligned. Define duplicate-event protection so retries cannot increment counters twice.

Because `Actor_SpawnAsChild()` assigns `parent` after `Actor_Spawn()` returns, use `OnActorInit` or an equivalent post-parent-link callback for child registration. The early `OnActorSpawn` callback is too early to read the final parent relationship.

Dynamic parent spawners that are themselves runtime-spawned remain unsupported until they have a stable authority-issued source identity. Do not invent a pointer-based network identity.

## 6. Tektite promotion state

A takeover must make the follower's Tektite executable, not just visually similar.

The mirrored state needs a portable `actionFuncId`; never serialize a raw function pointer. This is required because the action byte is not sufficient: the flip-on-back and flip-upright setup functions change the active function without necessarily changing the action byte.

The `SkelAnime` struct audit in `soh/include/z64animation.h` identifies the relevant portable fields: `mode`, an adapter-defined `animationId` in place of the local `animation` pointer, `startFrame`, `endFrame`, `animLength`, `curFrame`, `playSpeed`, `morphWeight`, `morphRate`, an adapter-defined `updateModeId` in place of the local `update` function pointer, `movementFlags`, `prevRot`, `prevTransl`, and `baseTransl`. `skeleton`, `skeletonHeader`, `jointTable`, and `morphTable` are local pointers/arrays; never serialize pointer values. The existing pose arrays should continue to be copied by value. Build a finite animation-ID map from the Tektite's actual referenced animation headers (including idle, attack, lunge phases, recoil/stun and flip animations), then reconstruct the local pointers/update routine using those IDs. Keep transform, velocity, health, action variables, flip/stun/recoil state, and pose tables too.

When health reaches zero and defeat is committed, preserve the defeat tombstone and let the per-client local death/BodyBreak/effect path complete. Do not transfer live AI or re-run a fresh death/loot spawn on takeover.

Before the new authority executes its first AI frame:
1. apply the latest record and action-function mapping;
2. reconstruct its current animation state;
3. clear stale AC/AT hit flags and one-frame collision data to avoid replay;
4. preserve sequence and damage-request deduplication state;
5. only then allow the actor update to run.

## 7. Required test matrix

- Authority pauses; second client becomes authority and the same Tektite continues.
- Former authority resumes and reconciles as a follower; no stale overwrite.
- Authority leaves room or disconnects; same takeover behavior.
- Authority pauses during lunge, stun/recoil, and flip; action/animation continue validly.
- Follower pauses while red and while not red; paused player is excluded from target/collision eligibility.
- Both pause; state stays retained; first resuming participant becomes authority.
- Stale old-term update and stale damage request are rejected.
- Damage request accepted just before handoff is not applied twice after takeover.
- Static Tektites auto-register without CVars.
- EnEncount1 dynamic Tektite child appears once, at the authority-issued transform, with correct parent lifecycle and counters.
- Late join receives static/dynamic live records and tombstones without duplication/resurrection.
- Test both authority directions, one remaining player, and more than two area members where practical.

## 8. Gates and boundaries

This is a proposal, not source authorization. Before implementation:

1. Implement and runtime-test the pause-only `PLAYER_UPDATE` variant using the already verified target-client relay route.
2. Finalize room-independent actor scope and the EnEncount1 follower guard/counter reconciliation; keep the parent actor updating while suppressing only its local Tektite spawn branch.
3. Audit exact SkelAnime fields and action-function mapping.
4. Review the authorityTerm/takeover-snapshot and damage-deduplication extension against the existing packet code.
5. Owner approves this contract before source edits. Any requirement for a new message type or broader relay redesign returns separately.

Keep the red Tektite as the only enemy adapter. No persistent enemy save state, loot/inventory sharing, broad Anchor rewrite, PR, or merge is included.
