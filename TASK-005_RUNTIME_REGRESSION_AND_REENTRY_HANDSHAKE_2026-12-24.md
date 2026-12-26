# TASK-005 — Respawn Regression and Re-entry Handshake Update

**Date:** 2026-12-24  
**Source repository:** `PCMan369/Shipwright`  
**Planning repository:** `PCMan369/oot-coop-planning`  
**Status:** Respawn correction passed owner-run focused runtime tests. The re-entry retry candidate's standalone host suite passed 1/1 on 2026-12-26. The owner then reported two-client build/launch and a focused gameplay smoke-test pass on the active candidate; solo fallback and exhaustive re-entry regression coverage remain unverified.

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

**Owner-reported follow-up on 2026-12-26:** two-client build and launch completed; both clients saw and attacked the same enemy, synchronization remained functional when one player left, and both clients saw the enemy after death/respawn. The owner did not restate the local HEAD SHA in that report; the active task candidate `adb53a4` is treated as the target based on the requested verification sequence. Exact build commands, toolchain versions, and logs were not supplied. This is focused smoke-test evidence only. Repeated/bidirectional re-entry and solo-fallback runtime checks remain unverified. The earlier 1/1 host-suite result applies to `adb53a4` and is separately recorded.

## 6. Next verification gate

1. Preserve/freeze exact source SHA `adb53a4c8695de10fe37fd25a39bbc8715a7d33f`; the owner did not separately echo local HEAD after the smoke test, so confirm it before review.
2. Send that exact SHA for the planned read-only Claude review. Scope the review to the initial area snapshot retry/election timing, reset behavior, edge cases, and whether the bounded retry can interfere with valid authority election. Claude should not edit files or propose unrelated refactors.
3. Carry forward the verification limits: no toolchain/build logs were supplied; solo fallback and repeated/bidirectional re-entry remain unverified. The smoke test is not an exhaustive regression.
4. After Claude's review, ChatGPT checks each finding against source and tests before any change. No PR or merge is authorized.

Do not create a PR or merge this work. Keep the baseline and prior tested branches intact.


## 7. December 26 gameplay smoke-test update

The owner reported that both clients were built and launched, followed by a short gameplay synchronization test on the active re-entry-handshake candidate. Both clients saw and could attack the same enemy; synchronization remained functional when one player left; both clients saw the enemy after death/respawn. The active task SHA `adb53a4c8695de10fe37fd25a39bbc8715a7d33f` is treated as the target based on the current verification sequence, but the owner did not separately restate the local HEAD SHA. Commands, toolchain versions, and logs were not supplied. Record this as a focused owner-reported smoke-test pass, not comprehensive regression proof. Repeated/bidirectional area re-entry and solo-fallback runtime behavior remain unverified.
