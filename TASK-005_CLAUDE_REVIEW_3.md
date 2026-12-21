# TASK-005 — Claude independent source review (shared targeting + solo behavior)

**Review type:** Read-only, independent review.  
**Review exactly this Shipwright source SHA:** d904f0c3fa23ce0e89430d22331d9728d8db08c6  
**Branch:** `task-005-shared-enemy-ai`  
**Base:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`  
**Do not modify files, push commits, build, or launch the game.**

## In-game requirement

One red Tektite in Death Mountain Trail is one shared encounter.

- Native single-player AI/targeting/combat must remain unchanged when Anchor co-op is inactive.
- An Anchor session with no teammate in the enemy's area must behave like a normal one-player encounter.
- In a multiplayer session, one player can fight the enemy alone while teammates stay elsewhere or outside the encounter.
- If several living teammates are in the same team/scene/room, the authority chooses one eligible target by proximity; it does not require a party quorum or simultaneous engagement.
- The enemy attacks the selected player, whether local or remote. Remote enemy damage must be delivered with PvP disabled, without enabling player-versus-player damage.
- The area authority remains the single AI/state writer. Followers mirror the encounter and can damage the shared enemy.

## Current implementation changes to inspect

The revision following the second review prototype adds:

1. `EnemySyncManager::PrepareTektiteAITarget` gathers the authority player's live position and eligible remote player positions from existing `PLAYER_UPDATE` state. Remote players must match exact team, scene, and room, have a live dummy player actor, and not be dead.
2. It selects the nearest eligible player using `EnemySyncProtocol::SelectNearestTarget`; ties are resolved by lower client ID.
3. The selected target's metrics are applied before `EnTite_CheckDamage()` and remain active through the authoritative Tektite action. They are restored immediately after the action, before the remaining movement/update path. This preserves native Tektite distance thresholds and makes the 400-unit hammer-ground reaction evaluate against the same selected player.
4. When no remote teammate is in the area, the helper returns false, leaving native engine-computed local-player target metrics untouched. This is intended to preserve exact one-player behavior even when Anchor is connected.
5. `DummyPlayer.cpp` keeps remote player collision active for enemy-aligned attacks while PvP is disabled. In this mode, player-aligned weapon attacks must remain blocked; when PvP is enabled, the existing PvP collision behavior remains available.
6. The protocol host tests add single-candidate tests showing that one local or one remote player alone is a valid complete target; this does not constitute a full game build.

## Review carefully

1. **Single-player regression:** With Anchor disabled, verify the original EnTite update/action path is unchanged. With Anchor connected but no eligible remote in the area, verify the helper does not overwrite native local-player metrics. Verify both `EnTite_CheckDamage()` and the action function see the selected target when a remote teammate is present; check the 400-unit hammer-ground reaction, target-yaw equivalence, and metric restoration ordering.
2. **Solo battles in multiplayer:** Verify a single eligible remote player is sufficient; no check waits for all team members. Verify one player can fight while another stays far away in the same room. Check what happens when the other player is in another room, dead, disconnected, or has no live dummy actor.
3. **Target selection:** Verify nearest-target distances match Tektite's intended behavior, target changes are stable enough to avoid rapid oscillation, and ties are deterministic. Check stale position, vertical separation, cutscene/frozen states, local-player death, and no-eligible-target handling.
4. **Remote enemy damage:** Trace `AT_TYPE_ENEMY` from Tektite attack collider into the remote dummy player's AC filter and `SendPacket_DamagePlayer`. Verify PvP-disabled filtering permits enemy damage but still blocks player weapon damage. Verify PvP-enabled and same-team mode behavior is not regressed.
5. **Shared enemy hit handling:** Confirm either local or remote player can hit the one enemy once; validate duplicate request handling, damage response, death, and follower mirroring.
6. **Authority and packets:** Recheck discovery, late join, sticky authority, epoch/sequence, snapshot/update ordering, request validation/retries, self-relayed packets, and no resurrection.
7. **Lifecycle/threading:** Recheck disconnect cleanup, scene/room transitions, actor-list validation, kill/destroy ordering, and no live Actor access from the network thread.
8. **Build/link:** Inspect C/C++ declarations and definitions, includes, linkage, source discovery, and any ABI/layout concerns. Do not treat the host-only protocol test as proof that the game target compiles.
9. **Exact target:** Confirm the scene/room/actor-index CVar gates remain exact and room-global actors are handled only as designed.
10. **Drops/persistence:** Ensure defeat effects/drops remain local and no SaveContext writes or inventory merging were introduced.

## Changed source files

- `soh/soh/Network/Anchor/Anchor.cpp`
- `soh/soh/Network/Anchor/Anchor.h`
- `soh/soh/Network/Anchor/DummyPlayer.cpp`
- `soh/soh/Network/Anchor/EnemySyncManager.cpp`
- `soh/soh/Network/Anchor/EnemySyncManager.h`
- `soh/soh/Network/Anchor/EnemySyncProtocol.h`
- `soh/soh/Network/Anchor/HookHandlers.cpp`
- `soh/soh/Network/Anchor/Packets/AllClientState.cpp`
- `soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp`
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c`
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.h`
- `enemy_sync_tests/CMakeLists.txt`
- `enemy_sync_tests/tests/EnemySyncProtocolTest.cpp`

## Verification evidence and limitations

- The earlier 45-assertion protocol host suite passed 1/1.
- Two tests for one-candidate solo targeting were added after that pass. The current 47-assertion suite has **not yet been rerun**.
- No Shipwright game-target compile/full build has been run on this revision.
- No game launch or two-client runtime test has been run.
- Exact test room and actor-list index remain unset pending the in-game debug actor listing.

## Required response format

Return:

- **Blockers:** definite source defects that must be fixed before focused compile.
- **High-risk issues:** plausible player-visible failures with exact code locations and reasoning.
- **Minor issues:** cleanup/maintainability only.
- **Missing tests:** exact tests still needed, prioritized.
- **Single-player assessment:** separately assess Anchor-off single-player and Anchor-on with no remote teammate in area.
- **Solo multiplayer encounter assessment:** demonstrate why one player can be targeted while others are absent/distant; verify remote-target attack damage delivery.
- **Verdict:** safe to proceed to rerun host tests and a focused game-target compile, or not yet safe.

For each finding, distinguish definite defects from hypotheses. Do not modify source or treat unrun tests/build/runtime checks as passed.