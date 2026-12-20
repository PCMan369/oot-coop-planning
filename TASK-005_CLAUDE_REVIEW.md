# TASK-005 — Claude independent source review

**Review type:** Read-only, independent review.  
**Review exactly this source SHA:** `92b234e3f279222ffb01139818a9676795af7402`  
**Branch:** `task-005-shared-enemy-ai`  
**Base:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`  
**Do not modify files or push commits.**

## In-game goal

Two players in the same Death Mountain Trail area should see one red Tektite as one shared encounter. Either player can hit it; both see the same health/reaction and defeat. A late-joining or returning player should see the current encounter instead of resetting or duplicating it. Drops and player inventory remain local. Ordinary single-player behavior should remain unchanged.

## Files changed

- `soh/soh/Network/Anchor/Anchor.cpp`
- `soh/soh/Network/Anchor/Anchor.h`
- `soh/soh/Network/Anchor/EnemySyncManager.cpp` (new)
- `soh/soh/Network/Anchor/EnemySyncManager.h` (new)
- `soh/soh/Network/Anchor/HookHandlers.cpp`
- `soh/soh/Network/Anchor/Packets/AllClientState.cpp`
- `soh/soh/Network/Anchor/Packets/PlayerUpdate.cpp`
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c`
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.h`

## Review carefully

1. **Build and link:** Check C/C++ linkage, header inclusion, types, signatures, includes, and whether the new source is picked up by the existing CMake glob. Find any definite compile/link failure.
2. **Shared in-game behavior:** Check whether both clients actually see one consistent enemy position, animation, movement, hit reaction, and defeat.
3. **Follower attack collision:** The non-authority client currently short-circuits the normal Tektite update while mirroring state. Check whether the Tektite's player-attack collider is still registered there, and whether both players can be hit normally. This is a known question, not a claimed working behavior.
4. **AI target selection:** Tektite AI reads local-player-relative distance and yaw. Assess whether authority-driven behavior is acceptable when the other player is closer, and state the in-game consequence.
5. **Damage correctness:** Check hit capture, valid damage/effect forwarding, retries, duplicate request IDs, simultaneous hits, and whether any hit can apply twice or disappear.
6. **Late join / return:** Check empty snapshots, snapshots with an active actor, snapshots with defeated/removed state, updates arriving around the snapshot, and B leaving/re-entering while A remains.
7. **Lifecycle safety:** Check Actor_Kill vs Actor_Destroy timing, ObjectExtension lifetime, scene/room transitions, disconnect/reset, and stale pointers.
8. **Area identity and authority:** Check same team + exact scene/room filters, room metadata, static actor identity, authority choice, and the documented no-handoff limitation.
9. **Single-player regression:** With Anchor disabled, confirm the Tektite continues through its original update path without new requirements.

## Required response format

Return:

- **Blockers** — definite bugs that must be fixed before build.
- **High-risk issues** — plausible behavior failures, with exact code location and reasoning.
- **Minor issues** — cleanup or maintainability only.
- **Missing tests** — exact tests needed, prioritized.
- **Verdict** — `safe to proceed to focused compile` or `not yet safe`.

For each finding, include the file and function (and line range if available), explain the player-visible impact, and distinguish definite findings from hypotheses. Do not rewrite code, expand scope, or treat unrun tests as passed.

## Current verification status

No build, host test, game launch, or two-client test has been run. The exact test room and actor-list index are still to be recorded from the in-game actor debug listing. The implementation is frozen at the SHA above for this review; do not review a moving branch tip.
