# TASK-005 — Respawn Regression and Re-entry Handshake Update

**Date:** 2026-12-24  
**Source repository:** `PCMan369/Shipwright`  
**Planning repository:** `PCMan369/oot-coop-planning`  
**Status:** Respawn correction passed owner-run focused runtime tests. The re-entry retry candidate's standalone host suite passed 1/1 on 2026-12-26; full game builds and runtime validation remain pending.

## 1. Respawn actor-teardown correction — passed

- **Branch:** `task-005-respawn-reconciliation`
- **Commit:** `c080498eacfd201b0d4d0595dd9a1b12705dcdfa`
- **Parent:** `a0d80689a128a56cecef766b01969944a965ecfa`
- **Changed files:** `EnemySyncManager.cpp`, `EnemySyncProtocol.h`, and `EnemySyncProtocolTest.cpp`.
- **Correction:** only a confirmed health-zero Tektite creates a permanent removal tombstone. A live actor destroyed during local actor-context teardown retains its latest authoritative state so the local representation can be reconstructed.
- **Build evidence:** the owner reported that both game builds were completed and launched on the two CachyOS clients. Toolchain versions, exact commands, and logs were not provided.
- **Runtime evidence:** all five focused checks passed:
  1. Player 1 respawns and sees the Tektites.
  2. Player 2 respawns and sees the Tektites.
  3. The other player continues to see them.
  4. Tektites continue attacking normally.
  5. Both players can damage them.
- The standalone protocol host suite was not confirmed as run on this SHA.

## 2. Intermittent area re-entry observation

The owner initially described a few occasional failures, then clarified the observed failure may have happened only once. Another leave/return fixed it. The owner then tried both quick and delayed re-entry with both players; all follow-up attempts worked. The intermittent issue is therefore documented as non-reproduced during the focused retest, not considered proven fixed.

## 3. Likely initial-snapshot/self-election race

The existing initial discovery path sends an `ENEMY_STATE_REQUEST`, then can self-elect after one `kAuthorityDiscoveryFrames` interval (90 frames). The periodic snapshot retry is later in the same update function. When a returning client temporarily sees no eligible remote area member, it may start its local election while the first snapshot request is pending. If the request reaches the server before the remote client's cached scene/room membership is refreshed, the existing authority may decline to answer. At the 90-frame deadline, the returning client self-elects before the retry path runs; the newly elected local authority then no longer requests a snapshot. That can leave clients with competing authority terms/epochs or stale representations until another area transition.

This is a source-based hypothesis. The owner's quick and delayed tests did not reproduce the failure; no packet trace/log was available to prove that this exact sequence caused the reported occurrence.

## 4. Bounded correction

- **Branch:** `task-005-reentry-handshake`
- **Commit:** `adb53a4c8695de10fe37fd25a39bbc8715a7d33f`
- **Parent:** `c080498eacfd201b0d4d0595dd9a1b12705dcdfa`
- **Changed files:**
  - `soh/soh/Network/Anchor/EnemySyncManager.cpp`
  - `soh/soh/Network/Anchor/EnemySyncManager.h`
  - `soh/soh/Network/Anchor/EnemySyncProtocol.h`
  - `enemy_sync_tests/tests/EnemySyncProtocolTest.cpp`
- A client that is otherwise eligible for initial self-election now retries the pending area snapshot once after the first 90-frame discovery window. It waits one more 90-frame window; if no snapshot is accepted and no peer has claimed authority, it retains the existing local self-election fallback.
- The retry counter is reset when the area manager resets or the local client no longer has a sole initial-authority candidacy.
- The change does not add packet types or fields. It does not change pause signaling, combat eligibility, enemy AI, authority handoff terms, Tektite identity, or lifecycle rules.
- The fallback is still bounded: absent a responding area authority, local authority is established after at most two discovery windows. This may add up to 90 frames to initial authority acquisition after the first request timeout, without disabling ordinary local Tektite behavior during that interval.

## 5. Regression tests and verification state

Pure protocol assertions now cover:
- retry when the request remains pending at the 90-frame boundary;
- no retry after a snapshot is received;
- no retry when no request is pending;
- no retry when a peer has already requested authority;
- no second retry after the single retry budget is exhausted;
- no retry before the configured frame window expires.

The new branch was inspected after commit. The expected helper, manager counter, reset behavior, retry-before-promotion ordering, and all test cases are present. The repository comparison confirms one commit ahead of the respawn-tested parent with only the four files listed above changed.

**Not yet performed on `adb53a4`:** full `soh` build on either client, two-client launch, repeated re-entry runtime checks, or Claude review. The owner ran the standalone host suite after using the repository-root command; result was `100% tests passed, 0 tests failed out of 1`. This host-test result applies to `adb53a4` only and does not substitute for the full game builds. The owner’s earlier build/runtime results apply only to ancestor `c080498`.

## 6. Next verification gate

1. Inspect the existing local working tree before switching branches; preserve any uncommitted work.
2. Keep testing exact SHA `adb53a4c8695de10fe37fd25a39bbc8715a7d33f`.
3. The standalone `enemy_sync_tests` suite has passed 1/1 on the owner's machine.
4. Build the full game on both CachyOS clients.
5. Repeat area exit/re-entry in both directions. Include at least one run where the returning player enters while the other player is already in the encounter. Confirm both clients converge without a second leave/return; also confirm solo fallback.
6. After all build/runtime checks pass, freeze the SHA and only then send it for the planned read-only Claude review.

Do not create a PR or merge this work. Keep the baseline and prior tested branches intact.
