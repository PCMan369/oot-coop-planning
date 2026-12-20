# TASK-005 — Claude independent source review (post-fix)

**Review type:** Read-only, independent review.
**Review exactly this source SHA:** fb6a518de6be7755c55a2c95da8d7e2cc79a0cd0
**Branch:** task-005-shared-enemy-ai
**Base:** ba543490519985e9929ac0e6e6f8bb104ea96de8
**Do not modify files, push commits, build, or launch the game.**

## In-game goal

Two players in the same Death Mountain Trail room should see one red Tektite as one encounter. Either player can hit it. Health, hit reaction, movement, and defeat should stay in sync. A late-joining or returning player should receive the current encounter, not a duplicate or a fresh full-health enemy. Drops remain local; player inventory is not shared.

## Known first-slice behavior needing owner confirmation

The area authority's player is the only player the Tektite AI actively targets in this first slice. The other player sees the same enemy and can hit it, but the Tektite does not independently chase or attack that player. This follows the approved single-writer model, but it is a gameplay limitation rather than full co-op aggro. Review whether the implementation matches that stated limitation and identify any additional risks. Do not silently expand scope or change AI target selection.

## Changes since the first review

The first review was at 92b234e3f279222ffb01139818a9676795af7402. This frozen revision includes fixes for:

- B1 — authority stability: authority is no longer recalculated each frame. New entrants request the existing encounter; simultaneous initial entrants exchange requests and use a deterministic tie-break. The discovery window is 90 frames, and self-relayed requests/updates are ignored.
- B2 — epoch sequence handling: per-entity sequence state is reset when a new epoch is accepted; duplicate and stale updates remain rejected.
- B3 — defeat publication: health zero is checked from the kill hook, and the destroyed actor's defeat/removal state is retained for later snapshots.
- H3 — disconnect cleanup: a disconnect requests an atomic reset; the Tektite update path performs cleanup on the game thread and restores ordinary local behavior for a still-live actor. Already-killed actors are not restarted.
- H5 — hit delivery: damage requests have IDs, acknowledgements, bounded retries, duplicate-result replay, and cleared local damage fields.
- H6 — empty snapshots: an authority snapshot with no selected enemy does not leave a second independent local enemy running.
- H7 — exact enemy choice: synchronization requires both configured test-room and actor-list-index values. No lowest-index auto-selection remains.
- H4 — movement cadence: the authority samples state every game frame, but unchanged states are not sent repeatedly.

## Review carefully

1. Build/link: Check all C/C++ declarations and definitions, linkage, headers, types, and source discovery for the new manager and protocol helper. Do not assume the host-only helper build proves the game target compiles.
2. Authority election: Check sequential late join with lower/higher client IDs, simultaneous join/request exchange, self-relayed team messages, stale room metadata, and sticky authority. Confirm a lower-ID late joiner cannot take over an already-established encounter.
3. Epoch and sequence: Check snapshot/update ordering, new-epoch sequence reset, late or duplicate packets, and old-area rejection.
4. Defeat/tombstone: Check authority kills at any frame alignment, OnActorKill and OnActorDestroy ordering, snapshots after actor memory is gone, and no resurrection.
5. Damage: Check request retries and acknowledgements, duplicate request IDs, near-simultaneous hits, rejected/stale hit requests, and whether any valid hit can still disappear or double-apply.
6. Late join / return: Check empty snapshots, active damaged snapshots, defeated snapshots, update arriving around snapshot time, and B leaving/re-entering while A remains.
7. Disconnect/lifecycle: Check network callback/thread boundaries, actor-list membership validation before pointer use, scene/room transitions, Actor_Kill versus destroy, and ordinary behavior after disconnect.
8. Exact target: Check both CVar gates and matching rules, including room-global actors (actor->room == -1). The actual room/index values are intentionally not filled in until an in-game debug listing is captured.
9. Follower behavior: Verify what the non-authority player sees and can do. Explicitly state whether its attack collider is absent and confirm the gameplay consequence of authority-only targeting.
10. Single-player regression: With Anchor disabled, the Tektite should continue its original update path.

## Changed files

- soh/soh/Network/Anchor/Anchor.cpp
- soh/soh/Network/Anchor/Anchor.h
- soh/soh/Network/Anchor/EnemySyncManager.cpp (new)
- soh/soh/Network/Anchor/EnemySyncManager.h (new)
- soh/soh/Network/Anchor/EnemySyncProtocol.h (new)
- soh/soh/Network/Anchor/HookHandlers.cpp
- soh/soh/Network/Anchor/Packets/AllClientState.cpp
- soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp
- soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c
- soh/src/overlays/actors/ovl_En_Tite/z_en_tite.h
- enemy_sync_tests/CMakeLists.txt (new)
- enemy_sync_tests/tests/EnemySyncProtocolTest.cpp (new)

## Verification evidence available

A standalone host test was compiled from the protocol helper and its test source with GNU C++ 14.2.0. CTest: 1/1 passed; 45 assertions. The test covers pure identity, area/pinned-room matching, authority selection helpers, epoch/sequence handling, duplicate request outcomes, and monotonic defeat/removal state.

This is only a focused host build of the pure helper test. It is not a Shipwright game build, and it does not compile the manager or Tektite adapter. No game launch or two-client test has been run. Exact test room and ActorListIndex values remain unset.

## Required response format

Return:

- Blockers — definite source defects that must be fixed before a focused compile.
- High-risk issues — plausible player-visible failures, with exact code location and reasoning.
- Minor issues — cleanup/maintainability only.
- Missing tests — exact tests still needed, prioritized.
- Gameplay limitation assessment — specifically assess authority-only targeting and the follower's missing attack collider.
- Verdict — safe to proceed to focused compile or not yet safe.

For each finding, distinguish definite findings from hypotheses. Do not modify source or treat unrun tests as passed.
