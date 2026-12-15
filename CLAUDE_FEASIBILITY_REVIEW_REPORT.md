# OoT co-op feasibility review (D-071)

Independent review by Claude for D-071, December 14, 2026. Advisory only; no owner decision is changed.

## Executive verdict

**Feasible only with prerequisites and changes. Not feasible as written.** The co-op goal is achievable on Ship of Harkinian, but the current event and failover design should not be implemented in its present form.

Confidence: **high** on the source facts below, **medium** on the effort and design judgements. Nothing was built or run.

The main reasons:

1. **The design needs relay behavior that nobody is planned to host.** The default is the public `anchor.hm64.org`, and the relay has no epochs, acknowledgements or sender authentication.
2. **The save foundation does not exist yet.** There is no split-save writer, split saves cannot be saved at all, and the pinned iOS source contains none of the save work.
3. **The protocol has a correctness hole.** A crash can leave a key or unique pickup consumed for everyone while nobody owns it.
4. **The protocol is much heavier than the problem.** Shared state is about 3.5–6 KB, yet the design adds chunked transfer, event tails and up to seven full-file writes per mixed event.

The RFCs already label much of this as draft. The findings are about what must change before it is approved.

**How to read this:** *Verified* means read in source or computed. *Inference* means my reasoning from the design or code, not yet demonstrated.

## Ranked findings

