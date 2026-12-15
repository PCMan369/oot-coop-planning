# D-071 — Independent feasibility and realism review packet

**Prepared:** 2026-12-14  
**Review status:** Packet prepared; independent Claude assessment has **not** yet been performed.  
**Authority:** D-071 is a confirmed owner requirement. This packet authorizes review only. It authorizes no source edits, protocol construction, builds, or implementation.

## 1. Assignment to the reviewer

Perform a skeptical, independent feasibility and practical-realism review of the complete Ocarina of Time co-op plan described below.

The intended product is a cooperative Ocarina of Time campaign built on Ship of Harkinian (SoH) and the existing Anchor/HarkinianPad work. All participants share one campaign WorldState, while each participant retains an independently owned PlayerState and local unsynchronized U/T data.

Do not simply summarize the plan or agree with its goals. Try to falsify it. Inspect the actual repositories and source paths at the named revisions, verify whether those revisions and dependency pins resolve, compare the proposed behavior with the current code, and identify where the architecture is incomplete, internally inconsistent, disproportionately complex, or likely to fail on a supported platform.

The main question is:

> Is this design realistically implementable, maintainable, and testable on the project's actual Shipwright, Anchor, HarkinianPad, libultraship, Torch, and platform/build constraints, while preserving the owner's confirmed gameplay and save guarantees?

### Required deliverable

Return a written report with:

1. **Executive verdict:** feasible as written; feasible with prerequisites/changes; or not realistically feasible without a significant redesign. State the reasons.
2. **Ranked findings:** classify each as:
   - **Blocker** — cannot safely proceed as designed, or a key premise is false.
   - **High risk** — may be implementable but carries major correctness, portability, recovery, or maintenance risk.
   - **Improvement** — a useful simplification or engineering improvement that preserves the intended behavior.
   - **Unresolved** — insufficient evidence to decide.
