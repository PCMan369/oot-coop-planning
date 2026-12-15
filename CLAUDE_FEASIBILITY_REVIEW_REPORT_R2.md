# OoT co-op feasibility review, round 2 (D-071)

Independent review by Claude, December 14, 2026. Advisory only; no owner decision is changed. It follows [round 1](CLAUDE_FEASIBILITY_REVIEW_REPORT.md) (commit ee90fc6).

Reviewed at planning commit [48f082a](https://github.com/PCMan369/oot-coop-planning/tree/48f082aa59032249d20f0c52f018cfd09eba276c): revised [RFC-004](https://github.com/PCMan369/oot-coop-planning/blob/48f082aa59032249d20f0c52f018cfd09eba276c/RFC-004_SHARED_EVENTS_CHECKPOINTS.md), proposed [A9](https://github.com/PCMan369/oot-coop-planning/blob/48f082aa59032249d20f0c52f018cfd09eba276c/RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md), the RFC-002 resync changes and the handoff documents. `DECISIONS.md` did not change. The source branch heads are the same as in round 1 (Shipwright 477696e and ad4168a, HarkinianPad e0d0b63, Anchor 5597190).

## Executive verdict

**Still feasible only with prerequisites and changes, and still not ready to implement as written. It is much closer.** A host-only protocol simulator is a sensible next task once findings 1–6 are fixed on paper.

Confidence: **high** on what the documents say and on round-1 source facts, **medium** on the failure analysis and effort. Nothing was built or run. There is still no co-op code.

What improved:

- Consumed claims now carry an owner and event ID, which closes the main orphaned-item hole.
- One latest snapshot replaces the event tail and chunked transfer.
- There is now a defined commit point, and writes per mixed event fall from about seven to five.

What holds it back:

1. **Ordinary split-group play can block the merge permanently.** Two different claims for one location are rejected, and no rule resolves them.
2. **An unresolved private record can freeze a player's rupees or keys** and every later shared pickup.
3. **A dropped backup can still stall or restart the whole session.**
4. **The prerequisites are unchanged:** no split-save writer, iOS on older source, relay hosting undecided.

*Verified* below means read in the documents or source. *Inference* means my reasoning from them, not demonstrated.

## Status of the round-1 findings

| Round-1 finding | Status now |
| --- | --- |
| 1 Relay hosting | **Open.** RFC-004 §12 lists self-hosting as a development option only. |
| 2 Orphaned consumed item | **Mostly fixed** (claim identity, outcome ledger in snapshots). Remaining gap: R2-6. |
| 3 No split-save writer | **Open.** No source change. |
| 4 iOS pin lacks save work | **Open.** No source change. |
| 5 Synchronous gameplay hooks | **Open.** Not addressed by the design changes. |
| 6 Stalls behind one sequencer | **Open, sharper.** See R2-3. |
| 7 Write cost | **Improved** (about five full writes). Rupees stay critical pending your decision. |
| 8 Checkpoint chosen by sequence across sessions | **Open.** §8.3 step 3 is unchanged in substance. |
| 9 Ambiguous commit point | **Fixed.** The backup's durable COMMITTED record decides. Follow-on defect: R2-4. |
| 10 Unsafe networking layer | **Acknowledged** in §8.5. Source unchanged. |
| 11 Shared boss, 12 legacy team sync | **Open**, unchanged. Boss is sequenced later. |
| 13 Full snapshot instead of tail | **Adopted.** |
| 14 Restricted canonical JSON | **Not adopted.** Optional. |
| 15 Stale test matrix | **Open.** `TEST_MATRIX.md` WPS-03/05/07 and TIME-01/02 unchanged. |
| 16 CI compile checks | **Open.** |
| 17 Meaning of "zero loss" | **Addressed** in §12; needs your confirmation. |
| 18 Flags that can go backwards | **Partly covered** by D-030 (clear flags stay local). Switch flags still need the audit. |
| 19 Player limit, grace period, clock rates | **Open.** |
| 20 Copied save shares an identity | **Fixed.** Duplicate live IDs are rejected (§4.2). |

The pin corrections are right. The erratum in the packet matches what I verified.

## Ranked findings

Sections refer to RFC-004 unless stated.

| # | Class | Finding | Evidence | Decision | Recommendation |
| --- | --- | --- | --- | --- | --- |
| R2-1 | Blocker (new) | Two records for one `claimId` block D-039 acceptance, with no resolving rule. If any two subsets of the group each collect the same rupee or key before merging, the campaign cannot start. A co-op claim meeting a legacy-imported one does the same. | Verified rule: A9 §2.1, §4.6; §10.3 M5. That split play happens is inference from D-003 and D-039. | D-003, D-004, D-039 | Keep the location consumed and keep **all** claimant records as a set. Change no PlayerState. A co-op record absorbs a legacy one. |
| R2-2 | Blocker (design, new detail) | An unprovable PREPARED record blocks the affected fields (the whole rupee or key value), all later mixed events for that player, and save copy. An ordinary crash just after PREPARED, before the primary hears of it, has no stated source for an explicit abort. | Verified: §5.1 crash list; A9 §2.3; §11 item 5. Reachability is inference. | D-034 | Within a session, the primary permanently marks an unknown eventId as aborted and answers NOT_COMMITTED. Across sessions, decide an explicit abandonment rule. Lock only the pending amount, not the whole field. |
| R2-3 | High | A missing backup acknowledgement makes the event IN_DOUBT. No later critical event runs, and degraded mode is forbidden until the backup answers or the session is fenced and re-merged. A backgrounded iPad can cause this while the primary is healthy. | Verified: §5.2, §5.5 step 3. Consequence is inference. | D-070 ("lack of a backup alone must not indefinitely stop gameplay") | Let the primary **roll forward** after the relay revokes the backup: commit as degraded, never abort. The backup can only match or lag, so nothing contradicts. |
| R2-4 | High (new) | Promotion rules conflict. A backup holding committed H+1 must durably verify the relay's older H first, while snapshots older than its current one are discarded as stale. Test case B4 cannot pass as written. | Verified: §7.1 steps 3–4 against step 6; §8.5 step 5; §4.2 item 3. | D-070 | A backup whose COMMITTED record chains exactly from the relay's H and digest is eligible without rewriting H. |
| R2-5 | High (new) | The schema has nowhere to keep a primary's prepared candidate, or a shared-only event's outcome. §5.1 requires both to survive a restart. A9 defines claims, the origin's private record and mixed outcomes only. | Verified: §5.1 steps 2–3; A9 §2. | D-034, D-070 | Add a bounded pending-candidate record to A9, and record shared-only outcomes too. |
| R2-6 | High | Pending outcomes are preserved through D-070 recovery, but nothing says an ordinary later D-039 session carries them forward. If the origin is absent and others save the new world, the proof can be overwritten. Key spends have no permanent record. | Verified text: §3.2 retention; A9 §2.4. Loss path is inference. | D-003, D-039 | Union unresolved ledger entries into every merged world until the origin finalizes. |
| R2-7 | High (from round 1) | Checkpoint selection takes the highest sequence, but each session restarts at 0 and sessions have no order. | Verified: §4.1 item 3, §8.3 step 3. | D-059, D-070 | Order by a monotonic campaign generation, then sequence. |
| R2-8 | High (new) | Two devices' checkpoints may never match. A checkpoint needs identical payload digests, and the payload includes ledger fields that differ by device or time (publication, durability mode). Recovery would fall back to a full merge nearly every time. | Verified: §3.2, §8.2; A9 §2.4 fields. Frequency is inference. | D-070 | Match on session, sequence and semantic digest. Combine ledgers separately. |
| R2-9 | Blocker (prerequisite) | No durable split-save writer or recovery. | Round 1: [SaveManager.cpp L1438–1450](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/SaveManager.cpp#L1438-L1450) | D-010, D-034 | TASK-004 Checkpoints 5 and 6, with a durable-success result. |
| R2-10 | Blocker (prerequisite) | iOS builds ad4168a, without the save work. | Round 1: [sources.lock.json](https://github.com/PCMan369/harkinianpad/blob/e0d0b63e59340627034c7ae11ae8e840a30bed34/sources.lock.json) | D-006, D-007 | One source commit for all platforms. |
| R2-11 | Blocker (for relay work only) | Hosting and authority of a modified relay are undecided. The simulator does not need it. | Verified: §11 item 9, §12. | D-008, D-011 | Decide before relay code. |
| R2-12 | High | Gameplay is synchronous. Delaying a key or item until commit means intercepting every grant and spend path. | Round 1: [z_door_shutter.c L392–398](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Door_Shutter/z_door_shutter.c#L392-L398) | D-034 | One-door, one-chest spike. Still the largest unknown. |
| R2-13 | High | Source problems are unchanged: network thread busy loop and races, silent drops, and whole-save team sync. | Round 1 findings 10 and 12. | D-001 | Rewrite the layer; disable legacy packets in co-op. |
| R2-14 | Improvement | The semantic digest field list in §3.1 omits claim records, although §3.2 and A9 say they are included. §3.1 also says never silently omit a field. | Verified: §3.1 against A9 §2.4. | D-059 | Add `claims` to the projection and test vectors. |
| R2-15 | Improvement | RFC-002 says a missing relay cache during a session ends the session. RFC-004 says a healthy primary may refill it. | Verified: RFC-002 resync step 4; §8.5 last subsection. | D-070 | Pick one. Refilling is safe only if the relay still holds the watermark. |
| R2-16 | Improvement | The simulator matrix lacks several cases above. | §10.3 | — | Add: backup ahead at promotion, crash after origin PREPARED with no abort, split-group duplicate claim, pending outcome across a new session, checkpoint match between primary and backup. |
| R2-17 | Unresolved | Claim records will dominate snapshot size. About 230 category-B entries plus 100 shared Skulltulas at roughly 200 bytes each is about 65 KB, against 3.5–6 KB today. That fits the 1 MiB cap but is written and sent on every critical event. | RFC-001 §1.4 counts; size is my estimate. | — | Measure with real records. Still no need for chunking. |

## Crash-consistency and event-state analysis

This is a paper trace of the revised RFC. P is PlayerState, W is WorldState.

### Mixed W+P event, origin is a third player

Example: player C takes a small key, A is primary, B is backup.

| Crash after | Durable state | What can happen |
| --- | --- | --- |
| 0. Nothing | Old state | Nothing to recover. The actor may already have changed memory (R2-12). |
| 1. C writes PREPARED | C: private redo | If A never hears of it, C has no abort source. **Locks (R2-2).** |
| 2. A writes prepared candidate | A: candidate (no schema slot, R2-5) | Uncommitted. A must be able to say NOT_COMMITTED after restart. |
| 3. B writes COMMITTED | B: claim and outcome | **Committed.** Lost ACK with B gone: IN_DOUBT (R2-3). A lost: promotion text blocks B (R2-4). |
| 4. A finalizes | A, B: committed | Either can publish. |
| 5. Relay accepts and fans out | Mirrors: claim and outcome | If A and B vanish, C can prove the claim from a mirror. **Round-1 hole closed.** |
| 6. C applies P+W | C: resolved | Replays are harmless. |
| 7. C acknowledges, ledger compacts | Claim record stays | Safe. |

### Other cases

| Case | Outcome |
| --- | --- |
| Origin is primary | P and W are promoted in one write after B commits. A crash before that leaves both pending; recovery uses B's record. |
| Origin is backup | B applies P and W in its commit write. If A then loses B's ACK, B's state is already correct; rolling A forward (R2-3) keeps them consistent. |
| Shared-only event | Same in-doubt window. No place to store its outcome (R2-5). |
| Key spend, then a new session without C | The door may merge as open while the outcome is dropped, so C's key is never deducted (R2-6). |
| Degraded, primary lost | Only A's disk is guaranteed. Stated honestly in §12. |
| Every durable copy lost | Unrecoverable, and the RFC says so. |

## Platform matrix

No new build or test evidence since round 1.

| Platform | Source and build evidence | Network evidence | Storage and lifecycle concerns | Confidence | Required proof |
| --- | --- | --- | --- | --- | --- |
| Windows x86_64 | 477696e not verified | None | Rename durability untested; SDL_net copy unchecked | Medium-low | CI compile; kill and power-loss save tests |
| Linux x86_64 | Owner built and smoke-tested 477696e | Existing Anchor sync smoke test (owner-reported) | No directory sync | Medium | Fault-injected save test |
| macOS Intel | Owner built and smoke-tested 477696e; deployment-target warnings | Existing Anchor sync smoke test (owner-reported) | `fsync` is not `F_FULLFSYNC` | Medium | Same, plus minimum-OS check |
| macOS Apple Silicon | Not verified | None | As Intel | Low | Compile and launch |
| iOS and iPadOS arm64 | ad4168a only | None on device | No game flush on backgrounding; sockets die on suspend; can trigger R2-3 | Low | Common commit; physical-device background, kill and reconnect |

## Complexity and dependencies

Relative sizes (S, M, L, XL).

| Subsystem | Size | Change since round 1 | Depends on |
| --- | --- | --- | --- |
| Save schema and write path | L | Grows: claims, pending records, ledger | TASK-004 Checkpoints 5 and 6, A9 |
| D-039 merge | L | Grows: claim and ledger rules | Claim catalogue, milestone list |
| Clocks and scene mapping | M | Same | Scene catalogue |
| Event protocol | L | Smaller: no tail or chunks | Save path |
| Anchor relay | M | Smaller | Hosting decision |
| Durable replica | M | Same | Save path |
| Failover and recovery | L–XL | Slightly clearer | All above |
| Gameplay hooks | XL | Same | Ownership masks |
| Platform integration | M–L | Same | One source commit |
| Testing and packaging | L | Simulator now specified | Five targets |

## Go/no-go gate and implementation sequence

**Go for a host-only simulator once these paper fixes are made** (R2-1 to R2-6):

1. How do duplicate claims merge?
2. Who can abort an event nobody else saw, and what happens to an unprovable record?
3. May the primary roll forward when the backup disappears mid-event?
4. Is a backup that is one committed event ahead promotable?
5. Where are prepared candidates and shared-only outcomes stored?
6. Do unresolved outcomes survive into the next ordinary session?

**No-go for game or relay code** until the simulator passes, A9 is approved or revised, the save writer exists, one source commit is chosen and hosting is decided.

| Stage | Work | Proves |
| --- | --- | --- |
| 0 | Fix the six items; pick one source commit; confirm CI | Inputs are coherent |
| 1 | Host-only simulator with the added cases | Protocol safety **and** that nothing stays stuck forever |
| 2 | Checkpoint 5 writer and 6 recovery | Save safety per platform |
| 3 | One small-key door and one chest, single player | Gameplay hooks are workable |
| 4 | Network rewrite; two players, fixed primary (development only) | End to end, including iOS resume |
| 5 | D-039 merge and claim coverage | Real campaign play |
| 6 | Backup and failover | D-070 |
| 7 | Clocks, age, more dungeons | Completeness |
| 8 | Shared boss, reviewed separately | D-020 |

Stages 2 and 3 can run alongside stage 1. Each still needs your authorization. Add a liveness rule to the simulator: every pending record must eventually resolve. The current twelve invariants check safety only.

## Owner decisions potentially affected

| Question | Decision | Player-visible change | Trade-off | My suggestion |
| --- | --- | --- | --- | --- |
| Duplicate claims: keep consumed, keep every claimant? | D-004, D-039 | Two players may each have had the same item from separate play | Allows one duplicate reward in place of a blocked campaign | Yes |
| May an unprovable pending record be abandoned? | D-034 | That one pickup is lost, or the key is not spent | Small possible loss in place of a permanent lock | Yes, with a visible notice |
| Primary commits alone when the backup drops mid-event? | D-070 | Status shows Reduced protection; no stall | One event may have a single copy | Yes; it matches D-070's degraded mode |
| Approve A9, after additions? | RFC-001 schema | None | New schema version and migration | Revise for R2-5 first |
| Rupees, ammo and refills stay critical? | D-034, D-031 | Lowering them risks losing them in a crash | Fewer writes and locks | Decide after stage 3 |
| Skip automatic failover in a first playable? | D-070 | Primary loss pauses shared play | Less work and risk | Yes, first version only |
| Relay hosting | D-008, D-011 | Someone may run a server | Self-hosting is free but fiddly | Self-hosted fork for development |
| "Zero loss" needs one surviving durable copy | D-034 | Wording only | Honest promise | Confirm |

## Limits of this review

Nothing was built or run, and no existing file was changed. Source facts marked "round 1" were not re-read; the branch heads they come from are unchanged. The simulator in §10 is specified but does not exist. I did not check the Windows SDL_net copy or CI history.