Paths are in [PCMan369/Shipwright at 477696e](https://github.com/PCMan369/Shipwright/tree/477696e33992be6fd1ae50c1c72e47cd55c8d488) (SoH), [garrettjoecox/anchor at 5597190](https://github.com/garrettjoecox/anchor/tree/55971905898c5716d9e14896034b02d676eeda36) (relay) or the planning repo at 2c9416c.

| # | Class | Finding | Evidence | Decision | Recommendation |
| --- | --- | --- | --- | --- | --- |
| 1 | Blocker | No plan for who runs a modified relay. D-070 fencing cannot work on today's relay. Traffic is plain, unauthenticated TCP. | Verified: [Anchor.cpp L16–21](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/Anchor.cpp#L16-L21); [client.go L58–175](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go#L58-L175). No hosting text in the plan. | D-008, D-011, D-070 | Decide: own fork on a player's machine, upstream changes, or an MVP that needs no relay changes. |
| 2 | Blocker (design) | A consumed key or unique pickup can be orphaned: shared mirrors keep the "consumed" bit while the owner's prepared change is discarded or stays unresolved, if the owner missed the commit notice and both replicas are unavailable. | Inference from RFC-004 §5.1.2 and §8.3 step 4. Mirrors carry no event identity. | D-004, D-034, D-039 | Store claimant participant ID and event ID with each claim in WorldState, so the owner can always recover it. |
| 3 | Blocker (prerequisite) | No durable split-save writer. Split slots refuse writes. Saves are asynchronous with no success result. No directory sync, `F_FULLFSYNC` or `.prev`. | Verified: [SaveManager.cpp L72–115](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/SaveManager.cpp#L72-L115), [L1438–1450](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/SaveManager.cpp#L1438-L1450), [L1502–1532](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/SaveManager.cpp#L1502-L1532) | D-010, D-034 | Finish TASK-004 Checkpoints 5 and 6, plus a write call that reports durable success. |
| 4 | Blocker (prerequisite) | The iOS pin (ad4168) lacks all TASK-004 code. Its build would not understand a split save, and its version string differs from desktop, so clients filter each other's packets. | Verified: [sources.lock.json](https://github.com/PCMan369/harkinianpad/blob/e0d0b63e59340627034c7ae11ae8e840a30bed34/sources.lock.json); RFC-001 §4; [Anchor.cpp L96–103](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/Anchor.cpp#L96-L103) | D-006, D-007 | Move all platforms to one source commit before any cross-platform session. |
| 5 | High | Gameplay is synchronous. Keys, chest flags and items change inside actor code, so "do not apply until committed" means intercepting every grant and spend path. | Verified: [z\_door\_shutter.c L392–398](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_Door_Shutter/z_door_shutter.c#L392-L398), [z\_en\_box.c L444–452](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/overlays/actors/ovl_En_Box/z_en_box.c#L444-L452). Cost is inference. | D-034, D-070 | Prototype one key door and one chest first. Consider apply locally, mark pending, announce when durable. That changes D-034 wording: owner call. |
| 6 | High | One sequencer, one unresolved critical event and 5/10/15 s timeouts mean a backgrounded backup can stall every pickup. | RFC-004 §5, §5.5. Inference. | D-069, D-070 | Demote a backgrounded backup at once. Allow independent claims in parallel. |
| 7 | High | Up to seven full-file durable writes per mixed event, including unique rupees. The owner already noticed slightly slower saves (not measured). | RFC-004 §5.1; TASK-004 owner verification | D-034 | One origin record, one primary write, one backup write. Narrow the "critical" list. |
| 8 | High | Checkpoint selection takes the highest sequence, but sequence restarts each session and sessions have no order. An old long session can beat a newer one. | RFC-004 §4.1, §8.3 step 3. Inference. | D-059, D-070 | Order checkpoints by a monotonic campaign generation, then sequence. |
| 9 | High | The commit point is ambiguous. There is no stated rule for a promoted backup holding only a prepared record. | RFC-004 §5.1 steps 3–6, §7.1 step 4 | D-070 | Define one commit point: the backup's durable apply. |
| 10 | High | Networking is unsafe to build on: busy loop with no sleep, game state read on the network thread, sends dropped while disconnected, stale queue after reconnect, unbounded queues, send errors ignored. | Verified: [Network.cpp L46–110](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Network.cpp#L46-L110), [Anchor.cpp L30–81](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/Anchor.cpp#L30-L81) | D-006 | Rewrite this layer first. The busy loop is a battery and heat risk on iOS. |
| 11 | High | The shared boss has no base to build on. Only player avatars are synced, and the only boss hook is final Ganon. | Verified: [HookHandlers.cpp L106–175](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/HookHandlers.cpp#L106-L175) | D-020 | Treat it as its own later project with its own feasibility proof. |
| 12 | High | Today's sync overwrites personal data: team state replaces inventory, health and magic. It cannot coexist with the ownership split. | Verified: [UpdateTeamState.cpp L121–315](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp#L121-L315) | D-001, D-024 | Put co-op in a separate mode with the legacy packets disabled. |
| 13 | Improvement | Send the whole WorldState with a generation number instead of an event tail, gap handling and 64 KiB chunks. | Measured: compact `world` section is 3,520–3,524 B in real fixtures, 5,781 B in the synthetic maximum (before clocks and milestones). | RFC-004 §3.3, §8.5 | Adopt. It removes most relay memory and catch-up logic. |
| 14 | Improvement | Full RFC 8785 is unnecessary for integer-only data. | The two RFC-004 digest vectors recompute correctly. The existing codec already matches Python and C++ byte for byte per project tests (not rerun). | D-059 | Specify a restricted canonical form and reuse it. |
| 15 | Improvement | Plan documents have drifted. The test matrix still tests the superseded D-002 model and one campaign clock. | TEST\_MATRIX WPS-03/05/07, TIME-01/02 | D-039, D-053 | Update before using it as acceptance criteria. |
| 16 | Improvement | Use the existing CI for compile checks on every push. | [generate-builds.yml](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/.github/workflows/generate-builds.yml). Whether it runs on the fork is unverified. | D-008 | Confirm it is enabled and within free limits. |
| 17 | Unresolved | In degraded mode, "zero loss" covers only the primary's device. | D-070 text, RFC-004 §7.4 | D-034, D-070 | Owner confirms the player-facing promise. |
| 18 | Unresolved | Which flags never go backwards. The game has flag-unset hooks, so merging by OR can bring back cleared state. | [HookHandlers.cpp L106–175](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/soh/Network/Anchor/HookHandlers.cpp#L106-L175) | D-039, D-057 | Audit every W field and build the milestone catalogue. |
| 19 | Unresolved | Area rate aggregation, reconnect grace period and maximum player count. | RFC-002 catalogue; RFC-004 §11 | D-053, D-068 | Fix a player limit (I suggest four) early. |
| 20 | Unresolved | Participant ID lives in the save file, so a copied save makes two players with one identity. | RFC-004 §4.2. Inference. | D-070 | Detect duplicates at join and refuse. |

## Source verification

Several statements in the packet and RFCs are wrong. The lockfile itself is correct.

| Claim | Result |
| --- | --- |
| iOS pin is `ad4168a4e46be9419e51965c6b9ad7ad891310030` | **False.** That string has 41 characters and does not resolve. The real commit is `ad4168a4e46be941e51965c6b9ad7ad891310030`. |
| HarkinianPad's lockfile contains the same value | **False.** It holds the correct 40-character value. The typo is only in CURRENT\_TASK, RFC-002 catalogue, RFC-004, CONVERSATION\_LOG and the packet. RFC-004's "rechecked against live heads" claim and its links built on it are unreliable. |
| Torch pin is truncated (38 characters) | **False.** `2ab12fe9660aec04e02ee89fe81baed304a1a1d6` is complete and resolves. |
| libultraship pin `3aef4880…` | Confirmed, and matches the submodule in both Shipwright commits. |
| Network code is the same at ad4168 and 477696e | Confirmed: no difference under `soh/soh/Network`. Save code differs (16 commits, 21 files). |
| Partial TCP writes must be fixed | **Mostly false.** `SDLNet_TCP_Send` already loops until sent or error in SDL\_net 2.2.0 (iOS pin) and 2.4.0. The real problems are the ignored result, blocking sends with no timeout and no queue limit. Windows copy not checked. |
| Relay has no epoch, term, sequence, digest or acknowledgement | Confirmed. |
| Relay trusts the client-supplied identity and lets any client push room or team state | Confirmed: [client.go L136–162](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go#L136-L162). |
| Team queue drops the oldest entry at 512 | Confirmed: [team.go L10–42](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/team.go#L10-L42). Broadcast also has no team lock, so recipients can see different orders. |
| Scene rooms can stop or set clock speed | Confirmed for `Scene_CommandTimeSettings` in `z_scene.c`. |
| Retail scene table has 101 entries | Confirmed (0x00–0x64, plus 9 debug). |
| RFC-004 digest test vectors | Recomputed, both match. |
| iOS build applies a patch stack | No. Patch replay is retired; the build verifies maintained source commits. The files in `patches/` are leftovers for old fixtures. |

## Crash-consistency and event-state analysis

Most crash points recover cleanly on paper. The weak ones are loss of the replicas after commit, the in-doubt window between backup and primary, and degraded mode. This is a paper trace of the RFCs; none of it exists in code. P is PlayerState, W is WorldState.

### Mixed W+P event, origin is a third player

Example: player C opens a locked door with a key, A is primary, B is backup.

| Crash after | Durable state | What can be shown or applied |
| --- | --- | --- |
| 0. Nothing written | Old state everywhere | Nothing happened. But the vanilla actor has already changed memory unless intercepted (finding 5). |
| 1. C writes PREPARED | C: private delta | C keeps the key and the door is closed. C must query after restart. |
| 2. A writes pending | C: prepared. A: candidate W | Not committed. A must not expose the candidate, including through its own next save. |
| 3. B writes pending | All three hold pending | **In doubt.** If A dies, the RFC gives B no rule. Nothing was published, so abort is safe if stated. |
| 4. A writes commit intent | A: intent. B: pending | **In doubt.** A and B can disagree after failover unless A's intent is explicitly void. |
| 5. B writes committed | B: committed | B treats it as committed; A has no certificate yet. §7.1 and §5.1.2 need one agreed definition. |
| 6. A finalizes | A, B: committed | Safe. A or B can publish. |
| 7. Relay publishes | Mirrors hold the W bit, no event ID | **Orphan risk:** if C missed the commit notice, A and B are then unavailable and the relay forgot, C cannot prove the outcome. The door stays open and C's key is never deducted. For a key pickup, the location is consumed and the key is lost. |
| 8. C applies P+W | C: resolved | Safe. Replays are idempotent. |

### Other cases

| Case | Outcome |
| --- | --- |
| Origin is primary | One save holds both sides. Safe if the pending candidate is never written into the visible save before B's acknowledgement. |
| Origin is backup | B applies its own P together with the committed W. If B dies before its acknowledgement arrives, A times out into degraded mode while B's disk may say committed. D-039 then has to treat it as progress. |
| W-only event | Steps 2–7 without step 1. Same in-doubt window, no personal loss. |
| Degraded mode, primary dies | Only A's disk is guaranteed. Mirrors may hold the event or not. |
| Whole group loses the relay | All tails and fencing state vanish; D-039 re-merge. Mutable fields may roll back to a checkpoint while PlayerState does not. |

### Fix that keeps the owner decisions

Record `{participantId, eventId}` with each shared claim in WorldState, and make the backup's durable apply the single commit point. Any surviving copy of the world then proves the outcome, so the owner can redo the personal change exactly once. This needs a save schema and ownership-mask amendment, but no player-visible change.

## Platform matrix

No platform has any co-op runtime evidence, because no co-op code exists. The only network report is the owner's basic test of the existing Anchor sync between CachyOS and an Intel Mac (CURRENT_TASK.md; scenarios not recorded). Build reports below are the owner's, not mine.

| Platform | Source and build evidence | Network evidence | Storage and lifecycle concerns | Confidence | Required proof |
| --- | --- | --- | --- | --- | --- |
| Windows x86\_64 | 477696e not verified | None | `_commit` then rename; rename durability and file-in-use behavior untested. SDL\_net version unchecked. | Medium-low | CI compile; forced-kill and power-loss save test |
| Linux x86\_64 | Owner built and smoke-tested 477696e (CachyOS) | Existing Anchor sync smoke test (owner-reported) | No directory sync after rename | Medium | Fault-injected save test; Anchor session |
| macOS Intel | Owner built and smoke-tested 477696e; 10.15 deployment-target warnings | Existing Anchor sync smoke test (owner-reported) | `fsync` is not `F_FULLFSYNC` | Medium | Same, plus minimum-OS check |
| macOS Apple Silicon | Not verified | None | As Intel | Low | CI or owner compile and launch |
| iOS and iPadOS arm64 | Pin ad4168 only, without TASK-004 | None recorded on device | Backgrounding pauses audio and frames and saves only configuration, not the game. D-034 needs a flush there. Sockets die on suspend. Local-network permission string exists. | Low | Compile the common commit; physical-device background, kill and reconnect matrix |

iOS lifecycle evidence: libultraship 3aef4880, `src/fast/backends/gfx_sdl2.cpp` L712–771. It stops frames by returning not-ready while backgrounded, so queued packets would not be processed until resume (inference).

## Complexity and dependencies

The largest and least-understood work is in gameplay hooks, not networking. Sizes are relative (S, M, L, XL).

| Subsystem | Size | Depends on | Main risk |
| --- | --- | --- | --- |
| Save schema and write path | L | TASK-004 Checkpoints 5 and 6 | Corrupting real saves; per-platform durability |
| D-039 merge | L | Field-by-field audit, milestone catalogue | Wrong merge rules silently undo or grant progress |
| Clocks and scene mapping | M | Scene catalogue, occupancy rules | Room-level speed conflicts, suspend behavior |
| Event protocol | XL as drafted, M–L simplified | Save path | Crash windows |
| Anchor relay | L | Hosting decision | New server to maintain; no authentication |
| Durable replica | M | Save path, protocol | Write latency and stalls |
| Failover and recovery | XL as drafted | All of the above | Hardest to test; rarest to run |
| Gameplay hooks | XL | Ownership masks | Every grant and spend path; bosses extra |
| Platform integration | M–L | One source commit | iOS lifecycle |
| Testing and packaging | L | Protocol simulator, CI | Five targets, one tester |

## Go/no-go gate and implementation sequence

**No-go for co-op networking until these five are answered.**

1. Who runs the relay, and may we change it?
2. How is a consumed claim tied to its owner (finding 2)?
3. What is the single commit point, and what does a promoted backup do with a prepared event?
4. Can one key door and one chest be delayed or safely redone without breaking the game?
5. Which single source commit will all platforms build?

These can wait: timeout values, UI wording, tail limits, clock cadence, boss design, Randomizer.

Save work (TASK-004 Checkpoint 5) is not blocked by questions 1–4, apart from reserving space for claim records. It still needs your authorization.

### Stages

Each stage ends with a pass/fail result before the next starts.

| Stage | Work | Proves |
| --- | --- | --- |
| 0 | Fix the pin typos, pick one commit, confirm CI compiles all desktop targets, compile iOS | Source parity |
| 1 | Host-only simulator of the simplified protocol with crashes injected at every write | Findings 2, 8 and 9 are closed before game code |
| 2 | Checkpoint 5 writer and 6 recovery, with a durable-success result; kill tests per platform | Save safety |
| 3 | Spike on one small-key door and one chest, single player | Finding 5: the largest unknown |
| 4 | Network layer rewrite, then a two-player session with a fixed primary, whole-WorldState replication, two or three flag types | End-to-end path, iOS background and reconnect |
| 5 | D-039 session-start merge, expanded claim coverage | Real campaign play |
| 6 | Backup replica and failover per D-070 | Redundancy |
| 7 | Area clocks, age transitions, more dungeons | Feature completeness |
| 8 | Shared boss, as a separately reviewed project | D-020 |

Stages 4 and 5 are a development order, not a reduced release. Shipping without failover would change D-070 and needs your approval.

## Owner decisions potentially affected

None of these has been changed. Each needs your explicit answer.

| Question | Decision | Player-visible change | Trade-off | My suggestion |
| --- | --- | --- | --- | --- |
| Store claimant and event ID with shared claims? | D-034, D-035 (save schema) | None | Schema and mask amendment | Yes |
| Who hosts the relay? | D-008, D-011, D-070 | Someone may need to run a server and forward a port | Self-host is free but fiddly; upstreaming depends on others | Self-hosted fork for development |
| Apply pickups immediately as pending, announce when durable? | D-034 | No delay on pickups; a crash could undo something already seen | Far less gameplay interception, weaker than today's wording | Decide after the stage 3 spike |
| Narrow which pickups count as critical? | D-034 | Unique rupees could be lost in a crash | Fewer writes and stalls | Keep keys, items and milestones; batch rupees |
| Ship a first version without automatic failover? | D-070 | If the primary drops, shared play pauses and the session is re-merged | Much less work and risk | Yes for the first playable only |
| Confirm "zero loss" means primary only when no backup exists? | D-034, D-070 | Wording of the protection status | Honest promise | Yes |
| Defer the shared boss past the first playable? | D-020 | Bosses are not shared at first | Removes an XL item from the critical path | Yes |

## Limits of this review

Nothing was built or run, and no code or existing file was changed; this report is the only file added. I did not check: the Windows SDL\_net copy, CI run history on the fork, the save system audit or TASK-004 plan documents, or codec test results.