3. **Evidence for every material finding:** exact repository, branch/commit, file path, relevant function/type, and line range or source link. Distinguish directly verified facts from inference.
4. **Decision impact:** identify the exact owner decision(s) affected (D-###), what player-visible behavior would change, and the trade-off. Do not silently replace any confirmed decision.
5. **Implementation reality:** identify prerequisite work, likely scope by subsystem, dependency order, highest-risk milestones, and what should be prototyped or proven before broad implementation. Relative effort (small/medium/large/very large) is useful; do not invent precise time estimates.
6. **Cross-platform assessment:** evaluate Windows x86_64, Linux x86_64, macOS Intel/Apple Silicon, and iOS/iPadOS arm64 independently. Separate source parity from successful compilation, runtime, lifecycle, storage, and networking evidence.
7. **A proposed go/no-go gate:** enumerate the concrete design/source questions that must be resolved before the owner should authorize the first implementation task.

Do not make generic claims such as “distributed systems are hard” without tying them to a concrete failure path in this design. Be especially rigorous about crash windows, ambiguous acknowledgements, stale coordinators, persistent-save durability, and the distinction between a valid in-memory state and a durable replica.

## 2. Review boundaries

- **Read-only review.** Do not edit Shipwright, Anchor, HarkinianPad, libultraship, Torch, or the planning repository.
- Do not implement packets, persistence, state synchronization, UI, transport fixes, or test harnesses.
- Do not start full-game or platform builds. Review the existing build evidence and source/build configuration only.
- Do not change source pins or dependency pins. Verify them and report any problems.
- Do not treat a draft RFC, a suggested technical value, or this review packet as an owner decision.
- D-071 is advisory review, not implementation approval. The owner must consider the report and explicitly authorize any subsequent implementation task.
- If a confirmed owner decision seems infeasible or disproportionately risky, explain the evidence, realistic alternatives, exact player-visible differences, and trade-offs. Leave the decision to the owner.
- Preserve the key invariant: no participant's PlayerState, personal reward claims, inventory, or local U/T data is copied to another participant.

## 3. Repositories and source identities

The planning repository is the durable source of truth for decisions and scope:

- Planning repo: [PCMan369/oot-coop-planning](https://github.com/PCMan369/oot-coop-planning), branch main.
- Review checkpoint immediately before packet preparation: [ea741855c122fe16530417ec413401b3bf951a6d](https://github.com/PCMan369/oot-coop-planning/commit/ea741855c122fe16530417ec413401b3bf951a6d).

### Source repositories

| Component | Intended role | Audited / tested identity | Important caveat |
|---|---|---|---|
| [PCMan369/Shipwright](https://github.com/PCMan369/Shipwright) | Core game, WorldState/PlayerState, gameplay hooks, Anchor client and network code | Owner-tested desktop branch task-004-split-save, commit [477696e33992be6fd1ae50c1c72e47cd55c8d488](https://github.com/PCMan369/Shipwright/commit/477696e33992be6fd1ae50c1c72e47cd55c8d488) | This is the tested Checkpoint 4 desktop source. It is not evidence that co-op WorldState merge or the proposed new protocol is implemented. |
| [PCMan369/Shipwright](https://github.com/PCMan369/Shipwright) | Common source line used by the active HarkinianPad build branch | Branch recorded as anchor-ios-networking; recorded pin: ad4168a4e46be9419e51965c6b9ad7ad891310030 | **Pin-integrity issue requiring verification:** the recorded value is 41 hexadecimal characters, not a 40-character full Git SHA. The HarkinianPad sources.lock.json contains this same value. A GitHub commit lookup for the literal value returned “No commit found”. Do not silently correct it or assume which commit was intended; inspect the live branch and lockfile, identify the actual object, and report the resolution. |
| [PCMan369/harkinianpad](https://github.com/PCMan369/harkinianpad) | iOS/iPadOS wrapper, lifecycle, input/UI, build and packaging | Owner-confirmed active branch codemagic/anchor-ios-unsigned-ipa, commit [e0d0b63e59340627034c7ae11ae8e840a30bed34](https://github.com/PCMan369/harkinianpad/commit/e0d0b63e59340627034c7ae11ae8e840a30bed34) | This is the owner-designated IPA workflow branch. Workflow configuration is not, by itself, proof of a successful physical-device build/runtime test. |
| [chrissotraidis/libultraship](https://github.com/chrissotraidis/libultraship) | Shared engine/platform dependency, including SDL/iOS integration | HarkinianPad lockfile pin [3aef4880ed40ad6f5a080c78b41da2c957cd3cfd](https://github.com/chrissotraidis/libultraship/commit/3aef4880ed40ad6f5a080c78b41da2c957cd3cfd) | The fork carries UIKit/SDL window/scene fixes. Evaluate whether required behavior belongs here or in common Shipwright code. |
| [HarbourMasters/Torch](https://github.com/HarbourMasters/Torch) | HarkinianPad build dependency | Lockfile records 2ab12fe9660aec04e02ee89fe81baed304a1a1d6 | This recorded value is 38 hex characters (abbreviated rather than a full SHA). Verify it resolves uniquely and whether the build scripts intentionally support abbreviated commit IDs. |
| [garrettjoecox/anchor](https://github.com/garrettjoecox/anchor) | Generic Go relay for Anchor packets | Audited main commit [55971905898c5716d9e14896034b02d676eeda36](https://github.com/garrettjoecox/anchor/commit/55971905898c5716d9e14896034b02d676eeda36) | Relay state is volatile/in-memory. This is not a durable campaign database. |

These are recorded source identities, not a claim that all branch heads were re-verified at the moment the reviewer opens this packet. Re-check moving branch heads and lockfiles before basing conclusions on newer code. Keep the audited revisions separate from newer branch-head observations.

### Important source paths

At the owner-tested desktop Shipwright revision, inspect at least:

- soh/soh/Network/Network.cpp — SDL_net TCP send/receive and frame handling.
- soh/soh/Network/Anchor/Anchor.cpp — Anchor client lifecycle, queues, dispatch.
- soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp — current legacy whole-save synchronization.
- soh/soh/Network/Anchor/Packets/RequestTeamState.cpp — current team-state request/reply path.
- soh/src/code/z_scene.c, z_room.c, z_kankyo.c, z_play.c, z_parameter.c — scene/room/time behavior.
- soh/include/z64save.h, soh/src/code/z_sram.c, soh/src/code/z_ss_sram.c — save layout and load/write paths.
- Relevant pickup, door, boss, scene-flag and actor sources cited in RFC-001/RFC-002.

At the audited Anchor relay revision, inspect:

- client.go, team.go, room.go, server.go — client identity, room/team state, queueing, packet limits, heartbeat, expiry, and write behavior.

At the active HarkinianPad branch, inspect:

- sources.lock.json — exact Shipwright/libultraship/Torch references.
- codemagic.yaml, scripts/build-ios.sh, scripts/package-ios.sh, and the lifecycle/frame handling path.
- Verify which workflow actually packages an IPA; the symbol-check workflow and unsigned-IPA workflow have different purposes.

The detailed source audit and links are in [RFC-004 §2](RFC-004_SHARED_EVENTS_CHECKPOINTS.md#2-source-audit-and-current-anchor-limitations), [RFC-002](RFC-002_WORLDSTATE_MERGE.md), [REPO_MAP.md](REPO_MAP.md), and [BUILD_MATRIX.md](BUILD_MATRIX.md).

## 4. Confirmed product and architecture constraints

These are owner-approved requirements. They are not optional suggestions for the reviewer to discard.

### State ownership and session merge

- **D-001:** separate one campaign WorldState from each participant's PlayerState.
- Personal progression remains personal: health, rupees, ammo, inventory, equipment, keys, songs, personal reward claims, personal Skulltula totals, and similar player-owned data are never copied to teammates.
- Local U/T data is preserved locally and never synchronized unless explicitly reclassified by a reviewed future decision.
- **D-039:** at session start/recovery, collect compatible WorldState contributions from every eligible participating save and merge with field-specific progression rules. No participant's whole save or WorldState wins by host status, coordinator status, timestamp, or highest revision.
- A participant who declines is excluded and causes the merge to be recalculated for the remaining participants. Required unresolved conflicts block startup. Applying accepted results changes only WorldState, after preserving a recoverable previous WorldState; each participant retains their PlayerState/U/T.
- **D-060:** Anchor admin can break ties only for unresolved mutable WorldState fields; it is not overall campaign authority.
- **D-059:** provenance publisher/coordinator identity is not proof that one participant was the sole contributor.

### Save durability and authority

- **D-034:** critical claims and progression are durably validated and atomically saved before broadcast/reporting success; local WorldState + PlayerState effects of one logical critical action must be atomic. Acknowledged critical events have a zero-loss window under the defined durability model. Noncritical WorldState changes may batch for at most 30 seconds, with earlier flushes on scene exit, explicit save, app background, and clean shutdown. V1 uses full atomic snapshots plus a verified .prev, not a journal. Platform file and directory flush/sync semantics must be proven; re-parse/rename is not sufficient power-loss durability evidence.
- **D-070:** normal live operation uses one primary coordinator and one designated durable backup. Critical shared changes require both primary and backup durable writes plus a matching backup acknowledgement before official commit/broadcast. Other participant mirrors are asynchronous; there is no all-player write quorum.
- Backup loss: attempt a fully caught-up replacement. If none is eligible, continue in visibly degraded primary-only mode under D-034 rather than freezing solely because redundancy is absent.
- Primary loss: fence the old term. Promote only a replica proving exact relay-accepted sequence/digest continuity, no event gap, and durable flush through the accepted watermark. If no safe replica can be promoted, restore the best verifiable common checkpoint, salvage valid monotonic progression through D-039, or run full D-039 field-specific reconciliation if no common checkpoint exists. D-060 applies only to unresolved mutable W ties. Start a new session epoch and preserve PlayerState/U/T. Do not offer a whole-save selector.
- Anchor is a relay, not the durable database. Paid/always-on hosting and a paid build system are not intended requirements.
- **D-069:** one monotonically increasing session-wide sessionSequence orders accepted canonical shared-world changes within an epoch. Transient position/presence traffic is outside it.
- **D-071:** this independent feasibility review must be considered by the owner before any further co-op source change, protocol construction, build, or implementation task. It is advisory and cannot override owner decisions.

### Gameplay and platform constraints

- Vanilla co-op precedes Randomizer support.
- Shared campaign features include verified exploration, story/dungeon milestones, shared doors/mechanisms, shared boss encounter/defeat, campaign-wide age, and area-specific clocks/day/night state, with the exact field classifications and schemas bounded by RFC-001/RFC-002.
- Small keys are personally owned; pickup locations are globally consumed; opening a shared door spends the initiating player's key atomically with the shared door change.
- Dungeon maps, compasses, boss keys, songs, equipment and other individually claimable rewards remain personal.
- Skulltula mode is a single campaign choice; personal token counts remain personal.
- Common gameplay rules belong in Shipwright. HarkinianPad is the iOS/iPadOS wrapper/build layer. libultraship should remain a platform/engine dependency. Anchor is a session relay.
- Supported targets: Windows x86_64; CachyOS/Linux x86_64; macOS Intel x86_64; macOS Apple Silicon arm64; iOS arm64; iPadOS arm64. Linux ARM and consoles are not established targets.
- Keep a practical no-paid-services path. The family-facing desktop model is self-build from a guided script/source release, not a requirement to distribute prebuilt desktop executables.

See [DECISIONS.md](DECISIONS.md) for full binding language, especially D-001, D-004, D-011–D-034, D-039, D-053–D-071.

## 5. What exists versus what is only planned

### Existing split-save work and evidence

TASK-004 Checkpoint 4 Steps 1–7 were source-reviewed and accepted on Shipwright branch task-004-split-save at 477696e.... This includes the pure ownership codec/classifier/staging helpers, startup/load handling, unloadable-slot protections, per-slot format tracking and CMake inclusion of production codec sources.

The owner reports that this exact revision was built, linked, and launched on:

- CachyOS Linux x86_64 — transferred vanilla legacy save load, modification, save, full close/reopen/reload passed; creating a new save in a separate empty slot passed without damaging the old save.
- Intel macOS x86_64 — full configure/build/link and launch passed. Homebrew library deployment-target warnings showed dependencies built for newer macOS versions than the configured macOS 10.15 target; older macOS compatibility is not established.

The owner also reports a basic existing-Anchor synchronization smoke test between CachyOS and Intel macOS at the same revision. This is not a D-039 merge test or validation of the proposed coordinator/backup protocol. Exact host direction, number of players, synchronized event list, duration, reconnect scenarios and logs were not recorded.

Important limits:

- Split-save writer/Checkpoint 5 and D-039 session merge are not implemented/authorized.
- Existing UPDATE_TEAM_STATE is still legacy whole-save synchronization, not the proposed WorldState replica.
- Save copy/delete and Reset / Return to Spawn manual tests are not reported as completed.
- No owner-verified Windows, macOS Apple Silicon, physical iOS, or physical iPadOS runtime/network test is recorded.
- The physical iOS/iPadOS lifecycle, persistence, and Anchor reconnect gate remains open.
- No tagged compatible co-op release exists.

Full owner evidence and limitations: [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md), [BUILD_HISTORY.md](BUILD_HISTORY.md), [TEST_MATRIX.md](TEST_MATRIX.md), [BUILD_MATRIX.md](BUILD_MATRIX.md).

## 6. Current architecture proposals under review

The following are **draft technical proposals**, not approved wire protocol or implementation instructions. Assess whether they work, not just whether the prose is internally plausible.

### RFC-001 — save schema

RFC-001 was owner-approved under D-035 as the versioned split between WorldState, PlayerState, and preserved local U/T data, plus ownership-mask/migration rules. TASK-004 has not yet completed the game-integrated split writer. Its approved design does not imply the merge engine, runtime events, or Anchor protocol exist.

### RFC-002 — session-start merge and shared area clocks

Status: **Needs review**, not implementation approval.

- D-039 merge of all eligible participant WorldStates using field-specific semantics.
- D-063: one active clock per occupied logical area; no empty-area background clock.
- D-064: semantic shared dungeon/story milestone IDs separate from personal reward claims.
- D-065: complete scene/room-instance logical-area coverage is required; the current scene inventory is provisional. Grottos and other reused-scene instances make scene ID alone unsafe.
- D-066: ambiguous legacy dungeon completion/reward flags remain local; no blanket raw-flag union.
- D-067: bgsDayCount personal; totalDays not an area-clock input.
- D-068: app backgrounding retains area occupancy; unexpected transport loss retains occupancy only through a reconnect grace period; explicit area/session exit releases immediately. Return requires current-state resync, no wall-clock catch-up. Grace duration and expiry/reconnect race remain open.
- D-069: session-wide sequence.
- Foreground resync is proposed even when TCP survives; it requires a snapshot plus contiguous sequence catch-up, connection/session generation fences, stale-queue rejection, and resolution of pending event outcomes.
- Remaining schema/source work includes the exhaustive scene/room/alternate-header clock audit, stable areaId map, world.areaClocks schema and migration, day-counter mask/schema placement, the full semantic milestone list, source verification of additional mechanisms, and clock coalescing cadence.

Read [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md) and [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md).

### RFC-004 — canonical events, replicas, checkpoints, recovery

Status: **Draft**. It expands D-070 but is not a finalized wire-protocol spec.

Current proposals include:

- Initial coordinator: the participant who initiates and completes the final D-039 merge becomes initial primary, term 1, baseline sequence 0. This is a technical proposal awaiting owner review.
- Reuse the save's existing 128-bit player.playerId as opaque participantId; Anchor clientId remains transport-only. Reject duplicate live identity claims. Candidate backup order is ascending participantId; a healthy active backup is not preempted.
- Primary/backup identity and role are fenced with sessionEpoch, coordinatorTerm, connectionGeneration, and backupAssignmentGeneration.
- Semantic digest: proposed RFC 8785 JCS projection of canonical WorldState + SHA-256 with domain/version prefix. Full projection schema/vectors await RFC-001/RFC-002 closure; crypto provider audit is pending.
- Event IDs are stable across retry; primary assigns sessionSequence. Per-origin unresolved outcome records are pinned until origin receipt/finalization; one unresolved critical shared event per origin; recent cache proposal is 256 events or 120 seconds.
- Critical event categories: personal-only P-critical; shared W-critical; mixed W+P; W-batchable; and local/transient/U/T. Mixed events use an origin-local durable PREPARED record so the personal delta never leaves its owner device.
- Critical ACK proposal: 5-second soft/retry, 10-second query/retry, 15-second hard deadline. Game-thread role liveness: nonce PING every 10 seconds and role unavailable after 3 missed PONGs/30 seconds. TCP errors are immediate. Values are provisional and unmeasured.
- Bounded relay tail proposal: 512 events, 4 MiB encoded payload, 120 seconds per team; contiguous floor/digest, prefix eviction only, explicit gap/restart. Relay restart clears the tail.
- Snapshot proposal: 4 MiB canonical snapshot, 64 KiB raw chunks, four-chunk window, two concurrent transfers per team, max 512 KiB in-flight chunk payload/team, 30-second no-progress and 120-second absolute deadline. No v1 compression. These caps are unmeasured.
- Snapshot plus ordered live tail is staged and applied atomically only after payload digest, semantic digest, sequence continuity and completion watermark validate. BACKUP_READY requires durable write, read-back and exact identity verification; in-memory receipt is not enough.
- Proposed UI distinguishes Protected, Reduced protection, Restoring protection, Switching coordinator, Recovering shared world, and unresolved/failed per-action save outcomes.
- Fallback uses exact common two-device checkpoint where available; otherwise D-039 all-participant field-specific merge and D-060 only for mutable W ties. Never select one whole save.

Read [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md), especially §§2–3, 4–8, 10–11.

### Other relevant RFCs

- [FEATURE_RFCS.md](FEATURE_RFCS.md) — feature index, including RFC-009 shared clock/time-travel work.
- RFC-006 is a future shared boss encounter design; boss health/phase persistence remains unsettled.
- [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md) — narrative session and ownership model.

## 7. Known source constraints and current evidence to challenge

The source audit at the cited revisions found:

1. Shipwright currently serializes the legacy gSaveContext for UPDATE_TEAM_STATE; this includes both player and world-like data. Its selective field preservation is not the approved split WorldState model.
2. The Anchor client sends JSON over SDL_net TCP. Network::SendDataToRemote() calls SDLNet_TCP_Send() once and ignores the returned byte count. The proposed chunk protocol cannot safely assume a complete frame was sent until partial writes are correctly handled and tested.
3. Receive reads in 512-byte chunks and accumulates a null-terminated JSON frame; this does not solve outgoing partial writes.
4. Incoming Anchor JSON is queued for game-thread packet handling. Current connection/handshake preparation has network-thread access to live game data concerns that require review.
5. The relay holds room/team/client maps, Team.state, and event queues in process memory. UPDATE_TEAM_STATE replaces the cached state and clears the team queue. Relay restart/room expiry destroys this state; it is not a durable log.
6. The relay's team event queue is capped at 512 and drops oldest entries on overflow. Per-client outgoing queue is 256; queue overflow can disconnect. Inbound packet maximum is 8 MiB.
7. Current server heartbeat is an outbound 30-second HEARTBEAT, not a nonce challenge requiring game-thread PONG. Room inactivity cleanup is five minutes and is garbage collection, not coordinator detection.
8. Current protocol does not implement the proposed sessionEpoch, sessionSequence, coordinatorTerm, backup durability ACK, event outcome pinning, or snapshot/tail barrier. Existing Anchor admin UI is not server-side authorization for canonical event writes.
9. HarkinianPad background handling pauses audio/frames and resumes on foreground. A surviving TCP socket does not currently imply a fresh shared-world resync. Simulator lifecycle evidence exists, but no physical iOS/iPadOS Anchor multiplayer/reconnect test is recorded.
10. The prior audit reported six core Anchor/network files byte-identical between the iOS-pinned Shipwright source line and tested desktop revision. Recheck this after resolving the malformed Shipwright pin described in §3.

These are not necessarily fatal, but they mean the current Anchor implementation is a transport starting point, not an implementation of the proposed consistency/durability protocol. Verify all ten points against the live code and record any changed facts.

## 8. Explicit design tensions and questions to investigate

Do not assume the following questions have correct answers merely because the current RFC has a proposal.

### A. Durability guarantee under degraded mode

D-070 explicitly allows primary-only degraded mode under D-034 if no backup is eligible. If the primary device is then permanently lost, there may be no second durable copy of critical events committed during that interval. Clarify precisely what “zero-loss acknowledged critical event” means in degraded mode: process crash/power loss with the primary storage surviving, or also loss/destruction of the primary device. D-070's fallback may only recover a prior common checkpoint. Identify whether this is a genuine decision tension, an understood and acceptable degradation, or a needed owner clarification. Do not silently promise two-device durability while degraded.

### B. Multi-device mixed-event transaction

Challenge every crash point in the origin-local PREPARED + primary/backup shared transaction, especially:
- origin is primary;
- origin is backup;
- origin is a third participant;
- origin PREPARED reaches primary but its receipt is lost;
- primary/backup commit, but relay publication is lost;
- origin finalizes local PlayerState but finalization ACK is lost;
- primary/backup fail at different points;
- recovery finds PREPARED without provable shared outcome.

Does this correctly preserve D-034 atomicity without copying personal data or introducing a hidden all-player quorum? Is any record missing from durable storage or outcome recovery?

### C. Relay as authority/fencing control plane

Can the current Go relay safely enforce sender identity, epoch/term, backup assignment generation, event ID idempotency, sequence/digest chain, and atomic update/fan-out under concurrent connections? What locking/data structures or race windows are missing? What happens if the relay process restarts in every point of a critical transaction? Can it safely recover live control state without a durable database, or must that always terminate the epoch and invoke D-039?

Assess whether the server has an adequate notion of participant authentication. The existing playerId is an identity label, not cryptographic proof. Determine what threat model is realistic for the intended trusted family/friend sessions and what must still be enforced server-side.

### D. TCP transport, queues, and flow control

Assess partial frame writes, complete-frame boundaries, send queue age, priority between control/critical/liveness and large snapshot transfers, socket failure, receive framing, reconnect generation fencing, backpressure, and relay queue overflow. Is the proposed four-chunk window adequate? Can snapshot chunks starve urgent PING/PONG or critical ACKs? What concrete send-all design is compatible with current SDL_net versions/platforms?

### E. Two durable local copies and real storage semantics

For primary and backup, assess atomic full-snapshot replacement, .prev retention, file-data flush, directory-entry flush, close/error handling, read-back verification, torn writes, disk full, permission errors, app termination, OS suspension, device reboot, and storage wear/performance. Which Windows, Linux, macOS, iOS/iPadOS APIs and guarantees apply? Is the same semantic guarantee realistically implementable on all targets? What are the iOS background/foreground constraints?

The D-070 backup must have the exact relay-accepted state, not just a recent save or PONG. Review whether the current proposal proves that property.

### F. Checkpoint rollback and D-039 merge semantics

Review exact two-device checkpoint identity, mutable-state rollback, monotonic progression salvage, field-level merge, unresolved conflict flow, and per-participant confirmation. Can a common checkpoint be selected safely after one or more participants have stale/divergent local mirrors? Can D-039 introduce valid progress newer than the selected mutable baseline without reviving invalid mutable state? Identify fields or categories where “monotonic” is not actually safe.

### G. Shared-area clocks and scene identity

The 101-entry retail scene list and 93 provisional scene-level buckets are not a completed area map. Reused scenes (notably Grottos) require instance/room connectivity. Room headers and all reachable alternate headers/time settings need auditing; scene command order, room command resets, Sun's Song state, actual SoH night-rate behavior, and per-room layer changes can affect effective clock behavior. Assess the actual scope of the remaining audit and whether per-area clock state is maintainable.

### H. Schema, digest, and compatibility

Review JCS compliance, numeric restrictions, UTF-16 property ordering, Unicode/duplicate-key validation, SHA provider availability, digest domain separation, semantic projection completeness, compatibility fingerprints, schema/mask upgrades, and golden vectors across all platforms. Is the proposed JCS + SHA-256 approach supportable by the already-pinned common dependencies without expensive new dependencies? What should the digest include/exclude?

### I. Resource bounds and session size

A four-player scenario is a required test, not a confirmed maximum roster. Per-team tail/outcome/transfer limits exist only as provisional numbers. Until maximum roster and hard aggregate memory budget are known, total memory is not bounded by the current per-team/per-origin caps. Assess the snapshot cap (4 MiB), chunk window, tail cap, outcome retention, and two-transfer concurrency using realistic WorldState sizes and slow/disconnected clients. Recommend measurable acceptance limits.

### J. Gameplay completeness and hidden implementation costs

Look beyond the save/network core. What will be required for shared pickups, individual reward claims, shared doors/mechanisms, partial dungeon milestones, shared boss actors/health/phases, Epona, time-travel/age transitions, local UI/status, and reconnect? Which features are specified enough to implement, and which depend on unreviewed RFCs or source catalogs? Is vanilla scope still realistically bounded?

### K. Testing and project execution

The current automated test corpus/proposals do not prove the full product. Review how to test deterministically:
- crash/power-loss at every save/transaction stage;
- duplicate, reorder, delay, drop, and stale messages;
- simultaneous event origins and contested rewards;
- primary/backup/relay process failures;
- relay restart, tail overflow, and snapshot transfer cancellation;
- app suspension/foreground and transport handoff on physical iOS/iPadOS;
- cross-platform byte-identical digest fixtures;
- mixed-platform 2–4 player sessions (while maximum roster remains undecided);
- save migration/recovery while preserving every P/U/T field.

Recommend the cheapest credible path to falsify the highest-risk assumptions before committing to a broad implementation.

## 9. Suggested report format

Use this structure so the owner can act on the review:

### Executive verdict
One paragraph, with confidence and the top 2–4 reasons.

### Ranked findings
| Rank | Category | Finding | Evidence (repo/ref/path) | Affected decision/design | Recommendation |
|---|---|---|---|---|---|

### Crash-consistency / event-state analysis
Give at least one table or numbered state trace for critical W-only and mixed W+P events. Show exactly what is durable at each crash point and what each participant can safely display/apply after restart.

### Platform matrix
| Platform | Source/build evidence | Runtime/network evidence | Storage/lifecycle concerns | Confidence | Required proof |
|---|---|---|---|---|---|

### Complexity and dependency assessment
Group by: save schema/write path; D-039 merge; clock/scene mapping; event protocol; Anchor relay; durable replica; failover/recovery; gameplay hooks; platform integration; testing/packaging.

### Required pre-implementation decisions/proofs
List only items that actually block the first safe implementation task, separate from details that can remain open until later milestones.

### Recommended staged implementation plan
Order the minimal proof-of-feasibility tasks before the main system. Do not write code or change the planned owner decision boundary.

### Owner decisions potentially affected
For every suggested change, cite D-###, explain what visible behavior changes, and state trade-offs. Leave approval to the owner.

## 10. Source and planning references

Start with these planning documents:

- [CURRENT_TASK.md](CURRENT_TASK.md) — live implementation boundary, exact current status, and next action.
- [AI_HANDOFF.md](AI_HANDOFF.md) — owner-decision protection, scope, and mandatory review rule.
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) — concise architecture and platform briefing.
- [DECISIONS.md](DECISIONS.md) — binding owner requirements, especially D-001, D-034, D-039, D-059–D-071.
- [RFC-001_SAVE_SCHEMA.md](RFC-001_SAVE_SCHEMA.md) — owner-approved save schema/ownership design.
- [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md) — D-039 merge and world/area semantics; Needs review.
- [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md) — source-backed but incomplete scene/room/clock catalog.
- [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md) — Draft event replication, durability, failover, bounds, and recovery design.
- [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md) — end-to-end session model.
- [BUILD_MATRIX.md](BUILD_MATRIX.md), [BUILD_HISTORY.md](BUILD_HISTORY.md), [TEST_MATRIX.md](TEST_MATRIX.md) — target constraints and actual evidence.
- [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) — exact owner build and runtime results.
- [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) and [FEATURE_RFCS.md](FEATURE_RFCS.md) — unresolved technical work and other feature boundaries.
- [REPO_MAP.md](REPO_MAP.md) — repository roles and source audit overview.

Relevant GitHub source repositories are listed in §3. Use the exact source paths and refs above, then independently verify current branch heads/lockfiles. The malformed/abbreviated pin issue in §3 is itself a finding to resolve, not a value to paper over.

## 11. Stop condition

The task is to deliver the report only. After the report is complete:

1. Do not begin implementation, protocol construction, or builds.
2. Present the report to the owner with a short summary of blockers/high risks.
3. Identify each recommendation that would alter an owner-confirmed requirement and ask for the owner's decision.
4. Wait for explicit owner authorization before starting any co-op implementation task.

**This is the D-071 gate. Passing the review does not authorize implementation.**


## Post-review source-pin erratum — 2026-12-14

The source-pin concern in the original review packet was incorrect. HarkinianPad's `sources.lock.json` at `e0d0b63e59340627034c7ae11ae8e840a30bed34` contains the valid 40-character Shipwright commit `ad4168a4e46be941e51965c6b9ad7ad891310030`, and GitHub resolves that commit. The malformed 41-character value appeared in planning-document text, not in the lockfile. Claude's feasibility report correctly identified this. The active RFC-002 and RFC-004 references have been corrected; this note preserves the original packet history while marking the pin finding as resolved.
