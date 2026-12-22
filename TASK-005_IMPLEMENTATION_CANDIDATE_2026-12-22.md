# TASK-005 — Automatic Tektite Discovery, Pause, and Authority-Handoff Candidate Report

**Date:** 2026-12-22  
**Repository:** `PCMan369/Shipwright`  
**Branch:** `task-005-auto-discovery-handoff`  
**Candidate HEAD:** `a0d80689a128a56cecef766b01969944a965ecfa`  
**Base:** `b68a18c8e6a0c74c68015afdd70e62429480912a`  
**Status:** Source candidate created; static inspection only. Not yet built or runtime-tested.

## Summary

This candidate implements the owner-approved coordinated design for pause awareness, authority continuity, and automatic enemy discovery. It retains the existing four enemy packet types and extends their payloads/state records. The first automatic adapter is deliberately limited to red Tektites that are statically placed or spawned by the native `EnEncount1` Tektite spawner.

## Implemented

- **Pause signaling:** the existing `OnKaleidoUpdate` hook publishes a pause-only `PLAYER_UPDATE` while regular player actor updates are stopped. Pause-only messages update pause/area metadata without overwriting the last live pose or combat state.
- **Late-join pause state:** `isPaused` is included in the cached client state sent through `UPDATE_CLIENT_STATE`, read from `ALL_CLIENT_STATE`, and refreshed on resume. A late joiner can therefore distinguish a paused teammate from an active combat target.
- **Pause-aware collision/targeting:** paused remote dummies do not register enemy collision or PvP collision and are excluded from Tektite target selection and remote enemy damage forwarding.
- **Authority continuity:** an unpaused, eligible area member is selected deterministically when the current authority is paused, leaves the exact area, or disconnects. The successor reuses the area epoch and increases the authority term. State messages are accepted only from the current authority and current term; takeover snapshots must have a strictly newer term. A newly joining client can accept a snapshot from an already-advanced term.
- **Portable AI restoration:** the Tektite adapter serializes action-function and animation identities plus animation mode/frame/speed/morph continuation data. The successor rebuilds its process-local animation update callback; no function pointer is sent over the network.
- **Static discovery:** supported red Tektites in the current scene/room are registered automatically using scene, room, actor-list index, actor ID, and params.
- **Dynamic discovery:** red Tektites created as children of static `EnEncount1` Tektite spawners use authority-issued dynamic IDs. Followers suppress independent random spawner decisions, adopt/reconcile the authoritative child, and synchronize spawn counters. Dynamic serial high-water state survives handoff.
- **Area teardown:** destruction of a still-live enemy during scene/room teardown does not create a false removal tombstone. Actual defeat/removal remains represented by lifecycle state.
- **Tests added:** protocol helpers and host assertions cover pause eligibility, deterministic authority choice, initial/takeover term acceptance including missed terms/stale terms, dynamic IDs, and teardown-vs-removal decisions.

## Changed source files

1. `soh/soh/Network/Anchor/EnemySyncProtocol.h`
2. `soh/soh/Network/Anchor/EnemySyncManager.h`
3. `soh/soh/Network/Anchor/EnemySyncManager.cpp`
4. `soh/soh/Network/Anchor/Anchor.h`
5. `soh/soh/Network/Anchor/JsonConversions.hpp`
6. `soh/soh/Network/Anchor/HookHandlers.cpp`
7. `soh/soh/Network/Anchor/DummyPlayer.cpp`
8. `soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp`
9. `soh/soh/Network/Anchor/Packets/UpdateClientState.cpp`
10. `soh/soh/Network/Anchor/Packets/AllClientState.cpp`
11. `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.h`
12. `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c`
13. `soh/src/overlays/actors/ovl_En_Encount1/z_en_encount1.c`
14. `enemy_sync_tests/tests/EnemySyncProtocolTest.cpp`

The branch is 9 commits ahead of the base and changes these 14 files. The previously tested `task-005-tektite-corrections` branch was not modified.

## Static checks performed

The source review checked that:

- the old scene/room/actor-index test CVar pin and pinned-identity helper are removed from the manager/protocol helper;
- exactly one `OnSceneSpawnActors` definition remains;
- pause-only update and cached pause-state paths are present;
- authority term fields/checks exist in snapshot/update/damage paths;
- static and dynamic registration paths and the EnEncount1 spawner guard are wired;
- portable Tektite action/animation identifiers are serialized and restored;
- live actor teardown does not create a false tombstone; the old authority captures and publishes the last live state before dropping its actor reference; and
- host-test assertions cover the new protocol helpers.

All of these textual consistency checks passed. **They are not a substitute for compilation or execution.**

## Not yet verified

- Full `soh` build on the desktop CachyOS system.
- Full `soh` build on the Jasper Lake Chromebook CachyOS system.
- Standalone `enemy_sync_tests` execution at this SHA.
- Authority pause/resume while another player remains in the area.
- Authority leaves the room/scene or disconnects; successor continues the same live enemy.
- Former authority returns and correctly becomes a follower without stale state or duplicate AI.
- Follower pauses while hit-flashing and while not hit-flashing; no new hit, health loss, or knockback occurs while paused; resume reconciles correctly.
- Static Tektites auto-register in more than the original test area without setting any test CVars.
- Dynamic EnEncount1-spawned Tektites receive the same IDs/positions/counters and do not duplicate across clients or late joins.
- Defeat/removal before and after takeover never resurrects an enemy.
- Anchor-disabled and no-teammate single-player paths remain native.
- Previously open H2 unrelated-collision isolation, H3 local hammer-distance behavior, and H4 camera/culling behavior.

## Required validation sequence

1. On each CachyOS machine, inspect the existing checkout and working tree before switching branches. Preserve all local modifications and reuse the existing checkout/build directory; do not run a destructive reset or create a second clone.
2. Build this exact candidate SHA and run the standalone host suite. Record the exact SHA and results for each machine.
3. If both builds and host tests pass, run the two-client scenarios listed above. Re-run after any fixes on a new frozen SHA.
4. Only after the candidate builds and runtime tests pass should the exact frozen revision be sent to Claude for one read-only review. ChatGPT then verifies every finding before any fixes.

## Boundaries

- Do not add another enemy adapter yet. The first adapter covers red Tektites and the native EnEncount1 Tektite-spawner path only.
- Do not modify Anchor server routing or add packet types unless a runtime finding proves the current client/relay path insufficient and the owner approves a focused design change.
- The remote red Tektite shadow defect remains deferred and is not a functional acceptance blocker for this work.
- No PR or merge is created or authorized by this candidate report.
