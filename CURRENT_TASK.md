# Current Task and Handoff State

> **Authority:** This is the authoritative live-task and checkpoint-status index: current task, active scope, branch/revision references, next action, and recorded verification status. It is not the authority for owner policy or design decisions; consult DECISIONS.md for those. If this file is missing or stale, use START_HERE.md's recovery path and verify live repository state before acting.

## Latest checkpoint — TASK-004 C5 host tests and syntax compilation passed (2026-12-17)

- **Accepted baseline:** Checkpoint 4 remains accepted at Shipwright `task-004-split-save` @ `477696e33992be6fd1ae50c1c72e47cd55c8d488`. C5 was explicitly authorized on 2026-12-15 and remains WIP, not accepted.
- **Current source:** Shipwright `task-004-split-save` is 15 commits ahead of the accepted baseline, current tip `5b0a22de81e371cf2ef9360b3bec83679dacf656`. No PR or merge exists.
- **Owner-run CachyOS tests (2026-12-17):** standalone CMake host build and CTest passed **4/4** at `63388ae9ebfad9a675e8691e772124c80cd6a794`: codec golden, slot golden, save-write gate, and atomic-save-file tests. Total 16.14 seconds.
- **Source-review fix:** commit `a3f3f7f` moves invalid-load status publication into `PrepareLoad()` under `saveMtx`, closing a gap where a queued writer could observe stale `SAVE_LOAD_OK`; comments were clarified in `eee6f0f` and `a5bc9ce`.
- **Owner-run syntax compilation (2026-12-17):** at exact source tip `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, GCC 16.2.1 passed **28/28** selected translation units using the generated Shipwright compile commands. This includes `SaveManager.cpp`, `AtomicSaveFile.cpp`, all C/C++ units directly including `SaveManager.h`, and verifies the current load-refusal locking fix. No object generation or linking was performed; see BH-004 in `BUILD_HISTORY.md`.
- **Plan revision 5:** refreshed [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) to record Checkpoint 4 Steps 1–7 acceptance, the correct implementation base, D-039 schema boundaries, an atomic save-request admission barrier, and NOT_COMMITTED / COMMITTED / INDETERMINATE commit outcomes.
- **Runtime gate:** Checkpoint 5 is owner-authorized and may be implemented/tested within its approved host-only scope. Ordinary split-save writes remain disabled in normal runtime until Checkpoint 6 has separately been authorized, completed and accepted. Migration remains developer-only and default OFF under D-036.
- **Checkpoint 6 additions:** `.prev`/`.pre-split.bak` recovery validation, platform-specific file and directory sync evidence, failure-after-replacement handling, and copy/erase concurrency and sidecar tests are explicit acceptance requirements.
- **D-039 boundary:** the accepted mapper still carries the historical scalar clock schema; area clocks, A9 claim identities, and operational replication-ledger encoding remain unfinished. TASK-004 does not implement the D-039 merge engine or claim the existing split schema is D-039-ready.
- **Boundaries:** ordinary split-slot runtime writes remain disabled; migration remains developer-only/default OFF; Checkpoint 6 remains separately unauthorized. No real saves, Anchor, HarkinianPad, libultraship, relay/protocol, gameplay code, D-039 merge engine, schema, or mask table changes.
- **Next exact action:** continue the C5 source review against current tip `5b0a22d`, focusing on the remaining migration, sibling/partial-save, split-copy, erase, and failure-handling integration gaps. Add focused host coverage where it can test real production helpers without broadening scope. No full-game link/build or runtime test has been performed. The MacBook worktree remains clean at `63388ae` with the pre-sync draft preserved in a stash; fast-forward it deliberately before further local work there.

- **C5 report:** [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) records source changes, exact test revision/results, remaining compile/integration gaps, and current branch identity.

## Previous checkpoint — simulator and D-039 paper contract (2026-12-15)

- **Simulator:** Implemented the isolated RFC-004 §§10/13 host-only model in `tools/crashsim/` with runner `tools/run_crash_simulator.py`. See [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md) for coverage and limitations.
- **Scenario matrix:** All **56/56** named RFC-004 §10.3 cases pass, including D-072/D-073 additions.
- **Unit tests:** All **18/18** simulator-specific tests pass; Python compilation passes. The existing save-validator test suite was not run as part of this simulator-only task.
- **Owner-run CachyOS verification (2026-12-15):** after fast-forwarding the local checkout to planning-repo main commit `912d093f4a80be6dee3123dd3f7aa78374341a1f`, the owner ran `python3 tools/run_crash_simulator.py` and `python3 -m unittest tools.tests.test_crash_simulator -v`. Terminal output confirms **56/56 scenarios and 18/18 unit tests passed** on the owner's CachyOS PC. No simulator import or packaging errors remained.
- **D-039 contract:** Paper-only consolidation completed in [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md). It records approved field-level union rules, mutable conflicts, P/U/T preservation, operational evidence recovery, and remaining schema/source gates. No new owner decision or implementation authorization was added.
- **Modeled safeguards:** exact durable commit proof; PREPARED vs COMMITTED distinction; protected/degraded paths; revoked-backup evidence and H/H+1 promotion; former-primary fencing; D-039 evidence/tombstone/replay-watermark recovery; explicit abandonment with participant confirmation and origin-local scoped reservations; fixed prepared-time rupee redo; no private P redo in shared records.
- **Important limits:** this is an in-memory design model. It does not prove filesystem/power-loss durability, real networking, gameplay hooks, platform lifecycle, production canonicalization, or final worst-case snapshot size. Unmodeled D-039 field conflicts fail closed. Round 3 did not repeat the source audit.
- **Boundary:** no Shipwright, Anchor, HarkinianPad, SaveManager, gameplay, relay/network, wire-protocol, build, or runtime code was changed. TASK-004 Checkpoints 5/6 and every later implementation stage remain separately gated.
- **D-039 paper-only planning checkpoint (2026-12-15):** completed [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md), consolidating existing D-039/D-053–D-073 decisions into explicit automatic-union, mutable-conflict, preserve-local, and fail-closed rules. Open source/schema gates are listed in that contract and [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).
- **Boundary:** design/documentation only. No new D-### owner policy was invented; no Shipwright, Anchor, HarkinianPad, SaveManager, merge-engine, gameplay, wire-protocol, build, or runtime code was changed.
- **Next candidate:** TASK-004 Checkpoint 5 (durable split-save writer) is now separately authorized and active; Checkpoint 6 recovery remains a separate approval gate. D-039 merge-engine implementation remains later and gated by the contract's schema/source prerequisites.

This is the live task and handoff source. Follow it instead of relying on chat history.

## Active task

- **Task ID:** TASK-004
- **Title:** SaveManager split-save integration
- **Status:** Plan revision 5 (planning-only refresh) retains the D-036 approval; Checkpoints 1–3 accepted (D-038); Checkpoint 4 Steps 1–7 accepted (D-042 through D-052). The owner built, linked, launched and smoke-tested the exact Checkpoint 4 Shipwright head `477696e33992be6fd1ae50c1c72e47cd55c8d488` on CachyOS x86_64 and Intel macOS x86_64. CachyOS vanilla legacy-save load/save/restart/reload and new-save preservation tests passed; owner-reported existing Anchor synchronization between CachyOS and Intel macOS passed a basic smoke test, with exact scenarios not captured. Copy, delete and Reset / Return to Spawn remain untested/not reported. See [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md). D-039's multi-participant WorldState merge remains unimplemented; its paper-only contract is [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md). Its owner-approved policies are recorded in D-053–D-072; RFC-002 remains a technical draft with area-clock mapping/lifecycle work open. Claude's three D-071 feasibility reviews have been received and considered; D-072 and D-073 record the owner's accepted design dispositions. The host-only deterministic simulator is complete; see [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md). TASK-004 Checkpoint 5 is authorized; Checkpoint 6, D-039 implementation, gameplay hooks, protocol work, merge and PR remain separate stages.
- **Plan:** [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md)
- **Predecessor:** TASK-003 complete at `dd6421118c907a1856d3c1cb75a5e32054524bad`; followed by a small quest-runner correction commit (see "Correction (2026-11-30)" below); see the historical record below and `tools/README.md`.
- **Approved design:** RFC-001 approved by the owner on 2026-11-29; D-035 authorized TASK-003; D-036 approved the TASK-004 plan decisions and RFC-001 amendments A1, A3, A4, A5 (A2 fork semantics deferred); D-039 confirms multi-participant WorldState merging and RFC-001 amendment A6; D-053–D-073 record the later area-clock, group-conflict, consent, provenance, suspension/disconnect occupancy, and feasibility-review dispositions.
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning · `main`.
- **Accepted implementation baseline:** `PCMan369/Shipwright` · branch `task-004-split-save` · commit `477696e33992be6fd1ae50c1c72e47cd55c8d488` (accepted Checkpoint 4 head, reverified 2026-12-15). The original source/audit ancestor is `ad4168a4e46be941e51965c6b9ad7ad891310030`; do not restart the next checkpoint from that ancestor.

**Current boundary:** Checkpoint 4 Steps 1–7 remain accepted at Shipwright `task-004-split-save` @ `477696e33992be6fd1ae50c1c72e47cd55c8d488`; owner build/runtime evidence and test limits are in [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md). C5 is authorized and WIP: current source tip is `5b0a22de81e371cf2ef9360b3bec83679dacf656`, 15 commits after the C4 baseline. Owner-run CachyOS standalone host tests passed 4/4 at `63388ae`; targeted GCC syntax compilation passed 28/28 at `a5bc9ce` (the prior source tip), so the latest `5b0a22d` hardening change still needs syntax revalidation. No object generation, linking, full-game build, or runtime integration test was performed. See [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) and BH-004. Checkpoint 6 remains separately unauthorized. Ordinary split writes remain disabled in normal runtime until Checkpoint 6 is accepted; migration remains developer-only/default OFF. D-039's merge engine is later and blocked on the open schema/source prerequisites in [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md). No Shipwright merge or PR has been authorized.

## RFC-002 owner review — 2026-12-13

- **Accepted:** the occupied-area clock lifecycle (D-063): first entrant uses normal SoH setup, later entrants adopt the occupied area's clock, and the clock is removed when the last participant leaves. No empty-area background or retained clock.
- **Accepted:** semantic shared dungeon milestones in `world.completion`, with personal reward claims separate and no raw blue-warp/switch/clear flag unions (D-064). The exact per-dungeon milestone list remains open.
- **Revised, not yet approved:** D-065 requires complete logical-area coverage. The new scene inventory lists all 101 retail scene-table entries, but final area identity needs room-instance/connectivity review; `SCENE_GROTTOS` is reused for 14 separate entrance destinations. Every room header and every reachable scene/room alternate header must be inspected, including adult, night, and cutscene configurations. Record raw commands and calculate effective fixed/inherited `dayTime`, resulting `envCtx.timeIncrement`, active `gTimeSpeed`, and frozen/advancing behavior using actual SoH execution order and handler semantics. Account for the handler's `sunsSongState` condition and normal 2× nighttime advancement rule; keep tick suppression separate from the configured rate. Kokiri Forest (frozen) and Hyrule Field (advancing) remain owner examples.
- **Accepted:** conservative legacy handling (D-066): ambiguous legacy completion/reward flags stay local; the first safe version need not reconstruct every historical partial dungeon mechanism. Any later recovery needs a reviewed, versioned per-dungeon converter.
- **Accepted:** day-counter policy (D-067): `bgsDayCount` remains personal; `totalDays` is excluded from area-clock logic. Its long-term schema/mask placement remains technical work.
- **Accepted:** suspension/disconnect occupancy policy (D-068): backgrounding does not release area occupancy; unexpected transport loss retains it during a reconnect grace period; explicit area/session exit releases it immediately. Return/reconnect requires reconciliation to current area state, with no wall-clock catch-up. Grace-period duration and expiry/reconnect race handling remain technical details.
- **Boundary:** design/documentation only. No D-039 implementation, merge engine, Anchor protocol changes, SaveManager writes, Checkpoint 5, full-game builds, merge, or PR are authorized.

## RFC-002 cross-platform clock-detection audit — 2026-12-14

- The owner agreed to a cross-platform compatibility audit, beginning with a platform-neutral detector contract (Step 1) and Anchor/iOS lifecycle review (Step 2). Both source/design checkpoints are complete; D-068 accepts the suspended/disconnected occupancy policy, and D-069 accepts one monotonic session-wide sequence for canonical shared-state ordering. The foreground resynchronization barrier remains a technical proposal with remaining details to review. The reconnect grace-period duration remains open. This is design sequencing, not implementation authorization.
- Step 1 was reviewed by the owner and accepted as the working design direction. Its platform-neutral observation contract is recorded in [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md), under "Runtime clock observation contract — cross-platform proposal (Step 1)". This does not authorize implementation.
- Verified the live OTR path on owner-tested desktop PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488: initial scene commands run through OTRPlay_SpawnScene → OTRScene_ExecuteCommands; active room commands run through OTRfunc_800973FC → OTRScene_ExecuteCommands; alternate headers recurse through the same interpreter; Scene_CommandTimeSettings is dispatched by the OTR command table.
- Rechecked the HarkinianPad active build branch codemagic/anchor-ios-unsigned-ipa at e0d0b63e59340627034c7ae11ae8e840a30bed34; its sources.lock.json pins PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030. That anchor-ios-networking source line has the same OTR scene/room interpreter and time-handler structure. This establishes a common game-code candidate, not a successful co-op build or Anchor runtime test on iOS.
- Important hook correction: the apparent Scene_ExecuteCommands call in z_room.c is below an unconditional return to OTRfunc_800973FC; do not use that unreachable decompilation path as the room observation hook. Use the active OTR command path.
- The target list is the current BUILD_MATRIX.md: Windows x86_64; Linux x86_64; macOS Intel/Apple Silicon; iOS/iPadOS arm64. Linux ARM is not established in the current project target matrix and is not added to the acceptance list.
- **Status:** Step 1 contract was owner-reviewed and accepted as the working design direction. Step 2 Anchor/iOS lifecycle source audit is complete and documented below. Both checkpoints were design/research only; no source code, Anchor protocol, HarkinianPad integration, builds, or runtime behavior were changed or tested.

## RFC-002 Step 2 — Anchor and iOS lifecycle audit — 2026-12-14

- Source audit complete; no implementation authorized. HarkinianPad active branch codemagic/anchor-ios-unsigned-ipa at e0d0b63e59340627034c7ae11ae8e840a30bed34 pins Shipwright ad4168a4e46be941e51965c6b9ad7ad891310030 and libultraship 3aef4880ed40ad6f5a080c78b41da2c957cd3cfd. The owner-tested desktop source revision is 477696e33992be6fd1ae50c1c72e47cd55c8d488. Six core Anchor/network files were compared between the iOS-pinned and desktop revisions and are byte-identical.
- HarkinianPad's maintained SDL path handles background by saving configuration, pausing audio, and marking frames unavailable. On foreground it refreshes controllers, resumes audio, and restores frame readiness. WindowIsFrameReady continues pumping lifecycle events and yields briefly while backgrounded.
- HarkinianPad's evidence ledger records Simulator lifecycle cycles, but physical-device M6b lifecycle/persistence/audio-interruption testing remains open. No physical iOS Anchor multiplayer or reconnect test is recorded.
- Anchor receives on a network worker and applies incoming packets on OnGameFrameUpdate. A new connection sends HANDSHAKE and requests team state. There is no explicit foreground snapshot resync when the TCP connection survives. Client queues are not connection-generation tagged or purged on reconnect; messages have no session/event sequence barrier. SDLNet_TCP_Send return values are ignored. OnConnected builds handshake state from live game state on the network worker, a potential race.
- The relay sends idle heartbeats every 30 seconds and deletes rooms after five minutes without activity. Reconnecting with the same client ID and room can reattach to the existing in-memory client/team record; team event queues are capped at 512 and drop oldest entries on overflow. Relay state is not durable across server restart.
- Recommendation: no background game clock or wall-clock catch-up. On foreground, require a fresh shared-state snapshot even if the socket survives; add session/connection generation and sequence/revision watermarks so stale events can be rejected and gaps detected. Keep clock observation and interpretation in common Shipwright game code.
- Owner policy is resolved by D-068: backgrounding retains occupancy; unexpected transport loss retains occupancy only during a reconnect grace period; explicit area/session leave releases it immediately. Transport online/offline status remains distinct from occupancy. Grace-period duration and expiry/reconnect race handling remain open technical details.
- Details and source links are in the Step 2 section of RFC-002_SCENE_AREA_CATALOG.md. D-068 is documented as an owner decision; no source, Anchor protocol, builds, or runtime behavior were changed.
- Step 3 draft: the proposed foreground resync barrier is recorded in RFC-002_SCENE_AREA_CATALOG.md. The owner accepted its single session-wide sequence direction as D-069; remaining review concerns the canonical snapshot publisher/serialization fence and other open protocol details. No implementation is authorized.
## RFC-002 Step 3 — owner policy: suspended/disconnected area occupancy — 2026-12-14

- **Accepted as D-068.** Backgrounding or suspending the app does not release the participant's occupancy in their last known logical area while they remain in the session.
- An unexpected temporary transport disconnect preserves that occupancy during a reconnect grace period. Reconnection within the period resumes the existing occupancy; expiry without reconnection releases it. If that was the last occupant, the D-063 active area clock is removed.
- An explicit area exit or session leave releases occupancy immediately.
- A returning/reconnecting participant reconciles to the current shared state for the area. No elapsed wall-clock time is added while suspended or disconnected; other active participants continue to advance their area's clock through ordinary gameplay updates.
- The reconnect grace-period duration and exact expiry/reconnect race handling remain open technical details.
- This was a policy/documentation checkpoint only. No Shipwright source, Anchor protocol, HarkinianPad integration, build, or runtime behavior was changed or tested. No implementation is authorized.

## RFC-002 Step 3 — foreground resynchronization barrier draft — 2026-12-14

- Refined the source-informed protocol proposal in RFC-002_SCENE_AREA_CATALOG.md; it remains for owner review and does not authorize implementation. Rechecked source heads: Shipwright iOS anchor branch ad4168a4e46be941e51965c6b9ad7ad891310030, owner-tested desktop branch 477696e33992be6fd1ae50c1c72e47cd55c8d488, Anchor relay main 55971905898c5716d9e14896034b02d676eeda36.
- If the same live session remains, a returning client receives the canonical live WorldState already formed from all eligible D-039 inputs, plus current occupied-area clocks. It must not copy the coordinator's local SaveContext or re-merge stale participant mirrors.
- If live session state no longer exists, session creation/recovery must use D-039 again: merge every eligible participant's compatible saved WorldState, run field-specific conflict and consent handling, and preserve all PlayerState/U/T.
- Proposed a unique session epoch, per-connection generation, local resync ID, and one monotonic session sequence for accepted shared-state updates. The coordinator captures snapshot + watermark W and subscribes to later events under one serialized fence; the client applies contiguous events through a completion watermark before re-entering ACTIVE.
- Snapshot scope is canonical WorldState plus active D-063 area clocks and D-059 provenance/digests. PlayerState and local U/T are explicitly excluded. Stale transient packets are discarded; uncertain critical submissions are resolved by stable event IDs rather than blindly replayed.
- Failure is closed: no relay cache or arbitrary participant save fallback; missing canonical live state invokes coordinator/handoff or fresh D-039 recovery. Anchor's current queue/snapshot implementation does not satisfy the proposal.
- D-069's single session sequence is accepted. The refined draft defines: D-034 event coordinator as canonical publisher (separate from Anchor admin); game-thread single-writer mutation/snapshot capture; relay-side per-team epoch/term/sequence enforcement and resync buffering; and fenced coordinator handoff to a replica that matches the last accepted sequence/digest and durably flushes before promotion. Owner review remains needed for initial coordinator designation if not already defined, and what gameplay should do if no safe replica exists. Other open work: durable event-ID outcomes, snapshot size/chunking, area-clock update cadence, and D-068 grace-period length/race handling.
- No Shipwright source, Anchor protocol, HarkinianPad integration, build, or runtime behavior was changed. No implementation authorized.

## RFC-002 Step 3 refinement — publisher, fence, and handoff — 2026-12-14

- Current Anchor source does not enforce a canonical coordinator role or session sequence; the relay can return a legacy team SaveContext/queue, update Team.state from any team-targeted sender, and drop the oldest entries when its 512-event queue overflows. Anchor's current team snapshot serializes whole gSaveContext. None of these paths can be reused as the D-039 canonical snapshot source.
- Refined the proposal: the D-034 current event coordinator is the canonical snapshot publisher/sequencer, distinct from the Anchor admin; canonical WorldState mutations and snapshots are serialized by one game-thread writer. The relay gains only ephemeral per-team epoch/term/sequence control, sender fencing, and atomic resync recipient buffering.
- Snapshot protocol: arm relay buffer before forwarding RESYNC_REQUEST; coordinator captures immutable canonical state at W on its writer; relay sends snapshot, contiguous events through K, completion marker K, then live events >K under one per-team lock.
- Handoff protocol: coordinatorTerm fences old publishers; successor must match the accepted sequence and digest, catch up without gaps, and durably flush the canonical WorldState mirror before promotion. No safe successor means no blind election or stale-save fallback; wait coordinator's D-068 grace period or require fresh D-039 reconciliation.
- D-070 resolves the no-safe-replica player-facing behavior with verified-checkpoint recovery plus D-039 reconciliation. Initial coordinator assignment remains a technical question only if D-034/session startup does not already define it.
- No code, protocol, build, or runtime behavior changed. This remains design-only.

## Checkpoint 4 Step 1 acceptance record — 2026-12-04

The owner accepted Checkpoint 4 Step 1 only (D-042). Accepted Shipwright branch head: `a1bc60ad1941a31059c9d5ee7d9fe9394db6f1d3`. The accepted scope is the pure `save_codec` classifier, metadata extractor, StagedLoad helper, and host tests. Reported final g++ results: 2,396 existing codec checks plus 12,719 slot checks, all passing. The final test-only additions were not rerun under clang++ or sanitizers. Steps 2–7 remain unauthorized and require separate owner approval. No SaveManager/game-side integration, full-game build, non-Linux build, merge or PR is authorized. D-039 remains out of scope.

## Checkpoint 4 Step 2 acceptance record — 2026-12-04

The owner accepted Checkpoint 4 Step 2 only under D-043. Accepted Shipwright branch head: `2c6a7f31adc794f1fd68b7d45dc82134a8ba6119`. Step 2 adds `SaveLoadStatus`, per-slot `slotStatus`, side-effect-free `PrepareLoad`, classifier-based startup scanning, and metadata extraction for vanilla legacy/split saves. Split startup scanning uses the recombined in-memory container and does not rewrite/rename split files; legacy Randomizer and Speedrun paths remain inline.

Review fixes included: legacy `base.version` supports registered versions 1–4 only; malformed `isMasterQuest` follows pinned C++ rejection/default behavior; `sohStats.data` is required and must be an object. Reported final g++ host results: 2,396 codec checks and 12,923 slot checks, 0 failures. clang++ and sanitizers were not rerun after the final review fixes.

**Important verification limit:** `SaveManager.h/.cpp` has not been compiled, linked or run. The host suites cover `save_codec` only. Step 2 is accepted by source review, not as game-build/runtime verified. The owner handles the future full-game build and manual game-side verification; the codec sources are wired into the game target in Step 7. Step 3–7 remain unauthorized and require separate owner approval. No full-game build, merge or PR was performed. D-039 remains out of scope.

## Checkpoint 4 Step 3 acceptance record — 2026-12-04 (D-045; authorization D-044)

The owner accepted Step 3 only on Shipwright `task-004-split-save`, final reviewed head `cc4572361d36b6abca4ca599650742e272a4518a`. Step 3 implementation is commit `63e4f2e157c6ad609d503c4379334215dac5d9de`; the final commit `cc4572361d36b6abca4ca599650742e272a4518a` changes only comments in `soh/include/z64save.h` (3 insertions, 2 deletions).

Accepted behavior: use the same validated `PrepareLoad` plan for staged loading; return `SaveLoadStatus` through `SaveManager::LoadFile`, `Save_LoadFile` and `Sram_OpenSave`; validate before load-side effects; snapshot `gSaveContext` before `InitFile(false)` and restore it if the staged pipeline fails; set `SAVE_LOAD_LOADER_FAILED`. Its documented scope includes snapshot creation, `InitFile`, and section-loader failures. Step 3 changed `SaveManager.cpp/.h`, `z_sram.c`, `z64save.h` and `functions.h`. Step 4 callers remain untouched.

**No-quarantine clarification (D-045):** Step 3 does not rename/quarantine any file on a refusal or failure path. This includes parse failures and Legacy as well as Split staged-loader failures. Parse-damaged files stay untouched because their original format cannot be reliably determined. Recovery-chain handling is deferred to Checkpoint 6. A known residual is that non-`gSaveContext` global state reset before loading (including Randomizer/tracker state) is not restored if staged loading subsequently fails.

**Verification limit:** game-side Step 2 and Step 3 changes remain uncompiled, unlinked and unrun. Previously reported g++ results (2,396 codec checks and 12,923 slot checks, 0 failures) are host tests for `save_codec`, not game-side integration; clang++/sanitizers were not rerun after final Step 2 fixes. No build or test was run for the final comment-only correction. No merge or PR. At the time of Step 3 acceptance, Step 4–7 and Checkpoint 5 remained unauthorized; Step 4 was later authorized under D-046 and accepted under D-047. The owner handles the full-game build/manual verification. D-039 remains out of scope.


## Checkpoint 4 Step 4 acceptance record — 2026-12-04 (D-047; authorization D-046)

The owner accepted Step 4 only on Shipwright `task-004-split-save`, final reviewed head `98a7db007930f2fd8c03d6a0a9c7857960056e11`, directly on accepted Step 3 head `cc4572361d36b6abca4ca599650742e272a4518a`. The commit changes exactly `z_file_choose.c` and `BetterSaveMenu.cpp` (39 insertions, 8 deletions).

Accepted behavior: all four `Sram_OpenSave()` call sites in those two files check `SAVE_LOAD_OK`. In file select, a failure avoids `Select_Init`/`Play_Init` and success-only post-load setup, restores prior `fileNum`/`gameMode`, and returns through the existing file-info fade/move-to-slot path with the black fill cleared and file-select music restarted. In the pause menu, a failure leaves the prompt's choice state in place and does not play the success sound, advance the flow, or set `resetToSpawn`. Debug-save and boss-rush initialization paths remain unchanged. The success sound now plays after successful reload instead of before it.

**Verification limit:** the caller changes have not been compiled, linked or run. The reported g++ host executables pass (2,396 codec checks; 12,923 slot checks, 0 failures), but they test only `save_codec`, not C/C++ game integration or UI behavior. No full-game build or runtime test was performed. No merge or PR. Steps 5–7 and Checkpoint 5 remain unauthorized and require separate owner approval; the owner handles full-game build and manual UI/game verification. D-039 remains out of scope.


## Checkpoint 4 Step 5 authorization record — 2026-12-04 (D-048)

The owner authorizes Step 5 only, starting from accepted Step 4 Shipwright head `98a7db007930f2fd8c03d6a0a9c7857960056e11` on `task-004-split-save`.

Scope is limited to exactly two files: `z_file_choose.c` and `z_file_copy_erase.c`. Block the new-game path in `FileChoose_UpdateMainMenu` and the copy-destination selection path in `FileChoose_SelectCopyDest` when an on-disk file exists but its `slotStatus != SAVE_LOAD_OK`. Empty slots (`slotStatus == SAVE_LOAD_OK`, `valid == false`) retain normal new-game/copy-destination behavior. The only authorized change in `z_file_copy_erase.c` is this copy-destination eligibility guard: copy-source selection, copy execution/animation, erase behavior, and all other copy/erase paths remain unchanged.

No save-slot UI/status drawing, new popup, SaveManager/status API, write path, migration, Step 6/7, Checkpoint 5, gameplay/network work, merge or PR is authorized. Claude may run only approved Linux host tests; they do not compile/test the file-select C integration or UI. No full-game or other-platform build. Stop for owner review after Step 5. D-039 remains out of scope.


## Checkpoint 4 Step 5 acceptance record — 2026-12-04 (D-049; authorization D-048)

The owner accepted Step 5 only on Shipwright `task-004-split-save`, final reviewed head `5c39f2cd04acd3300b60974112d7b03a9460223e`, directly on accepted Step 4 head `98a7db007930f2fd8c03d6a0a9c7857960056e11`. The commit changes exactly `z_file_choose.c` and `z_file_copy_erase.c` (12 insertions, 2 deletions).

Accepted behavior: `FileChoose_UpdateMainMenu` blocks new-game creation when `valid == false` and `slotStatus != SAVE_LOAD_OK`, leaving the player name untouched; truly empty slots retain the normal new-game path. `FileChoose_SelectCopyDest` accepts only `valid == false` plus `slotStatus == SAVE_LOAD_OK`; an existing unloadable file is rejected with the existing error sound and never assigned as the copy destination. Only the destination guard changed in `z_file_copy_erase.c`; copy-source, actual copy, animations and erase remain untouched. The accepted SaveManager startup scan initializes/assigns the status consistently for present versus absent save files.

**Known UI limitation:** unloadable slots still look like empty slots, and the copy-destination hover label still says empty; selection is refused. Status drawing and new popups were explicitly outside Step 5 scope.

**Verification limit:** source/diff review only. The game UI code is uncompiled, unlinked and unrun. Reported g++ host tests pass (2,396 codec checks and 12,923 slot checks, 0 failures), but exercise only `save_codec`, not these UI guards. No full-game build or runtime/UI verification occurred. No merge or PR. Steps 6–7 and Checkpoint 5 remain unauthorized and require separate owner approval; the owner handles the full-game build/manual verification. D-039 remains out of scope.


## Checkpoint 4 Step 6 authorization record — 2026-12-04 (D-050)

The owner authorizes Step 6 only, starting from accepted Step 5 Shipwright head `5c39f2cd04acd3300b60974112d7b03a9460223e` on `task-004-split-save`.

Scope is exactly `soh/soh/SaveManager.h` and `soh/soh/SaveManager.cpp`. Track physical split format per slot using `LoadPlan.splitForm` (including split-shaped files that are refused), updating the marker during startup scan and runtime `PrepareLoad`/load classification. Preserve marker on staged-load failure according to the actual file's format; clear for legacy. Carry it through copy via the existing metadata copy, and clear it on delete. Ensure new/empty slots start unmarked. In `SaveManager::SaveSection`, reject writes to marked split slots before snapshot creation or queueing; recheck inside `SaveFileThreaded` under `saveMtx` to stop a previously queued write from overwriting split data after the marker changes.

**Required Step 5 lifecycle fix:** when `DeleteZeldaFile` deletes a file, clear the split marker and reset `slotStatus` to `SAVE_LOAD_OK`. Step 5 guards otherwise continue treating a deleted damaged/refused slot as occupied. Keep all other deletion behavior unchanged.

No changes outside SaveManager.h/.cpp, no split writer/migration, no UI, no Step 7/CMake, no durability/recovery, no unrelated copy/erase work, no merge/PR. Claude may run only approved Linux host tests; they exercise `save_codec` only and do not compile/verify SaveManager integration. No full-game or other-platform build. Stop for owner review after Step 6. Step 7 and Checkpoint 5 remain unauthorized; D-039 remains out of scope.

## D-051 — TASK-004 Checkpoint 4 Step 6 accepted

**Status: Confirmed owner acceptance (source review; game-side build/runtime verification pending)**  
**Date: 2026-12-05**

The owner accepts **Checkpoint 4 Step 6 only** of `TASK-004_CHECKPOINT4_PLAN.md`, implemented on Shipwright branch `task-004-split-save` at final reviewed head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. The implementation commit is `387d61d27b28546da4ded0def1003f976c8cb70a`; the final concurrency correction is `73821d01f81bb0f603f3c8d3155e0d47ff295c02`. Both are directly on accepted Step 5 head `5c39f2cd04acd3300b60974112d7b03a9460223e`. The cumulative Step 6 diff changes exactly `soh/soh/SaveManager.cpp` and `soh/soh/SaveManager.h`.

Accepted implementation and behavior:
- Add a per-slot `splitFormat` marker for the physical on-disk format. It is initialized false, set from `LoadPlan.splitForm` for split-shaped files (including refused split-shaped files), cleared for classified Legacy or absent files and on deletion, and preserved when a file cannot be identified. It is not cleared by staged `InitFile` work. Metadata copy carries it to the destination slot.
- `PrepareLoad` holds `saveMtx` continuously across the existence check, file read/parse, classification and marker update. This closes the marker-update gap where a queued legacy writer could otherwise run before the marker was set.
- `SaveSection` refuses a marked split slot before snapshot creation or worker queueing. `SaveFileThreaded` rechecks under `saveMtx` before touching `saveBlock` or writing, protecting against work that was queued before the marker changed.
- `CopyZeldaFile` runs `DeleteZeldaFile(to)` first, then holds `saveMtx` across the physical file copy and destination metadata transfer, avoiding a write between copying a split file and copying its marker. The delete call releases its own lock before the copy lock is acquired; no recursive mutex acquisition is introduced.
- `DeleteZeldaFile` clears `splitFormat` and resets `slotStatus = SAVE_LOAD_OK`, restoring Step 5 empty-slot eligibility after deletion.
- Hook audit: the current `OnLoadFile` registration refreshes the item tracker and does not save; the current `OnSaveFile` registration sends Anchor team state and does not call `SaveSection`. No recursive save call was found. Because these hooks execute while `saveMtx` is held, a future hook that calls `SaveSection` could deadlock; this remains a documented maintenance constraint, not a current recursion.

**Verification limit:** source/diff review only. Neither Step 6 commit was compiled, linked or run. The reported g++ host executables pass 2,396 codec checks and 12,923 slot checks with 0 failures, but they exercise `save_codec` only and do not compile or verify `SaveManager.h/.cpp`. No full-game or platform build was performed. No merge or PR.

Checkpoint 5 and later work remain unauthorized. D-039's multi-participant WorldState merge remains out of scope. D-001…D-051 are unchanged.

## Checkpoint 4 Step 7 acceptance record — 2026-12-05 (D-052)

The owner accepts Step 7 only at Shipwright `task-004-split-save` head `477696e33992be6fd1ae50c1c72e47cd55c8d488`, directly on accepted Step 6 head `73821d01f81bb0f603f3c8d3155e0d47ff295c02`.

The only changed file is `soh/CMakeLists.txt` (10 insertions, 0 deletions). The three production codec sources are added to the `soh` target's `ALL_FILES`, and the top-level `save_codec` directory is added to its private include paths. The standalone codec CMake project and test sources are not part of the game target; no duplicate source registration was found.

**Verification limit:** the reported g++ host tests pass 2,396 codec checks and 12,923 slot checks with 0 failures, but they build `save_codec` standalone. They do not verify game-target CMake wiring or compile the SaveManager/UI changes. The Step 7 CMake change has not been configured or built; no full-game/platform build or runtime verification has occurred.

**Checkpoint 4 status:** Steps 1–7 have all been accepted by source review. This is not equivalent to a successful game build or runtime test. The owner's full-game build and manual game-side verification remain outstanding. Checkpoint 5, merge and PR are not authorized. D-039 remains out of scope.

## Completed predecessor record — TASK-003

The following sections preserve the original TASK-003 scope, deliverables, and historical implementation record. TASK-003 is complete; its current live status is summarized in the real-save results section below.

## TASK-003 goal (historical)

Build a small, offline toolset that validates RFC-001's ownership masks and split-save model **before any game-code integration**. The tool must operate on the audited JSON save representation. Keep the task small, deterministic, testable and easy for Claude to maintain.

## Deliverables

1. **Ownership-mask table v1**
   - Encode only RFC-001's currently approved W/P/T allow-list.
   - Everything not explicitly classified is U by construction.
   - Preserve the status/evidence metadata for each classification.
   - Apply D-030–D-032 exactly; preserve all other approved RFC-001 classifications.
2. **Claim list**
   - Include only owner-approved, individually classified entries from RFC-001 §1.4 and D-031.
   - Keep unknown, trade-chain, shop, merchant, scrub, chest-game, carpenter-key, randomizer-only, and mechanism-coupled unresolved locations U.
   - A missing or incomplete claim list must never cause a location to default to W-consumed.
   - Keep Gold Skulltulas separate and governed by D-018/D-027–D-029.
3. **Pure save transformation library**
   - Implement `Split`, `Recombine`, and `ReplaceWorld` over the JSON save format.
   - No SoH/Shipwright dependencies and no game runtime integration.
   - Preserve U/T data verbatim, preserve untouched sibling sections, and ensure WorldState replacement cannot mutate PlayerState/local data.
4. **Test runner for P1–P10**
   - Implement RFC-001 §6 acceptance properties.
   - Start with clearly labeled synthetic fixtures.
   - Run against real vanilla saves only when the owner supplies suitable copies; never modify originals.
   - Clearly report tests not run; synthetic fixtures do not count as real-save P2/P8 evidence.
5. **Short usage/readme**
   - Explain how to run the validator and interpret results.
   - No polished UI, large test framework, or unrelated infrastructure.

## Scope and hard limits

- This is offline tooling only. **No Shipwright/SoH source changes, SaveManager integration, Anchor protocol/event changes, gameplay changes, builds, or runtime feature implementation.**
- The pinned Shipwright repository and all other source repositories remain read-only.
- Do not request or require the owner to write code. Claude implements and debugs.
- Never write to or overwrite user save files. Use temporary copies/fixtures only.
- Preserve U-class fields and all non-target SaveManager sections exactly.
- Do not silently classify uncertain flags or locations. When evidence is missing, leave them U and report the gap.
- Keep the toolset minimal; avoid introducing dependencies unless clearly needed.

## Approved repository location

**Option A approved by the owner:** create the tooling under `PCMan369/oot-coop-planning/tools/` on `main`. Keep the validator, mask data, claim list, fixtures, tests and minimal usage documentation together in this repository. Do not create a separate repository. Preserve every existing planning file and avoid unrelated documentation edits.

## Acceptance / completion

- P1–P10 are implemented and run on synthetic fixtures; every result is reported honestly.
- Real-save P2/P8 are run only when owner-provided vanilla save copies are available; otherwise remain explicitly **NOT RUN**.
- Test fixtures cover mask disjointness/totality, split/recombine identity and idempotence, player/world isolation, U/T preservation, section preservation, crash/recovery behavior and version refusal.
- No game/source repository changed.
- Finish with a concise report, test results, commit SHA, and exact next integration task recommendation. Do not begin SaveManager integration.

## Handoff

No TASK-004 implementation handoff is authorized yet. If the owner approves the plan, Claude must read `TASK-004_SAVE_MANAGER_PLAN.md`, `AI_HANDOFF.md`, `PROJECT_CONTEXT.md`, `DECISIONS.md`, and `RFC-001_SAVE_SCHEMA.md`; re-verify the exact Shipwright source pin and inspect the scoped call paths before editing.

## Progress and results (2026-11-29)

Implementation commits on `main`: `61989ba` (mask table, claim list, library, fixtures), `d75f39a` (P1–P10 validator, crash model, CLI, tests); usage README + this record in `f31bede`. Tooling is `tools/` (Python stdlib only); see `tools/README.md`. No Shipwright/source, SaveManager, Anchor, gameplay or build changes; no original save touched.

| Deliverable | State |
|---|---|
| 1 Mask table v1 | Done — `tools/ootsplit/data/mask_table_v1.json` (W/P/T allow-list with status + evidence; D-030–D-032 applied; Provisional W rejected at load) |
| 2 Claim list | Done — `claim_list_v1.json`: only songs (A), frog B/A entries active; **no chest/collect location is active**; forced-U groups and Skulltula note recorded; missing list ⇒ chest/collect stay U (tested) |
| 3 Library | Done — pure `Split`/`Recombine`/`ReplaceWorld` (`splitlib.py`) |
| 4 P1–P10 tests | Done on synthetic fixtures; `python3 tools/run_validator.py` → **PASS 52, FAIL 0, NOT RUN 10**; `python3 -m unittest discover -s tools/tests` → 23 tests OK (includes negative and broken-splitter mutation tests) |
| 5 Usage doc | Done — `tools/README.md` |

**Test status.** P1–P10 PASS on 7 synthetic fixtures (new, early, mid, late, all-ones, adversarial, minimal) plus a synthetic pair for P5/P8/P10; P8 is a scratch-directory model (35 crash/corruption cases) and proves nothing about power-loss durability. **NOT RUN:** every property on real saves (none supplied); P5 additionally needs two real saves. Synthetic results are not real-save P2/P8 evidence.

**Findings for owner/next-task review (no silent classification was made):**
1. Section payloads are validator-internal *trees mirroring `base.data` addresses* (`world.data`, `player.data`, `player.local.{transient,unresolved}`), not the RFC §2 grouping (clock/flags/scenes/claims/progress). Mapping is a presentation concern for integration.
2. `eventChkInf` 0xAA (W, Named), 0xA9/0xAC (P songs) lie inside RFC §1.3's "entered area 0xA0–0xBA" U range; classified by their specific entries. Audit §2.2 lists trial bits 0xAD/0xBB–0xBF as W; RFC §1.3 (traced) says U; table follows the RFC.
3. Forest Temple scene index 3 (swch bit 0x1B = T) is the vanilla scene order, not stated in the RFC and not verified against `scene_table.h`.
4. Base-data key names (e.g. `magicLevel`, flat `maskMemory`/`backupFW`/`respawn`) and bit numbers were copied from RFC/Audit and **not verified against real JSON saves or source**. A wrong key name fails safe (data lands in U, preserved); the first real-save run should review which keys fell into U.
5. `questItems` bit 23 (skull-token flag) and 24–27 are unlisted in RFC §1.2 and stay U.
6. `Recombine` restores the personal `gsFlags`; the shared-mode runtime union with `world.gsConsumed` is the separate `effective_gs_flags` helper.
7. P9's field list is an approximation of SaveManager's `InitMeta` read set.

**TASK-003 closeout:** The owner supplied two vanilla save copies and Claude ran the validator successfully on both. TASK-003 is complete for the supplied sample. The real-save quest-override bug was corrected in `5dc5101`: `run_real()` now omits the explicit quest so `Split()` derives it from `isMasterQuest`. Independent review found one additional narrow hardening item: isolate the mixed-quest P5 refusal check so a `SplitError` from building either input cannot be mistaken for a verified `ReplaceWorld()` quest-mismatch refusal. See [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) for the independent review and proposed next task.

## Real-save run (2026-11-30, owner-supplied copies)

Two owner-supplied vanilla `file1.sav` copies (one new-file-like; one early save with Deku Tree progress and 2 GS tokens) were run via `python3 tools/run_validator.py --saves <scratch dir>`: P2–P10 passed on both, including P5 in both directions; originals were SHA-256-identical before/after. **The CLI total PASS 70 = 52 synthetic PASS + 18 real-save PASS; FAIL 0; NOT RUN 1 (real P1 is table-only).** These results apply only to these two vanilla samples. No MQ, mid/late-game, or Anchor-era save and no real-game .prev/crash artifact was tested. P8 remains a Python scratch-directory model, not a C++ or power-loss durability proof. P9 remains an approximation of the actual C++ InitMeta read set.

Key-name reconciliation (findings 4 above): real `base.data` keys match the table; the inferred top-level names `defenseHearts`, `healthAccumulator`, `magicCapacity`, `respawn`, `rupeeAccumulator` do not occur in these saves (harmless, absent). Keys that land wholly in U: `cutsceneIndex`, `filenameLanguage`, `isMasterQuest`, `randomizerInf`, `unk_54`. `fileType` is `0` for vanilla. Fix made: `Split` now derives `campaign.quest` from `isMasterQuest` (default `"mq"`/`"vanilla"`) instead of hard-coding `"vanilla"`, so an MQ save cannot join a vanilla world; unit test added (24 tests OK).

### Correction (2026-11-30): real-save runner now exercises quest detection

The 2026-11-30 real-save run above called `run_real()` with `F.default_params()`, which hard-coded `quest="vanilla"` and so **bypassed** the new `isMasterQuest` inference in `Split()`. Both supplied saves are non-MQ (`isMasterQuest: false`), so their results are unaffected, but the detection was not exercised by that run. Fixed: `run_real()` now uses `fixtures.real_params()` (no `quest`), `splitlib.derive_quest()` is the single source of the rule, and mixed-quest pairs report P5 `NOT RUN` with the refusal verified. Regression tests added (`TestRunRealQuestDetection`; confirmed to fail if the explicit quest is restored). 26 unit tests OK; synthetic PASS 52 / FAIL 0 / NOT RUN 10; the two real saves re-run PASS 70 / FAIL 0 / NOT RUN 1.

**Not claimed:** no real Master Quest save has been validated. MQ handling is verified only on synthetic data; real MQ validation still needs an actual MQ save.

### Correction (2026-11-30, second): mixed-quest P5 refusal check isolated

Review finding: the mixed-quest P5 branch caught `SplitError` around both `Split()` calls and `ReplaceWorld()`, so a failed `Split()` could be reported as a verified quest-mismatch refusal. Fixed: `ReplaceWorld()` now raises a dedicated `QuestMismatchError` (a `SplitError` subclass); `validator.p5_quest_mismatch()` builds both split inputs first (failure there is FAIL), catches only `QuestMismatchError` around `ReplaceWorld()` (NOT RUN, "refusal verified"), and reports any other exception, or no refusal at all, as FAIL. Three regression tests added (failed Split on either side, non-quest errors from `ReplaceWorld()`, and the runner path); confirmed they fail against the previous catch-all logic. **29 unit tests OK; synthetic PASS 52 / FAIL 0 / NOT RUN 10; the two real saves re-run PASS 70 / FAIL 0 / NOT RUN 1.** Still no real Master Quest save validated.

### Correction (2026-11-30, third): speedrun/rando refusal by `fileType`

The TASK-004 review found that `derive_quest()` treated `isMasterQuest: true` as MQ even though speedrun-master saves also write it. Verified against the pinned source (Shipwright `ad4168a`, read-only): top-level integer `fileType` (`FileType` enum in `soh/soh/util.h`: 0 vanilla, 1 rando, 2 preset, 3 spoiler, 4 speedrun) is written from `IS_RANDO`/`IS_SPEEDRUN` and a missing key is loaded as vanilla. Fixed: `splitlib.unsupported_reason()` refuses every `fileType != 0` (and non-integers; and missing `fileType` + `randomizer` section as ambiguous); `Split()` raises `UnsupportedFileTypeError`; `derive_quest()` takes the container and refuses unsupported types first; `run_real()` reports unsupported files as NOT RUN "refusal verified" (FAIL if one would be split). Synthetic fixtures now use `fileType: 0` (they previously used the string `"vanilla"`, which real saves do not). The store model's temp suffix now matches the pin (`.temp`). 35 unit tests OK (6 new, confirmed to fail with the gate disabled); synthetic PASS 52 / FAIL 0 / NOT RUN 10; the two real saves PASS 70 / FAIL 0 / NOT RUN 1. Still no real MQ or speedrun save tested.

## TASK-004 plan revision 2 (2026-11-30)
`TASK-004_SAVE_MANAGER_PLAN.md` revised to incorporate the plan review (pinned-source facts, JSON-level codec, Python mapper + golden vectors first, RFC amendment requests A1–A4, copy/erase rules, preflight audits, durability APIs, fixtures policy, owner checklist). **Not approved; no Shipwright edits, builds or implementation.** RFC-001 and DECISIONS.md unchanged. TASK-003 tests re-run: 35 OK; synthetic PASS 52/FAIL 0/NOT RUN 10; real saves PASS 70/FAIL 0/NOT RUN 1.

## TASK-004 Checkpoint 1 — complete (2026-11-30), stopped for owner review
Read-only audit of the exact Shipwright pin `ad4168a4e46be941e51965c6b9ad7ad891310030` (verified `HEAD` of the scratch checkout). Report: `TASK-004_CHECKPOINT1_AUDIT.md`. Plan revision 3: `TASK-004_SAVE_MANAGER_PLAN.md` (records the A1 decision and 18-row checklist; only A1 is a recorded decision). A1 amendment proposal: `RFC-001_AMENDMENT_PROPOSAL_A1.md`; **RFC-001 and DECISIONS.md unedited.** No Shipwright edits, C++, builds or migration. Mask table and TASK-003 code untouched (35 tests unchanged). Platform sync APIs not verified. Next: owner review of F1–F6, A1/A5, checklist.

## TASK-004 Checkpoint 2 — complete (2026-12-01), stopped for owner review
Planning repo only; no Shipwright edits, C++, builds or migration. RFC-001 amendments A1/A3/A4/A5 applied and D-036 recorded (A2 deferred); plan revision 4 tightens F4 (immutable save requests), sync-commit ordering and F2 (failed load not playable); platform durability stays unverified (no claims).
- **Library:** `Split` requires base v4; `index` = position of `base` in sorted section-key order, sections always sorted; `Recombine` enforces A1 (`index`, `meta` without `data`, integer `meta.version`, unregistered version = version refusal); A5 `InconsistentError` (base beside world/player) refused in `Split`, `Recombine`, `ReplaceWorld`, mapper and store (file untouched, no `.bak`, no `.prev` fallback).
- **New:** `rfc_layout.py` (RFC s2 mapper, canonical bytes, id/time checks), exact P9 (23 fields, direct and via recombine), `sanitize.py`, `golden.py` + `make_golden.py` (9 accepted + 40 refusal vectors in `tools/golden/`), `maskheader.py` + `gen_mask_header.py` (`tools/generated/ootsplit_mask_table_v1.h`, regenerated bytes compared in tests; **not compiled**).
- **Results (see the Review corrections section for the final numbers):** 82 unit tests OK (with `OOT_REAL_SAVES_DIR` set the real-value scan also runs and passes); synthetic validator PASS 52 / FAIL 0 / NOT RUN 10; the two real vanilla saves PASS 70 / FAIL 0 / NOT RUN 1 (originals unchanged); `make_golden.py --check` and `gen_mask_header.py --check` up to date. Mutation checks (A5, index check, meta check, mapper fail-closed, unsorted index, v4 gate each disabled) each fail the suite.
- **Real-derived vectors:** originally held back pending owner review; the review is now complete and they are committed (see "Owner fixture review complete" below). Real saves are not in the repo.
- **Data note:** plan revision 2 (commits `655060d`, `1f3d21e`, already on `origin/main`) quoted one real `fileCreatedAt` value as an example. Current text no longer contains it; history was not rewritten (needs owner approval).
- **Remaining:** F1/F2 behaviors are plan text only; platform sync APIs unverified; real saves tested are early-game vanilla only (no MQ, no mid/late-game).

## Review corrections after Checkpoint 2 (2026-12-01)

- TASK-004 plan s5.B: the A5 sentence now says `base` beside `world`/`player` is refused and left untouched, never ignored.
- This file's status/boundary now reflect D-036 and Checkpoint 2 completion; Checkpoint 3 is not authorized.
- `check_ids` now runs inside `split_rfc` (on its output) and `recombine_rfc` (on its input), not only in the golden builder. Scope is `campaign.id`, `playerId`, `campaign.createdAt`, `updatedAt` (A3/A4); `sourcePlayerId` and `lastCampaignId` were not checked at that point (superseded by the hardening section below).
- `_only` now rejects non-objects, so malformed `world.flags`, `world.clock`, `player.claims`, `player.claims.flags` give `MapperError`.
- New tests: end-to-end id/timestamp refusals (split params and recombine input), malformed-object tests across from_rfc/recombine_rfc/to_rfc. 85 unit tests (was 82). 12 new golden refusal vectors (40 refusal + 9 accepted = 49; 59 files).
- Results: 85 tests OK (real-value scan also OK with `OOT_REAL_SAVES_DIR`); synthetic validator PASS 52 / FAIL 0 / NOT RUN 10; real saves PASS 70 / FAIL 0 / NOT RUN 1 (originals unchanged by hash); both staleness checks up to date.
- `real-a`/`real-b` and the real saves stay outside GitHub. History not rewritten. No Shipwright edits, C++, builds, or Checkpoint 3 work.

## Mapper hardening (2026-12-01)

- `ID128` is applied with `fullmatch`, so a valid 32-hex id followed by a newline (which `re.match` with `$` accepted) is refused. Regression test covers `\n`, `\r\n`, space and NUL, on the recombine and split paths.
- RFC-declared types are validated: `sourcePlayerId` must be a string; `lastCampaignId` must be a string or null. No 128-bit format is imposed on either (free-form strings, including the empty string, are accepted and round-trip).
- 6 new golden refusal vectors (2 trailing-newline, 2 `sourcePlayerId`, 2 `lastCampaignId`): 46 refusal + 9 accepted = 55 vectors, 65 files. 87 unit tests.
- Results: 87 tests OK (real-value scan OK with `OOT_REAL_SAVES_DIR`); synthetic validator PASS 52 / FAIL 0 / NOT RUN 10; real saves PASS 70 / FAIL 0 / NOT RUN 1 (originals unchanged by hash); both staleness checks up to date.
- No real-derived fixtures, Shipwright edits, C++, builds, or Checkpoint 3 work.

## Owner fixture review complete; real-derived vectors committed (2026-12-01)

- The owner reviewed and approved public inclusion of the four sanitized fixtures: `tools/golden/real-a.legacy.json`, `real-a.split.json`, `real-b.legacy.json`, `real-b.split.json`. They were added byte-for-byte as reviewed (SHA-256 unchanged). The original real saves remain local and are not in GitHub.
- `manifest.json` lists `real-a` (tag_n 101) and `real-b` (tag_n 102) as accepted vectors with origin `sanitized-real`. Totals: 11 accepted + 46 refusal = 57 vectors, 69 files.
- `golden.REAL_FIXTURES` pins the SHA-256 of each legacy file. `build_all` regenerates split, params and expectedMeta from the committed legacy and refuses (`RealFixtureError`) if a legacy file is missing, edited or non-canonical, so an edit is never silently regenerated. `make_golden.py --check` reports a stale split or manifest; `verify_dir()` re-checks both pairs (fresh split equals committed, recombine equals legacy, hashes, canonical form, float-free, expectedMeta).
- 5 new tests (92 total): totals and manifest entries, owner-approved hashes, fresh split and exact recombine for both pairs, verify_dir/staleness detection, refusal of an edited legacy.
- Still true: no real Master Quest save tested, no durability claim, no Shipwright edits, C++, builds, or Checkpoint 3 work.

## Verifier hardening (2026-12-01)

- `verify_dir()` now enforces the pinned `REAL_FIXTURES` legacy SHA-256 values directly from the files on disk, not only the manifest hashes. It also rejects a manifest that lacks an approved real vector, lists a `sanitized-real` vector that is not approved, or gives an approved id another origin.
- Regression test: a real legacy fixture is edited, its split regenerated, manifest hashes and `expectedMeta` updated; every manifest-based check passes, and `verify_dir()` still rejects it on the pinned hash (the test also shows the directory verifies clean if the pin is swapped, proving the pin is what catches it). Plus a test for unapproved/missing real vectors. 94 tests.
- The four approved fixture files are unchanged byte-for-byte. No Shipwright, C++, builds, or Checkpoint 3 work.

## Verifier hardening, entry binding (2026-12-01)

- For each approved `REAL_FIXTURES` id, `verify_dir()` now requires exactly one manifest entry that is an accepted `sanitized-real` split vector, with `legacy.file == "<id>.legacy.json"`, `split.file == "<id>.split.json"` and `params` equal to the deterministic approved params (`params_for(id, tag_n)` plus the quest derived from the pinned legacy). Redirected file references, the other fixture's files, altered or extra params, a changed kind/origin, and duplicate entries are all rejected.
- `verify_dir()` also reports (rather than raises) a `TypeError`/`AttributeError` from malformed params.
- Regression test covers 12 redirect/param/kind/duplicate mutations. 95 tests. Approved fixtures unchanged. No Shipwright, C++, builds, or Checkpoint 3 work.

## Checkpoint 3 complete: pure C++ ownership codec (2026-12-02)

- Shipwright branch `task-004-split-save`, base exactly `ad4168a4e46be941e51965c6b9ad7ad891310030`, result `3683b14ae0680361e3eb39cd8c0fc42b7b75c537` (pushed; `anchor-ios-networking` untouched at the pin). No merge, no PR.
- New files only, originally under `soh/save_codec/` and since moved to the top-level `save_codec/` (see the correction below); not wired in: `OwnershipCodec.h/.cpp`, the generated `ootsplit_mask_table_v1.h` (byte-identical copy, sha256 `c4986540957b2f601ca88891243b9e9097ae89d9deb146a5fb12b0833949d85b`), `tests/OwnershipCodecTest.cpp`, standalone `CMakeLists.txt`, `README.md`. `SaveManager.cpp` and everything else unchanged.
- Host tests (Linux x86_64) consume this repo's `tools/golden/` by path: all 57 vectors (11 accepted incl. both sanitized-real pairs, 46 refusal), split and recombine directions byte-identical to the Python output, all 7 refusal codes matched, file/manifest hashes and the pinned real-fixture hashes verified. Extra tests: unknown-field/U-bit preservation, input immutability, canonical-JSON edge cases, id/timestamp/type checks, malformed-object robustness (13,278 mutations, only controlled refusals), direct validator-form refusals.
- Results: 595 checks, 0 failed with g++ 13.3.0 (-O2) and clang++ 18.1.3 (-O2) with `-Wall -Wextra -Wpedantic -Werror`, and with ASan+UBSan (RelWithDebInfo). Not covered: startup metadata (P9), ReplaceWorld, derive_created_at, floats/numbers beyond 64 bits, other platforms/compilers. Documented deviation: C++ requires exact integer section/schema/mask versions (Python `==` also accepts `true`/`1.0`).
- Stopped for owner review before Checkpoint 4.

### Checkpoint 3 finishing fix (2026-12-02)

- `Merge()` looked up object keys with `it.key().c_str()`, which truncates keys containing embedded NUL bytes; it now uses the exact `std::string`. Regression test `EmbeddedNulAndPrefixKeys` adds 2032 NUL/shared-prefix sibling keys (and `""`, `"\\0"`, `"a"`, `"a\\0"`, `"a\\0b"`, `"a\\0c"`) across all 11 accepted vectors; it fails against the old code and passes now.
- Shipwright `task-004-split-save` is now at `a67f9237465c751b5583a4c268622ffe0c09ddb7` (previous `3683b14`). 2396 checks, 0 failed: g++ 13.3.0, clang++ 18.1.3, and ASan+UBSan; all 57 golden vectors pass and the approved fixtures are unchanged. Checkpoint 3 remains COMPLETE and awaiting owner review; no Checkpoint 4 work.

### Checkpoint 3 correction: codec moved out of `soh/` (2026-12-02, owner review)

- The standalone codec directory is now top-level `save_codec/` (was `soh/save_codec/`), commit `e70479294e58a316c932003ba4df77c6b09c3596` on `task-004-split-save` (pure `git mv` plus path/comment updates; no code change). Build: `cmake -S save_codec -B /tmp/save_codec_build -DOOT_GOLDEN_DIR=<oot-coop-planning>/tools/golden`.
- Correction to the earlier record, which said the original directory was "outside the game build's globs". Pinned `soh/CMakeLists.txt` line 137 globs `"soh/*.c" "soh/*.cpp" "soh/*.h" "soh/*.hpp"` relative to `soh/`, i.e. `soh/soh/**`. I reproduced that exact glob in a configure probe over a mirror of the repo file layout: it listed 743 entries and matched none of the codec files at `soh/save_codec/` (the owner's concern was that it matched). Whether or not the original placement was actually matched, the claim depended on reading that glob correctly, so the directory was moved outside `soh/` entirely: no `soh/` glob can reach it. A same-layout probe after the move also finds 0 matches. Neither CMake file, SaveManager nor any game code was edited, and no full-game build was run.
- Re-run after the move: g++ 13.3.0 and clang++ 18.1.3 (-O2, -Wall -Wextra -Wpedantic -Werror) and ASan+UBSan all pass 2396 checks, 0 failed; all 57 golden vectors pass; the four approved fixtures keep their hashes. Checkpoint 3 remains COMPLETE and awaiting owner review; no Checkpoint 4 work.

## Checkpoint 3 accepted (2026-12-03, D-038)

- Owner accepted Checkpoint 3 at Shipwright `task-004-split-save` head `e70479294e58a316c932003ba4df77c6b09c3596` (base `ad4168a4e46be941e51965c6b9ad7ad891310030`). The codec is in top-level `save_codec/` (not `soh/save_codec/`). Next: owner review of the read-only Checkpoint 4 plan.

## Checkpoint 4 plan decisions approved (2026-12-03, D-040)

- Owner approved D1–D7: restore the pre-`InitFile` snapshot; `Unsupported` = per D-041 (amends D2): split form with present nonzero/malformed `fileType`, or absent `fileType` beside a `randomizer` section; explicit `fileType` 0 stays vanilla whatever sections it has (legacy rando/speedrun unchanged); unknown top-level `version` refused untouched; existing unloadable slots protected from new-game overwrite and copy-target selection; split slots read-only until Checkpoint 5; corrupt split saves refused untouched (no quarantine until the recovery chain); the owner does the full-game build and game-side verification while Claude runs only Linux host tests.
- This approval does not start implementation. D-039's multi-participant WorldState merge is a separate future feature and is not part of Checkpoint 4. Next gate: owner go-ahead to start Checkpoint 4 step 1 (`save_codec` classifier, metadata extractor and host tests).

## Checkpoint 4 Step 1 implemented; D2 amended (2026-12-04, D-041)

- Step 1 (owner-authorized 2026-12-03): `save_codec/` gains `SlotClassifier`, `SlotMeta`, `StagedLoad.h` and `tests/SlotClassifierTest.cpp`; commit `398f725e667bf5f9b77cfd3f12633b8864dd34ec` on `task-004-split-save`. Host tests: existing suite 2396 checks and new suite 12,672 checks, 0 failed under g++ 13.3.0, clang++ 18.1.3 and ASan+UBSan. No game-side file touched; no full-game build.
- Finding: the pinned vanilla writer/golden vectors make section presence an unreliable discriminator (synthetic split vectors carry a `speedrun` section; the pinned SaveManager documents old vanilla saves with randomizer sections), so D-041 amends D2: explicit integer `fileType` 0 is authoritative; present nonzero/malformed `fileType` is Unsupported; absent `fileType` beside a `randomizer` section is a conservative Unsupported; legacy rando/speedrun stay Legacy. The logic already matched; Shipwright comments/README were corrected in `da21de9646b4c472d1f70ab33e8fdae5c81bb61a` (the earlier claim that every vanilla split file has a speedrun section was wrong: the sanitized-real vectors have none).
- Next gate: owner acceptance of Step 1, then separate approval for Step 2.

## Step 1 review cleanup (2026-12-04)
- Owner review of Step 1 found no implementation or scope problems. Tests strengthened (tests only, no logic change; Shipwright `a1bc60ad1941a31059c9d5ee7d9fe9394db6f1d3`): randomizer/speedrun sections survive recombination unchanged under integer `fileType` 0, and a float `fileType` 0.0 is Unsupported. g++ host tests: existing suite 2396 checks and slot suite 12,719 checks, 0 failed. Status statements corrected; Steps 2–7 unauthorized.

## Owner build and runtime verification — recorded 2026-12-13

- The owner completed native full-game builds and launches at the exact feature-branch head on CachyOS x86_64 and a 2019 Intel MacBook Pro (macOS x86_64). This supersedes the pending-build caveats in the dated Step 7 acceptance record, while preserving those records as accurate-at-the-time history.
- CachyOS manual tests: transferred vanilla legacy save loaded; a change was saved; game closed/reopened; save reloaded successfully. A new save was also created in a different empty slot without damaging the transferred legacy save. Save duration subjectively seemed slightly longer than normal, but completed and was not benchmarked.
- The owner reports Anchor connectivity/synchronization between CachyOS and Intel macOS worked. Exact test details (host direction, reconnect, player count, events) were not captured; treat this as a smoke test, not exhaustive compatibility certification.
- `global.sav` contains only audio, Z-targeting and language settings. Other application settings are stored separately; the transfer observation was expected behavior, not a bug.
- Copy, delete and pause-menu Reset / Return to Spawn are still untested/not reported. No corrupt-save destructive testing, split-save writer/migration, Windows, Apple Silicon, iOS or iPadOS tests were performed in this verification record.
- See [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) for commands, toolchain details, caveats, test statuses and exact next steps. CachyOS repository directory was not captured; MacBook repository path is `~/Projects/Shipwright-coop`.
- **Next action:** owner review of [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md). The RFC is not Approved and does not authorize implementation. The optional CachyOS copy/delete/Reset smoke tests remain outstanding. Do not begin Checkpoint 5, D-039 implementation, merge or PR without explicit authorization.


## D-039 design checkpoint — 2026-12-13

- Owner-approved policy decisions are recorded in D-053–D-062. D-012 is amended to area-specific shared clocks; the Sun's Song affects only the current area; age remains campaign-wide, with a group transition intended at the Temple of Time. Empty-area and between-session clock behavior remains normal SoH behavior without a new background clock system.
- Water Temple water level is shared and treated as one mutually exclusive state. Partial dungeon progression must merge by individual shared milestones, not only a dungeon-completion boolean.
- A participant who declines is excluded and triggers recalculation; remaining participants must accept the recalculated result. Required unresolved conflicts block session startup. Revisions identify accepted campaign generations; sourcePlayerId identifies the coordinator/publisher, while contributors are recorded separately.
- Draft RFC: [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md). Remaining technical work includes gameplay-area identity/time representation, source-verified partial dungeon milestone mapping, and exact conflict/preview UX.
- **Design-only:** no Shipwright changes, merge engine, Anchor protocol changes, SaveManager writes, Checkpoint 5, full-game builds, merge or PR are authorized by this checkpoint.

## D-039 design checkpoint — 2026-12-13 (continued)

- D-060: participants should try to agree on mutable shared-world conflicts; if they cannot, the current Anchor session admin makes the final field-specific decision. The admin does not become an authoritative whole-save source.
- D-061: a campaign age-change initiated at the Temple of Time prompts connected participants elsewhere to magically teleport there. Accepting bypasses normal requirements; declining or ignoring the prompt leaves the participant in place and does not block the campaign-wide age change.
- D-062: campaigns have human-readable names. Cross-campaign merge/import is a separate explicit flow naming source and destination, warning that shared progress may change in the other campaign, and preserving an untouched, separately selectable backup of the original.
- Same-campaign snapshots with lower revisions remain valid merge inputs; do not discard unique progress solely due to age/revision. Offline participants contribute when they return and join a later reconciliation.
- Source review at pinned Shipwright revision 477696e33992be6fd1ae50c1c72e47cd55c8d488 established five explicit scene-variant families and confirmed that broad switch/clear flag merging is unsafe. A new [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md) inventories all 101 retail scene-table entries and explains the 93 provisional scene-level buckets as 101 − 13 + 5: the five variant families contain 13 original scene IDs and collapse into five logical-area buckets. This is not the final area map: reused multi-room scenes (especially Grottos) may contain separate physical area instances, and room/layer TIME_SETTINGS values have not been extracted. Remaining evidence work is spawn-to-room/room-connectivity mapping, exhaustive room-header and reachable alternate-header extraction, effective clock-behavior calculation under SoH handler semantics, rate compatibility, exact area-clock/schema resume behavior, per-dungeon puzzle milestone IDs, the long-term schema/mask placement of `totalDays`, provenance/digest, and campaign-name/backup storage. RFC-002 remains Needs review; no player-facing policy question is currently blocking owner review.
- **Design-only:** no Shipwright changes, merge engine, Anchor protocol changes, SaveManager writes, Checkpoint 5, full-game builds, merge or PR are authorized by this checkpoint.


## RFC-002 Step 3 owner decision — replicated backup and recovery fallback (D-070, 2026-12-14)

- Owner selected a primary coordinator with one designated durable backup as the normal live-session arrangement. Critical shared events require durable persistence by both primary and backup before official commit/broadcast; this amends D-034 only for one designated backup acknowledgement, not an all-participant quorum. Other participant mirrors remain asynchronous.
- If the backup is lost, try another fully caught-up participant. If none is eligible, continue in clearly indicated degraded-durability mode under the original D-034 primary-only durability rule; lack of a backup alone does not freeze gameplay.
- If the primary fails, fence its old coordinator term and promote only a replica that proves the relay's last accepted sessionSequence/digest, has no gap, and durably flushes before promotion.
- If no safe replica exists, use the best verifiable durable checkpoint, roll mutable state back where later changes are unverified, and use D-039 field-specific reconciliation to salvage valid monotonic progress from every eligible compatible participant save. If no common checkpoint can be established, use full D-039 reconciliation, with D-060 for remaining mutable conflicts. Never select one whole save or the newest/highest revision; preserve PlayerState and local U/T; start a new session epoch.
- No separate whole-save admin recovery popup is planned; reuse D-039/D-060 flows. The owner-facing pause-vs-recovery question is resolved.
- Remaining technical design: backup eligibility/replacement, event durability/ack order and idempotency, checkpoint verification/retention, catch-up tail and coordinatorTerm fencing, degraded-mode signalling, snapshot limits, event-ID outcome retention, clock cadence and D-068 grace-period handling.
- This is a design decision only. No Shipwright source, Anchor protocol, HarkinianPad integration, build, or runtime behavior was changed or authorized.


## RFC-004 technical design checkpoint — 2026-12-14

- Started the canonical event/replica durability work as [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md), status Draft, separate from RFC-002's scene/area catalogue.
- Rechecked source heads: Shipwright HarkinianPad branch anchor-ios-networking at ad4168a4e46be941e51965c6b9ad7ad891310030; Anchor relay main at 55971905898c5716d9e14896034b02d676eeda36. The RFC records current source constraints: legacy whole-SaveContext Team.state, in-memory 512-entry relay team queue that drops oldest entries, 256-entry client send queue, no durable relay state, and no existing coordinator-term/sequence/backup-ack control plane. Shipwright's current TCP send path does not itself provide a durable application acknowledgement.
- Draft proposes deterministic backup eligibility/selection, full-snapshot replica identity, primary+backup durable critical-event acknowledgement, idempotent retries and committed-but-not-published replay, asynchronous noncritical mirroring under D-034, replacement/degraded mode, fenced failover, exact two-device checkpoint identity/digest matching, and D-039/D-060 fallback.
- The relay remains volatile transport/control metadata only; no campaign data or PlayerState is moved to it or to another participant. No event journal is introduced; D-034 full atomic snapshots plus verified .prev remain the storage direction.
- **Next action:** owner review of RFC-004's proposed state machine/failure cases, then resolve remaining identity/digest, timeout, tail-retention, snapshot-size, event-classification, and presentation details. No Shipwright source, Anchor protocol, HarkinianPad integration, SaveManager write, build, merge, or PR is authorized.


## RFC-004 mixed-event atomicity resolved — 2026-12-14

- Solved the open D-034 case where a critical event changes one participant's PlayerState while another participant is primary coordinator. RFC-004 §5.1.1–§5.1.2 now specifies an event-origin local durable PREPARED record, primary/backup canonical WorldState commit certificate, and idempotent local finalization on receipt/reconnect.
- The origin's PlayerState delta never leaves its device. The origin prepare is required only for the participant whose PlayerState changes; it is not a general participant mirror acknowledgement or all-player quorum. If the origin is primary or backup, its own PlayerState and WorldState are finalized in one local atomic snapshot. If it is another participant, the durable prepared delta is finalized with its local canonical WorldState mirror after the certificate is recovered.
- Failure cases cover origin crash before/after prepare, primary/backup loss before/after commit, missed acknowledgements, disconnected origin, and idempotent local finalization. Unproven pending personal data is never treated as committed during D-039 recovery.
- **Decision impact:** no change to D-034 or D-070 is required or made. This is a technical protocol clarification. No source, Anchor wire protocol, build, or runtime implementation is authorized.
- **Next action:** owner review of RFC-004's revised critical mixed-event transaction flow. Other open RFC-004 details remain: exact digest encoding, event criticality, timeout/failure detection, relay tail retention, snapshot sizing, outcome compaction, and degraded-mode presentation.


## RFC-004 initial coordinator designation researched — 2026-12-14

- Verified that D-034 names the runtime event coordinator but does not designate the initial coordinator. D-039 establishes the correct boundary: only after every remaining participant's compatible WorldState contribution is merged, required mutable conflicts are resolved, and the remaining participants accept the final result does a canonical live session exist.
- Added a deterministic technical proposal to RFC-004 §4.1: the participant initiating and successfully completing that final D-039 merge becomes initial primary; the live epoch begins with coordinatorTerm 1 and baseline sessionSequence 0. First accepted live mutation is sequence 1. This grants no whole-save or conflict authority.
- If the initiator leaves or cannot persist the accepted merged baseline before epoch establishment, abort the incomplete startup and restart D-039 with a remaining participant. The Anchor admin remains separate and retains only D-060 tie-break authority. An existing live session does not re-elect on ordinary reconnect.
- **Status:** source/document review complete; this is a technical default awaiting owner review, not an amendment to D-034/D-039/D-060/D-070. No implementation or protocol changes.
- **Next action:** owner review of the proposed initial-primary rule, then continue with deterministic roster/backup selection details.


## RFC-004 stable participant identity and backup selection — 2026-12-14

- Source audit confirms A4's existing player.playerId is a random 128-bit ID per save file, stable for that file and regenerated by the supported save-copy operation. Anchor's current clientId is a 32-bit transport/reconnect ID stored in a console variable and is not in the save schema; the existing handshake does not send playerId. Relay client/room/team state is in-memory.
- RFC-004 §4.2–§4.3 now proposes mapping the save's playerId to opaque network participantId (scoped by campaignId/sessionEpoch); no extra persistent ID or join ordinal is needed. Candidate backup IDs are sorted ascending by raw 128-bit value. Names, Anchor clientId, admin status, revisions, and timestamps are not selection criteria.
- Duplicate simultaneous participantId bindings are rejected; genuine reconnects fence the old connection and advance connectionGeneration. A save-slot identity change leaves the old membership and uses the normal D-039 join flow.
- A healthy backup is retained without preemption. On loss/ineligibility, the relay revokes its assignment and advances backupAssignmentGeneration; the session runs visibly degraded while a replacement catches up and durably verifies the exact current watermark/digest. A returning former backup cannot reclaim/preempt and must complete fresh synchronization/readiness.
- **Status:** source-informed technical proposal; no owner decision or schema change needed. D-036/A4, D-039, D-060 and D-070 remain unchanged. No source, Anchor protocol, build, or runtime changes.
- **Next action:** owner review of identity/selection/replacement details in RFC-004 §4.2–§4.3; then proceed to the exact canonical digest encoding and cross-platform test-vector proposal.


## RFC-004 digest proposal and pre-implementation review gate — 2026-12-14

- Proposed deterministic digest: RFC 8785 JCS over an explicit semantic WorldState projection, then SHA-256 with a versioned domain prefix. Projection excludes revision/sourcePlayerId/updatedAt, campaign creation timestamp, coordinator/backup/transport metadata, and all PlayerState/U/T. Skulltula lock is represented by locked/unlocked semantics, not the revision number.
- The semantic projection's final full field list and full WorldState golden vectors remain open until RFC-001/RFC-002 settle active area-clock and milestone schemas. Primitive JCS/SHA vectors are documented in RFC-004 §3.1. Cross-platform SHA provider choice needs a dependency audit; no provider/dependency was selected.
- Added D-071: once design reaches a sensible stopping point, Claude must independently assess feasibility and realistic implementation complexity before any co-op implementation/protocol/build task begins. Claude's review is advisory; owner approval remains required.
- **Next action:** continue RFC-004's event criticality classification (especially area-clock and mixed PlayerState/WorldState behavior) while tracking RFC-002 schema dependencies. Do not start implementation. At a review-ready design checkpoint, prepare the Claude feasibility review packet and stop for its findings before any implementation authorization.


## RFC-004 event criticality matrix — 2026-12-14

- Added proposed §5.4 classification based on actual state effects: P-critical local claim; W-critical shared claim/milestone; mixed-critical W+P transaction; W-batchable state; and local/transient/unsynchronized state.
- D-031 category-A rewards are local P-critical unless a separate shared effect is part of the same logical action. Category-B globally consumed pickups are normally mixed because the location is W while the award belongs to the collector. Key spend/shared door is explicitly mixed per D-034. D-019/D-064 shared completion milestone is separate from each personal reward claim.
- First Skulltula claim is mixed due to D-028 mode lock; shared mode claims are mixed (global consumed location + personal token); subsequent individual-mode claims are local P-critical. D-061 campaign age transition is proposed W-critical; optional teleport remains separate participant-local behavior.
- Active area clocks and verified mutable door/switch/map state are proposed W-batchable. Clock updates remain in D-069 order but coalesce for durable writes within 30 seconds; last-occupant clock removal flushes on scene exit, and pending batch state must be included through the prior sequence in the next critical snapshot.
- D-020 boss health/phase updates remain a review boundary for RFC-006; proposed default is sequenced runtime/noncritical updates, with boss defeat milestone W-critical. U/T and raw unverified flags cannot be synced.
- Added required failure tests for local-only claims, mixed actions, batch flushes, critical barriers, and U/T isolation. No owner decisions or source files changed.
- **Next action:** source-check the remaining event-to-field mappings and then define acknowledgement/retry and coordinator/backup failure-detection timeouts. Claude feasibility review remains mandatory before any implementation.

- Clarified RFC-004 §5.1: a P-only critical reward is durably committed locally and does not require the shared coordinator/backup path; §5.1 primary/backup flow is for critical WorldState events, with optional origin PREPARED when PlayerState also changes.


## RFC-004 acknowledgement and role-liveness timeout proposal — 2026-12-14

- Audited pinned Shipwright/Anchor source: current Anchor HEARTBEAT is outbound-only at 30-second intervals and does not require a game-thread response; Shipwright's base send path ignores SDLNet_TCP_Send's return; relay socket writes have a 10-second deadline/256 queue; relay room inactivity cleanup is five minutes and is not leader detection.
- Added RFC-004 §5.5 proposed initial values: critical remote durable ACK soft/retry/hard at 5/10/15 seconds (same event identity on retry); role PING every 10 seconds, unavailable after 3 missed game-thread PONGs/30 seconds; TCP failure is immediate; D-034 noncritical writes retain 30-second maximum; D-068 occupancy grace remains separate.
- Specified mixed-event origin PREPARED delivery timeout as unknown (retain local pending record; resolve by eventId, never auto-abort on a lost reply), backup timeout -> assignment revocation + degraded primary-only path where permitted, stale-generation ack rejection, and PONG's limitation (liveness only, never storage proof).
- Snapshot catch-up has a separate progress-based deadline; final timer values await Windows/Linux/macOS/iOS/iPadOS measurements. No source, protocol, dependency, build, or runtime changes.
- **Next action:** define bounded relay catch-up-tail retention/overflow behavior and event-outcome retention/compaction, then revisit a coherent review-ready design stopping point for the mandatory Claude review before implementation.

- **Timeout-flow correction:** loss of the primary's receipt for an origin PREPARED notice is an unknown delivery outcome, not an automatic abort. The origin retains its private pending record, retries/queries by eventId, and clears/applies only on an authoritative outcome. The primary can commit only if the notice was actually received and validated.


## RFC-004 bounded tail and outcome retention — 2026-12-14

- Added §3.3 relay tail proposal: 512 accepted canonical events, 4 MiB encoded payload bytes, and 120 seconds per team (provisional); retain a verifiable contiguous sequence/digest range, evict only whole prefixes while atomically advancing floor metadata, and mark gaps explicitly.
- Oversized/unretained events may be relayed under the existing packet ceiling but invalidate catch-up for candidates missing them. Resync overflow/expiry => explicit abort + fresh snapshot; primary-loss candidate with a gap/baseline below tail floor => refuse promotion and invoke D-070 checkpoint/D-039 fallback. Relay restart clears tail; it is never durable recovery.
- Added §3.2 bounded event outcomes: exact in-flight/unresolved terminal result pinned until origin receipt/finalization; max one unresolved critical shared outcome per origin; W-only origin ACK uses EVENT_OUTCOME_RECEIVED; mixed event uses local finalization ACK. Recent cache: 256 outcomes or 120 seconds, whichever first. Sequence watermark prevents an old assigned sequence replay after compaction.
- Added 10 tail/outcome failure tests. Hard aggregate memory cap still depends on final max session roster; the four-player test requirement is not interpreted as a four-player limit.
- **Next action:** examine snapshot chunking/size and concurrent resync limits, then degraded-mode status/UX. Claude's D-071 feasibility review remains required before implementation.

- The hard per-team/global memory budget still depends on the undecided maximum participant count; the four-player test is not assumed to be the limit. The outstanding OPEN_QUESTIONS items now focus on measurement/tuning and the separate snapshot transfer sizing task.


## RFC-004 snapshot chunking and resync concurrency — 2026-12-14

- Historical snapshot-transfer proposal (superseded by the D-071 reconciliation below): 4 MiB max canonical WorldState snapshot; 64 KiB raw JSON/base64 chunks (64 max); four-chunk sliding window; two concurrent transfers/team; one inbound transfer/participant; max 512 KiB relay in-flight chunk bytes/team; 30-second no-progress and 120-second absolute deadline. The revised RFC-004 no longer specifies chunked transfer.
- Snapshot envelope binds transferId, campaignId/sessionEpoch, compatibility, sequence W, semanticDigest, total length and separate full-payload digest. Per-chunk offset/index/length/hash validation and idempotent ACKs; exact chunk retry at 5/10 seconds, abort at 15 seconds.
- Stage snapshot and W+1..K tail without exposing intermediate state; validate full transfer digest, semantic digest, contiguous sequence and completion K; apply one atomic WorldState-only swap preserving recipient PlayerState/U/T. Distinguish SNAPSHOT_RECEIVED, RESYNC_APPLIED, and durable BACKUP_READY.
- Historical transfer details from the superseded chunked design: two transfer slots/team, RESYNC_BUSY with bounded 2/4/8-second retry, backup replacement priority, and bounded staged-transfer cleanup. These are not requirements of the revised latest-full-snapshot approach.
- Source-audit prerequisite: current Shipwright Network::SendDataToRemote() performs one SDLNet_TCP_Send and ignores the return count. TCP partial writes must be handled/tested before chunk framing is reliable. No source/protocol implementation made.
- **Next action:** define degraded-durability user-visible status and recovery transitions, then decide whether the RFCs are sufficiently review-ready to prepare Claude's D-071 independent feasibility packet. Snapshot sizes, limits and timers remain provisional pending measurement.


## RFC-004 degraded-durability and recovery UX — 2026-12-14

- Added proposed §7.4 player-facing states: **Protected**, **Reduced protection**, and **Restoring protection**, separate from **Switching coordinator**, **Recovering shared world**, and per-action pending/unknown/failed save outcomes.
- Backup loss alone does not freeze normal gameplay. The primary continues D-034 durable-before-broadcast critical writes in visibly degraded mode. A replacement is not protected until exact-current `BACKUP_READY` durable write/read-back verification.
- Primary loss fences the old term and gates new shared events during promotion. Even after safe promotion, status remains reduced until a second device is ready. If no replica proves the accepted watermark, shared gameplay pauses for checkpoint/D-039 recovery.
- Recovery uses a common verified checkpoint where available, D-039 all-eligible-participant field-specific reconciliation, D-060 only for unresolved mutable W ties, and the existing D-023 per-participant review. No whole-save winner/picker is introduced; P/U/T remain local.
- Added failure tests 45–53 for visibility, transitions, degraded gameplay, coordinator promotion, recovery, per-action ambiguity, and reconnect separation. Updated OPEN_QUESTIONS, SESSION_STATE_MODEL, FEATURE_RFCS, and CONVERSATION_LOG. No owner decisions or source/protocol/build/runtime code changed.
- **Next action:** assemble the D-071 Claude independent feasibility/realism review packet from the current RFCs, source pins, build matrix, and owner test evidence; stop for Claude's report and owner review before any implementation or further protocol/build work.


## D-071 independent feasibility-review checkpoint — 2026-12-14

- **Review packet prepared:** [CLAUDE_FEASIBILITY_REVIEW_PACKET.md](CLAUDE_FEASIBILITY_REVIEW_PACKET.md). It consolidates D-001/D-034/D-039/D-059–D-071 constraints, RFC-001/RFC-002/RFC-004 architecture, source paths and recorded pins, build matrix, actual owner test evidence, known source constraints, suspected pin-integrity issue, major crash-consistency questions, and a required categorized Claude report.
- **Review subsequently completed:** see [CLAUDE_FEASIBILITY_REVIEW_REPORT.md](CLAUDE_FEASIBILITY_REVIEW_REPORT.md) at commit ee90fc6d8ca687f92528449e0353c4ce3dd4ca6c. Claude's review was advisory; nothing was built or run.
- **Source-pin correction from the review:** HarkinianPad's actual sources.lock.json contains the valid 40-character Shipwright commit ad4168a4e46be941e51965c6b9ad7ad891310030; GitHub resolves it. The malformed 41-character value was a planning-document typo, not a lockfile problem. The Torch pin is also a valid full commit. The incorrect Shipwright pin was corrected in CURRENT_TASK.md, RFC-002's scene/area catalogue, and RFC-004.
- **Boundary:** this is a read-only independent review gate under D-071. No source/protocol/build/implementation work is authorized. Existing TASK-004 Checkpoint 5 and D-039 merge remain unauthorized.
- **Historical next action (completed):** run the read-only Claude review and return its findings. This was completed by report commit ee90fc6d8ca687f92528449e0353c4ce3dd4ca6c; the current follow-up is the design-only reconciliation recorded below.


## D-071 — Claude feasibility review received — 2026-12-14

- **Report:** [CLAUDE_FEASIBILITY_REVIEW_REPORT.md](CLAUDE_FEASIBILITY_REVIEW_REPORT.md) · [review commit](https://github.com/PCMan369/oot-coop-planning/commit/ee90fc6d8ca687f92528449e0353c4ce3dd4ca6c).
- **Verdict (at the 2026-12-14 review checkpoint):** feasible with prerequisites and design changes; RFC-004 should not be implemented as then drafted. The review was advisory. The subsequent D-072 owner disposition is the current policy record.
- **Main blockers:** modified relay hosting/authority is not planned; mixed WorldState/PlayerState events lack recoverable claim/outcome identity; the durable split-save writer and recovery path are not complete; iOS and desktop are not yet on one verified co-op source revision; gameplay pickup/key paths have not been proven safe under delayed durability.
- **Owner review status:** considered by the owner; D-072 records the accepted policy choices and the narrow D-070 in-flight exception. The report remains advisory. No protocol/source implementation, build, or gameplay task is authorized.
- **Source-pin correction:** HarkinianPad's `sources.lock.json` at `e0d0b63e59340627034c7ae11ae8e840a30bed34` correctly pins Shipwright `ad4168a4e46be941e51965c6b9ad7ad891310030`; the commit resolves on GitHub. The malformed 41-character planning-document reference was corrected in `CURRENT_TASK.md`, RFC-002's scene/area catalogue, RFC-004, and the conversation log. The original Claude packet preserves the mistaken observation with a post-review erratum.


## D-071 follow-up — RFC-004 design reconciliation — 2026-12-14

- **Revised RFC:** [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md). Its initial D-072 addendum is at df95c7fca0a3422d73c00cc189917b4eed72417c; current operative-section/simulator reconciliation is at [1cfd82e](https://github.com/PCMan369/oot-coop-planning/commit/1cfd82eff10bc5553c33588762d29f28606be8f7).
- **Transaction-recovery direction (initial summary, superseded by D-072):** new co-op globally consumed claims carry permanent claimant/event identities as a set; full WorldState snapshots carry the generic `pendingCriticalEvents` ledger for W-only and mixed outcomes. The origin confirms local P+W finalization; PREPARED alone never proves commitment. An ambiguous backup ACK remains IN_DOUBT by default, with only D-072's exact durable primary-candidate roll-forward exception after backup-assignment fencing.
- **Crash-state validation:** RFC-004 §10 now defines a deterministic host-only simulator model, safety invariants, and crash/fault matrix. This is a design specification only; no simulator code was written or run.
- **Replication simplification:** RFC-004 now proposes one volatile latest complete canonical WorldState snapshot per relay team instead of a retained event tail and chunked snapshot-plus-tail transfer. A one-message 1 MiB canonical payload cap is provisional until finalized worst-case fixtures are measured. D-069 sequence ordering and D-070 exact durable promotion requirements remain.
- **Owner decisions at the first review checkpoint (historical; superseded by D-072):** category-B low-value pickups remain critical and automatic failover remains in the complete-design target. D-072 later approved a narrow D-070 in-flight exception: primary may roll forward only its exact already-durable candidate after revoking/fencing the backup assignment. D-072 also approved the A9 schema direction, but no save-code fields are implemented; exact encoding/version/migration remain technical work.
- **Related docs synchronized:** RFC-002_SCENE_AREA_CATALOG.md (D-072 cache-loss alignment commit df820da0b19495809e5de5ca128441c776883823), OPEN_QUESTIONS.md, FEATURE_RFCS.md, and SESSION_STATE_MODEL.md (A9 link update: 7ec19f24012fd1feb5627dc49b66e011e2c84ad9) were aligned with the latest-snapshot design. Confirmed bad source-pin references were corrected in the active RFC-002/RFC-004 documents.
- **Boundary:** design/documentation only. No Shipwright, Anchor, HarkinianPad, source, wire protocol, build, runtime, or simulator implementation changes. TASK-004 Checkpoint 5, D-039 implementation, and co-op implementation remain unauthorized.
- **Historical next action (completed):** owner review of RFC-004 and A9. The dispositions are recorded in D-072, and the relevant RFCs/handoff were reconciled. The next candidate task is the host-only simulator, which still needs separate explicit authorization.

- **Schema proposal:** [RFC-001 A9 — Claim Ownership and Mixed-Event Recovery Metadata](RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md). The initial D-072 schema-direction addendum is at 0be81f23b808e70698bb9748ba1cd507639ba47b; operative claim-set/ledger/recovery wording was cleaned up at [7ace3a6](https://github.com/PCMan369/oot-coop-planning/commit/7ace3a6aaafc53776ae277c3f525c4b2841db39e). D-072 approves the schema direction, but no save-code fields are implemented; exact encoding/version/migration remain technical work.
- **Latest timeout/backup-loss rule (supersedes the earlier summary):** an unknown backup ACK remains IN_DOUBT by default. D-072 allows primary-only roll-forward only when the exact candidate was already durably prepared on the primary and the old backup assignment is revoked/fenced; absent that proof, use D-070 recovery. Current operative wording is in RFC-004 commit [1cfd82e](https://github.com/PCMan369/oot-coop-planning/commit/1cfd82eff10bc5553c33588762d29f28606be8f7).

## D-072 R2 reconciliation checkpoint — 2026-12-15

The owner-approved dispositions are in DECISIONS.md D-072. Planning updates:
- D-072 decision record: [b851735](https://github.com/PCMan369/oot-coop-planning/commit/b8517353a1553cc6c6915f80d493c82bf845922f)
- RFC-004 original D-072 addendum: [df95c7f](https://github.com/PCMan369/oot-coop-planning/commit/df95c7fca0a3422d73c00cc189917b4eed72417c); final operative-rule/simulator alignment: [07a698d](https://github.com/PCMan369/oot-coop-planning/commit/07a698def817c099dc5d59789a7cfcc4fa235981); H+1 promotion/UX consistency: [5e64bec](https://github.com/PCMan369/oot-coop-planning/commit/5e64bec868e432bfda55a5ff8d2bad8bf9d5c0c6)
- A9 schema direction: [0be81f2](https://github.com/PCMan369/oot-coop-planning/commit/0be81f23b808e70698bb9748ba1cd507639ba47b); direct original-section and resource-scope cleanup: [478962b](https://github.com/PCMan369/oot-coop-planning/commit/478962bc174d8facab20a54a282d8468ea00a32c)
- RFC-002 cache-loss alignment: [df820da](https://github.com/PCMan369/oot-coop-planning/commit/df820da0b19495809e5de5ca128441c776883823)
- Open questions/session model/index/context/README/chronology and roadmap/handoff were synchronized in the subsequent planning commits; see their latest `main` versions.

**Next exact action:** stop at this simulator-ready design checkpoint. Do not start the simulator or any source/protocol/build task until the owner explicitly authorizes that task. On authorization, first implement only the host-side deterministic simulator and run the RFC-004 §13.9 matrix; report safety and conditional-liveness results before proceeding to TASK-004 writer/recovery or gameplay/network work.


## 2026-12-15 — Host-only deterministic simulator completed

- Implemented the RFC-004 §§10/13 host-only simulator and all 56 named scenarios. Verification: 56/56 scenarios and 18/18 simulator-specific unit tests pass; Python compilation passes.
- Detailed run commands, safety/conditional-liveness interpretation, and model limits are in [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md).
- The existing save-validator suite, real saves, actual filesystem durability, gameplay hooks, real network/relay, platform lifecycle, and production integrations were not tested or changed. These remain later separately authorized work.

## 2026-12-17 — TASK-004 Checkpoint 5 verification and review

- Current Shipwright source tip: `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`, 14 commits ahead of the accepted Checkpoint 4 baseline. C5 remains WIP, not accepted; no PR or merge.
- Owner-run CachyOS CTest at `63388ae9ebfad9a675e8691e772124c80cd6a794`: **4/4 passed**, including codec and slot golden suites, save-write gate, and atomic-file tests (16.14 seconds total).
- Follow-up source review fixed a load-refusal race: `PrepareLoad()` now publishes non-OK status while holding `saveMtx`; `Save_LoadFile()` no longer writes refusal status outside the lock. Current code commits: `a3f3f7f`, `eee6f0f`, `a5bc9ce`.
- Owner-run syntax compilation at exact source tip `a5bc9ce7c1d4b4159d04781c70f1b869d2ffb087`: **28/28 translation units passed** with GCC 16.2.1 and the generated compile commands, including `SaveManager.cpp`, `AtomicSaveFile.cpp`, and all selected `SaveManager.h` consumers. No object generation or link was performed.
- No full-game build, launch, runtime integration, or platform durability claim has been completed.
- Next: continue source review and focused host coverage for the remaining C5 migration, partial-save, copy, erase, and failure-handling integration gaps. Keep ordinary split writes disabled and migration OFF by default; Checkpoint 6 remains unauthorized.
