# TASK-005 Review 4 — H1–H4 Tektite corrective patch

**Review mode:** Read-only, independent source review. Do not edit, commit, or push source.
**Shipwright repository:** `PCMan369/Shipwright`
**Frozen candidate branch:** `task-005-tektite-corrections`
**Exact candidate SHA:** `b68a18c8e6a0c74c68015afdd70e62429480912a`
**Base / previously runtime-tested SHA:** `d904f0c3fa23ce0e89430d22331d9728d8db08c6`

The original tested branch and commit must remain untouched. The new branch contains the focused H1–H4 corrective patch. The authority-departure freeze observed in runtime testing is recorded separately under D-083 and is not part of this patch. The remote Tektite shadow-height issue is low-priority cleanup and is also out of scope.

## 1. H1 — remote-player contact damage

Changed: `soh/soh/Network/Anchor/DummyPlayer.cpp`, `EnemySyncProtocol.h`, protocol host tests.

- The dummy no longer forwards the value derived from `DummyPlayerDamageTable` for shared-enemy contact.
- For a validated registered Tektite hit, it reads the attacker's actual toucher from `player->cylinder.info.acHitInfo->toucher`.
- It subtracts the dummy bumper defense, clamps at zero, applies the existing Ivan co-op damage multiplier when enabled, and converts raw health units to the `DAMAGE_PLAYER` packet unit. The receiver multiplies packet damage by eight; Tektite contact damage of 8 therefore sends 1 and becomes 8 health units (half a heart).
- It uses the attacker's toucher effect, not the dummy's weapon damage-table effect.
- The collision's attacker pointer is checked against the live manager registry before dereferencing it.

Review questions:
1. Are `base.ac`, `info.acHitInfo`, and `acHitInfo->toucher` the correct fields for this collision path?
2. Does the damage/defense/multiplier conversion match `CollisionCheck_ApplyDamage` and the `DAMAGE_PLAYER` receiver for the Tektite?
3. Is the integer packet granularity safe for this Tektite slice? Identify any issue without expanding the protocol unless essential.
4. Is the actor-pointer validation safe if a collision pointer survives an actor destroy?

## 2. H2 — collision scope and PvP preservation

Changed: `DummyPlayer.cpp`, `EnemySyncManager.cpp/.h`, `EnemySyncProtocol.h`, host tests.

- `AC_TYPE_ENEMY` is enabled only when the current client is the area authority, the registered pinned red-Tektite encounter is active in the configured scene/room/index, and the dummy is live and a member of that exact team/scene/room.
- It is enabled only on the currently selected remote target, not every remote dummy in the area.
- After a hit, a damage packet is forwarded only when the attacker is the active registered Tektite and the recipient remains the selected target.
- Other enemies in the pinned room can still produce native collision reactions because the engine matches by alignment bits before the post-hit filter. This is an explicitly accepted one-enemy prototype limitation; unrelated rooms/scenes are not enabled.
- When PvP is enabled, player-aligned (`AT_TYPE_PLAYER`) hits still use the existing dummy weapon damage table. When PvP is disabled, `AC_TYPE_PLAYER` is not accepted, so teammate weapon damage stays blocked.

Review questions:
1. Does the manager's active-encounter predicate constrain the correct registered actor, area, room, CVar pin, authority and epoch?
2. Is the selected-target gate synchronized appropriately with Tektite target updates?
3. Does the post-hit filter correctly distinguish the registered Tektite from unrelated enemy collisions?
4. Does the `acHit->atFlags & AT_TYPE_PLAYER` branch preserve the pre-existing PvP path without reopening unrelated enemy forwarding?
5. Check for any collider reset/order issue introduced by clearing `AC_HIT`.

## 3. H3 — local hammer-ground distance

Changed: `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c`.

- `EnTite_CheckDamage` now receives the local player's XZ distance as a separate argument.
- The 400-unit hammer-ground proximity condition uses that local distance.
- Shared selected-target metrics remain active for normal hit reactions and the Tektite action function; local metrics are restored before unrelated movement/update work.
- The network-damage caller passes the actor's current native-local distance.

Review questions:
1. Does this isolate only the hammer-ground check, preserving selected-target yaw/distance for ordinary reactions and AI?
2. Are all call sites updated, including network-applied damage?
3. Does native single-player behavior remain identical?

A remote follower's hammer-ground event still is not transmitted to the authority. That is not addressed here and must not be described as fixed.

## 4. H4 — authority-camera culling

Changed: `z_en_tite.c`, `EnemySyncManager.cpp/.h`, `DummyPlayer.cpp`.

- The registered authoritative Tektite bypasses the `INSIDE_CULLING_VOLUME` condition when registering its MID_LUNGE AT collider.
- Remote dummy player actors receive `ACTOR_FLAG_UPDATE_CULLING_DISABLED`, ensuring their position/collider update continues when outside the local camera's update-culling volume. Draw culling is not disabled.
- This is limited to the Tektite attack path and dummy-player update flag; no global actor culling behavior is changed.

Review questions:
1. Is bypassing the culling check only for the active registered authoritative Tektite safe?
2. Does the dummy update-culling flag ensure its AC collider is registered off-camera, without unwanted draw behavior?
3. Are there any other culling checks that still prevent the MID_LUNGE collision?

## 5. Verification already performed

The standalone `EnemySyncProtocolTest.cpp` suite contains 63 assertions after the new packet-damage and collision-gate checks. It passed in a clean temporary harness using GNU C++ 14.2.0 with:

```sh
g++ -std=c++17 -Wall -Wextra -Wpedantic -Werror EnemySyncProtocolTest.cpp -o enemy_sync_protocol_test
./enemy_sync_protocol_test
```

This is host-helper test evidence only. The Shipwright `soh` target has **not** yet been rebuilt from the candidate branch, and no H1–H4 corrective runtime test has been run. Do not claim the complete patch has passed game compilation or runtime.

## 6. Required review output

Please inspect the exact candidate SHA against its base. Return:
- Blockers (definite defects / likely compile errors).
- High-risk issues (plausible gameplay failures).
- Minor issues.
- Missing regression tests.
- Confirmation of which H1–H4 fixes are correct, incomplete, or wrong.
- Any new risks introduced by preserving PvP behavior and selected-target collision gating.

Do not modify the repository. Do not broaden into authority handoff, automatic enemy discovery, other enemy types, target-switching polish, or shadow cleanup. Authority departure is a separately approved requirement under D-083 and will be handled after this patch review.
