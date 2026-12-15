# OoT co-op feasibility review, round 3 (D-071 / D-072)

Independent review by Claude, December 15, 2026. Advisory only; no owner decision is changed. It follows [round 1](CLAUDE_FEASIBILITY_REVIEW_REPORT.md) and [round 2](CLAUDE_FEASIBILITY_REVIEW_REPORT_R2.md).

Reviewed at planning commit [663be6b](https://github.com/PCMan369/oot-coop-planning/tree/663be6b2004534055fd1ac640da5f796d862e034). Read in full: D-072 in `DECISIONS.md`, RFC-004 (including new §13), RFC-001 A9 (including new §6), the RFC-002 cache-loss change and the roadmap. Source branch heads re-checked and unchanged since round 1: Shipwright 477696e and ad4168a, HarkinianPad e0d0b63, Anchor 5597190. I did not re-read source code this round.

## Executive verdict

**Feasible with prerequisites. The paper design is now ready for the host-only simulator, which I recommend as the next task. It is not ready for game, save or relay code.**

Confidence: **high** that the six round-2 fixes are in as written. **Medium** on the remaining analysis. Nothing was built or run, and there is still no co-op code.

What changed since round 2 is real:

- Duplicate claims are kept as a set and no longer block the merge.
- An unprovable pending record can be abandoned with a tombstone, and only the exact amount is reserved.
- The primary can roll an event forward when the backup drops, and a backup one event ahead is promotable.
- Checkpoint identity no longer needs matching payload digests. Claims are in the semantic digest. The roadmap sequence matches my recommendation.

What remains:

1. **Five small design gaps** (below). They are fixable in the RFC and are best found by the simulator.
2. **The prerequisites are unchanged:** no split-save writer, iOS on older source, relay hosting for production undecided, and gameplay hooks unproven.

## Status of round-2 findings

| Finding | Status |
| --- | --- |
| R2-1 Duplicate claims block merge | **Fixed** (D-072 §1; A9 §6.1; RFC-004 §13.1). |
| R2-2 Unprovable pending record freezes fields | **Fixed in design** (§13.4). Residual: R3-3, R3-5. |
| R2-3 Backup loss stalls or restarts the session | **Fixed** (§13.5 roll-forward). Residual: R3-1, R3-2. |
| R2-4 Backup one event ahead cannot be promoted | **Fixed** (§13.6, §7.1 step 3). Residual: R3-1. |
| R2-5 No slot for prepared candidate or W-only outcomes | **Fixed** (`pendingPrimaryCandidate`, `pendingCriticalEvents`). |
| R2-6 Pending outcomes lost in a later session | **Fixed** (§13.3). Residual: R3-4. |
| R2-7 Checkpoint chosen by sequence across sessions | **Resolved differently.** Sequences compare only within one epoch (§13.7). See R3-6. |
| R2-8 Checkpoints rarely match across devices | **Fixed** (semantic identity only). |
| R2-9 Split-save writer, R2-10 iOS pin, R2-12 hooks, R2-13 network layer | **Open.** No source change; correctly sequenced in the roadmap. |
| R2-11 Relay hosting | **Partly resolved.** A self-hosted fork is approved for development. Production is open. |
| R2-14 Claims in the digest | **Fixed.** |
| R2-15 Relay cache loss | **Fixed.** One rule everywhere: a lost cache closes the epoch. |
| R2-16 Simulator cases | **Fixed** (§13.9). |
| R2-17 Snapshot size | **Estimated** at about 65 KB; to be measured. |
| Round-1 items: CI compile checks, `TEST_MATRIX.md` drift | Still open (small). |

## Ranked findings

| # | Class | Finding | Evidence | Decision | Recommendation |
| --- | --- | --- | --- | --- | --- |
| R3-1 | High | After roll-forward the backup's assignment is revoked, so it can no longer be promoted even if it holds the same committed event. The promotion rule requires a matching "applicable term/assignment identity". If the primary then dies, a fully up-to-date replica is refused and the group goes to recovery. | Verified: RFC-004 §13.5 and §13.6; §7.1 step 3. Consequence is inference. | D-070, D-072 §5 | Let a revoked backup be promotable when its COMMITTED record matches the same event, base and result digests. Add the case to the simulator. |
| R3-2 | High | The roll-forward case where the primary crashes after fencing the backup but before finalizing has no stated rule. Nobody holds a finalized copy, the candidate sits on the primary's disk only, and the event is unprovable until that disk returns. The origin's only way out is abandonment. | Verified: §13.5, §5.1 step 4. Inference for the rest. | D-034, D-072 §4–5 | State it plainly in the UX text, and prefer fencing the backup only after the primary's finalization write is durable. |
| R3-3 | High | A fenced-and-restarted old primary: its durable `pendingPrimaryCandidate` survives a crash, but the RFC does not say whether it may resume. Resuming under an old term is wrong; discarding the candidate loses the roll-forward evidence. | Verified: §13.2, §7.1 step 6 (follower only). Inference. | D-070 | On restart, treat the candidate as evidence only and never as a live slot. The simulator should include it. |
| R3-4 | Improvement | `ABANDONED_UNPROVEN` tombstones carry across all later sessions, and the retention list has no compaction rule. Records only grow, and each is copied into every snapshot. | Verified: §13.4, invariant 11 (§10.2). Growth is inference. | D-072 §4 | Keep a bounded, per-participant tombstone set (for example the latest N) and say what happens beyond it. Count it in the size measurement. |
| R3-5 | Improvement | Reserving the "exact amount" is fine for a keyed item, but the redo for rupees is "add N". If the wallet fills between prepare and finalize, the result depends on ordering. | Verified: A9 §2.3 example and §6.4. Inference. | D-034 | Define redo operations as idempotent against the base value with a stated cap rule, so replay gives one answer. |
| R3-6 | High (residual) | With sequences compared only within an epoch, a mutable field such as the water level or age has no recency rule between two epoch histories, so it falls to the D-060 admin tie-break. A longer old session can therefore be chosen over a shorter newer one by chance. | Verified: §13.7, §8.3 step 4; D-060. Inference. | D-059, D-060 | Accept as designed if the owner is happy with the admin choice, but say so in the review text. Otherwise add a monotonic campaign generation. |
| R3-7 | High | Gameplay is synchronous. Delaying keys and items until commit means intercepting every grant and spend path. | Round 1: [z_door_shutter.c L392–398](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Door_Shutter/z_door_shutter.c#L392-L398) | D-034 | The roadmap's one-door, one-chest spike. |
| R3-8 | Blocker (prerequisite) | No durable split-save writer or recovery. | Round 1: [SaveManager.cpp L1438–1450](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/SaveManager.cpp#L1438-L1450) | D-010, D-034 | TASK-004 Checkpoints 5 and 6. |
| R3-9 | Blocker (prerequisite) | iOS builds ad4168a, without the save work, so versions and formats differ from desktop. | Round 1: [sources.lock.json](https://github.com/PCMan369/harkinianpad/blob/e0d0b63e59340627034c7ae11ae8e840a30bed34/sources.lock.json) | D-006, D-007 | One source commit for all platforms before any cross-platform session. |
| R3-10 | High | The network layer is unsafe to build on: busy loop, state read on the network thread, ignored send errors. | Round 1: [Network.cpp L46–110](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Network.cpp#L46-L110) | D-006 | Rewrite before the two-client prototype. |
| R3-11 | High | Shared boss has no base to build on. | Round 1: [HookHandlers.cpp L106–175](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/HookHandlers.cpp#L106-L175) | D-020 | Later, separate feasibility task, as already planned. |
| R3-12 | Improvement | Snapshot estimate of 65 KB is a guess. The multi-claimant claim set and tombstones make it larger. | RFC-004 §13.10 | — | Measure with real records as already planned. |

## Crash-consistency and event-state analysis

A paper trace of the revised protocol. P is PlayerState, W is WorldState. Example: player C takes a small key; A is primary, B is backup.

| Crash after | Durable state | Result |
| --- | --- | --- |
| 1. C writes PREPARED | C: private redo | If A never hears of it, C holds a scoped reservation until evidence exists or C chooses to abandon. Only the one key is reserved. **Sound.** |
| 2. A writes `pendingPrimaryCandidate` | A: candidate | Not committed. If A dies here, B cannot abort it (A may have rolled forward). Unprovable unless A returns. **R3-2, R3-3.** |
| 3. B writes COMMITTED | B: claim and outcome | Committed. Lost ACK: query and retry. If B is slow, A may roll forward the same candidate. |
| 4. A revokes B, finalizes, publishes | A: committed. B: revoked, same record | **Same candidate, so no conflict.** If A dies before finalizing, see R3-1. |
| 5. Relay accepts | Mirrors hold the claim and outcome | If A and B are gone, C can still prove the claim from a mirror. |
| 6. C applies P+W, acknowledges | C: resolved | Replays are harmless. |

Other cases:

| Case | Outcome |
| --- | --- |
| Split groups both claim one rupee | Both records kept; each player keeps only their own reward. **Duplicate reward is accepted by design.** |
| Event never provable | The affected player is told and may abandon it. A tombstone prevents a replay. |
| Backup ahead of relay, primary lost | Promoted without regressing to H, unless it was revoked first (R3-1). |
| Relay cache lost | Epoch closes; new D-039 session. Nobody refills it. |
| Every durable copy lost | Unrecoverable, as the owner has stated. |

The round-2 orphaned-key hole is closed. The remaining gaps all concern roll-forward interacting with fencing.

## Platform matrix

No new build or test evidence since round 2.

| Platform | Source and build evidence | Network evidence | Storage and lifecycle concerns | Confidence | Required proof |
| --- | --- | --- | --- | --- | --- |
| Windows x86_64 | 477696e not verified | None | Rename durability untested; SDL_net copy unchecked | Medium-low | CI compile; kill and power-loss save tests |
| Linux x86_64 | Owner built and smoke-tested 477696e | Existing Anchor sync smoke test (owner-reported) | No directory sync | Medium | Fault-injected save test |
| macOS Intel | Owner built and smoke-tested 477696e | Existing Anchor sync smoke test (owner-reported) | `fsync`, not `F_FULLFSYNC` | Medium | Same, plus minimum-OS check |
| macOS Apple Silicon | Not verified | None | As Intel | Low | Compile and launch |
| iOS and iPadOS arm64 | ad4168a only | None on device | Backgrounding can drop the backup role; sockets die on suspend | Low | Common commit; physical-device lifecycle matrix |

## Complexity and dependencies

Relative sizes (S, M, L, XL).

| Subsystem | Size | Change since round 2 | Depends on |
| --- | --- | --- | --- |
| Save schema and write path | L | Slightly larger (ledger, candidate slot, tombstones) | TASK-004 Checkpoints 5 and 6, A9 |
| D-039 merge | L | Claim-set union is simpler than blocking | Claim catalogue, milestone list |
| Clocks and scene mapping | M | Same | Scene catalogue |
| Event protocol | L | Clearer | Save path |
| Anchor relay | M | Same | Development fork approved |
| Durable replica | M | Same | Save path |
| Failover and recovery | L | Smaller: first playable may skip it | All above |
| Gameplay hooks | XL | Same | Ownership masks |
| Platform integration | M–L | Same | One source commit |
| Testing and packaging | L | Simulator specified | Five targets |

## Go/no-go gate and implementation sequence

**Go for the host-only simulator** after these are added to the RFC (small edits): R3-1, R3-2 and R3-3 as simulator cases with a stated rule, plus R3-4's bound and R3-5's redo semantics. The simulator will find more; that is its purpose.

**No-go for game, save or relay code** until the simulator passes, and each later stage is separately authorized.

| Stage | Work | Proves |
| --- | --- | --- |
| 0 | Paper fixes above; pick one source commit; confirm CI | Inputs are coherent |
| 1 | Host-only simulator, safety and conditional liveness | Protocol safety |
| 2 | Checkpoint 5 writer and 6 recovery | Save safety per platform |
| 3 | One small-key door and one chest, single player | Hooks are workable |
| 4 | Network rewrite; two players, fixed primary, self-hosted fork | End to end, including iOS resume |
| 5 | D-039 claim and merge coverage | Real campaign play |
| 6 | Backup and failover | D-070 |
| 7 | Clocks, age, more dungeons | Completeness |
| 8 | Shared boss, reviewed separately | D-020 |

Stages 2 and 3 can run alongside stage 1 once each is authorized.

## Owner decisions potentially affected

Nothing needs a new decision to start the simulator. These would be new choices:

| Question | Decision | Player-visible change | Trade-off | My suggestion |
| --- | --- | --- | --- | --- |
| May a revoked backup still be promoted for the same committed event? | D-070, D-072 §5 | None | Slightly wider promotion rule | Yes |
| Bound the tombstone set? | D-072 §4 | An old abandoned event could eventually be forgotten | Bounded saves | Yes, with a generous limit |
| Mutable-field recency between epochs: admin tie-break, or a campaign generation? | D-059, D-060 | Which water level or age wins | Simplicity or fairness | Keep D-072; revisit if testing shows surprises |
| Fence the backup only after the primary's finalize write | D-034, D-070 | None | Slightly slower degraded switch | Yes |

## Limits of this review

Nothing was built or run, and no existing file was changed. I did not re-read source code this round; I re-checked only branch heads. Source findings from rounds 1 and 2 stand at those commits. The simulator in RFC-004 §10 and §13.9 is specified but does not exist. I did not check the Windows SDL_net copy or CI history.
