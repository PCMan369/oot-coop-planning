# AI Work and Handoff Rules

## Start with the active task

1. Read `CURRENT_TASK.md` first. It defines the active task, exact source revisions, allowed files/repos, and next action.
2. Read `PROJECT_CONTEXT.md`, `DECISIONS.md`, and this file.
3. Read only the report/RFC and supporting documents linked or needed by the active task. Do not load the entire repository by default.
4. Check the latest GitHub commit and checkpoint before continuing. Claude accounts do not share chat history.

## Owner decision protection and change control

- Treat confirmed owner decisions in `DECISIONS.md` and explicitly accepted technical design directions as concrete project constraints, not casual preferences. Follow them as written; do not silently reverse, weaken, reinterpret, or replace them.
- A decision remains in force until the owner explicitly revises it. A newer idea, a convenient implementation, an AI preference, or the fact that a different approach is easier is not permission to change it.
- If source evidence or implementation work shows an accepted decision cannot work, creates disproportionate complexity or risk, or has an alternative that achieves essentially the same in-game/player-visible behavior with materially less complexity or cost, stop before switching and ask the owner.
- When asking, identify the exact affected decision, the evidence or concrete difficulty, the proposed alternative, any player-visible/in-game differences, and the trade-offs. Make the recommendation clear, but do not adopt the alternative until the owner explicitly approves it.
- Do not repeatedly ask the owner to reconfirm decisions that still work as approved. Ordinary low-level implementation choices are allowed when they preserve the accepted behavior and do not undermine a decision.
- Draft RFC proposals and unresolved questions are not confirmed decisions. Keep their status clear and seek owner review at the appropriate checkpoint.

## Source-of-truth rules

- Only `DECISIONS.md` contains confirmed owner requirements. A draft RFC or roadmap item is not approval.
- `CURRENT_TASK.md` is the live status source. Historical reports and the conversation log do not override it.
- Use `REPO_MAP.md` for repository responsibilities and pinned refs; verify moving branch heads and lockfiles before source work.
- Use the most focused technical report/RFC as evidence. `REPO_AUDIT.md` is a historical preliminary snapshot; use `SAVE_SYSTEM_AUDIT.md` for the completed save audit.

## Scope and implementation

- Follow the active task's allowed-change list exactly. Do not change source pins, branches, saves, or unrelated files.
- Claude may write and test project code when the active task explicitly authorizes implementation. Research/design-only tasks must not modify source code.
- The owner does not manually write C++ or other project code. AI agents are responsible for implementation. Do not ask the owner to make manual code edits; ask before any exceptional workflow that would require it.
- Preserve user data and existing work. Never silently overwrite saves, worktrees, or generated artifacts.
- Keep work in small, testable milestones. Use existing SoH debug/warp tools and automated tests before adding custom developer tooling.

## Update project records only when relevant

- New owner decision: add a concise D-### entry to `DECISIONS.md`, append a short dated note to `CONVERSATION_LOG.md`, and update only affected documents.
- New substantial proposal: maintain its focused RFC and status in `FEATURE_RFCS.md`; do not duplicate the entire proposal in context files.
- Actual build attempt: record source identity, target/toolchain, result, and what was verified in `BUILD_HISTORY.md`.
- Reproducible setup/build/runtime problem: record evidence and workaround in `TROUBLESHOOTING.md`.
- Test changes/results: update `TEST_MATRIX.md` or the active task report where appropriate.

## Checkpoint and account handoff

- Checkpoint after each major work area or roughly every 20–30 minutes, and before usage limits.
- Save verified findings in the task's report. Keep `CURRENT_TASK.md` concise: status, scope, checklist, latest checkpoint, exact next action, and blockers.
- Before stopping mid-task, set status to `PAUSED — HANDOFF READY`; record source commit, work completed, unresolved points, and the next exact action.
- At task completion, mark it `COMPLETE`, link the finished report, list follow-up tasks, and do not start them automatically.
- A new account reads the latest checkpoint, states what is complete and what remains, then continues without repeating completed work.

## Mandatory independent review before co-op implementation

- D-071 requires an independent Claude feasibility/realism review after the current co-op design reaches a sensible review-ready stopping point and before any co-op source, protocol, build, or implementation task begins.
- Prepare a coherent review packet: current task/handoff, owner decisions, session model, all relevant draft RFCs (especially RFC-002 and RFC-004), pinned Shipwright/Anchor/HarkinianPad source identities, platform/build matrix, and actual owner test evidence.
- Ask Claude to independently challenge feasibility, complexity, cross-platform assumptions, relay/storage requirements, event and recovery state machines, concurrency/failure handling, and hidden requirements. Require concrete source-path/commit references and a categorized findings report (blocker, high risk, improvement, unresolved).
- Claude's review is advisory and cannot override owner decisions. Present the findings to the owner; no implementation proceeds until the owner has considered the report and explicitly authorizes the next step.


## D-071 review packet and completed review history

- The owner-requested review brief is [CLAUDE_FEASIBILITY_REVIEW_PACKET.md](CLAUDE_FEASIBILITY_REVIEW_PACKET.md). It consolidates the product constraints, source identities, owner-tested evidence, current RFC proposals, concrete technical tensions, reviewer questions, and required report format.
- The review is read-only. Claude must not edit source/planning files, implement protocol behavior, or start builds as part of the assessment.
- Bring Claude's written report back to the owner. Categorize blocker/high-risk/improvement/unresolved findings, cite concrete code evidence, and identify any affected D-### owner decision.
- No co-op source/protocol/build/implementation task may begin until the owner has considered the review and explicitly authorized the next step.


## D-071 review gate completed; D-073 applied — 2026-12-15

- All three independent Claude reports have been received: [Round 1](CLAUDE_FEASIBILITY_REVIEW_REPORT.md), [Round 2](CLAUDE_FEASIBILITY_REVIEW_REPORT_R2.md), and [Round 3](CLAUDE_FEASIBILITY_REVIEW_REPORT_R3.md). Round 3 rechecked branch heads but did not reread source code.
- The owner has considered R3 and recorded the accepted choices in [D-073](DECISIONS.md#d-073--owner-disposition-of-claudes-third-feasibility-review-r3); D-072 remains the R2 policy record. RFC-004 §§10/13 and A9 §6 now include the R3 reconciliation and simulator cases.
- The owner approves the host-only deterministic simulator plan as the next task. This documentation-only checkpoint does not implement or run it. Start with CURRENT_TASK.md and RFC-004 §§10/13; keep the task host-only and do not modify Shipwright, Anchor, HarkinianPad, save-writer/gameplay code, wire protocol, builds, or runtime behavior.
- TASK-004 Checkpoints 5/6, gameplay-hook, network/relay, cross-platform and runtime work remain separate later stages and are not authorized by simulator-plan approval.


## Latest planning checkpoint — D-039 merge contract consolidated (2026-12-15)

- Completed the approved paper-only planning step. [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md) consolidates the existing D-039/D-053–D-073 policies into a field-specific contract.
- The contract distinguishes automatic union (only approved monotonic W fields and exact shared-claim identities), D-060 mutable conflicts (age, same-area clock, Water Temple level), local preservation (P/U/T), and fail-closed cases (unknown/contradictory state and incomplete compatibility/evidence).
- It separately defines ordinary D-039 operational-ledger recovery from valid current/.prev records, with original event identity/epoch/sequence preserved; no private PlayerState redo is copied and a PREPARED candidate alone is never a commit.
- The contract's remaining gates include stable claim IDs/A9 encoding, the semantic dungeon milestone catalogue, full scene/room/time mapping and area-clock schema, totalDays placement, additional mutable-field audits, compatibility/digest/provenance encoding, and durable SaveManager prerequisites.
- No new owner policy was invented and no game, SaveManager, merge-engine, protocol, build, or runtime code was changed.
- **Next candidate:** TASK-004 Checkpoints 5/6 remain the first implementation stage in the roadmap, but need separate explicit authorization. D-039 merge-engine work remains later and gated.

## Latest implementation checkpoint — RFC-004 host-only simulator complete (2026-12-15)

- The owner authorized the host-only deterministic simulator. It is implemented in `tools/crashsim/` and tested against all 56 named RFC-004 §10.3 scenario IDs.
- Initial verification: 56/56 scenario cases pass, 18/18 simulator-specific unit tests pass, and `py_compile` passes. The pre-existing save-validator test suite was not run in this task.
- **Owner-run CachyOS confirmation (2026-12-15):** at planning-repo main commit `912d093f4a80be6dee3123dd3f7aa78374341a1f`, the owner independently ran the scenario runner and unit-test command; output confirmed 56/56 and 18/18 passing.
- Run: `python3 tools/run_crash_simulator.py`; unit tests: `python3 -m unittest tools.tests.test_crash_simulator -v`; JSON results: `python3 tools/run_crash_simulator.py --json /tmp/crash-simulator-results.json`.
- Read [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md) for exact scope, conditions, test results, and limits. The model is in-memory; it does not prove filesystem/power-loss durability, real networking, game hooks, platform lifecycle, production canonicalization, or empirical worst-case payload size. Unmodeled D-039 field conflicts fail closed.
- No Shipwright, Anchor, HarkinianPad, SaveManager, gameplay, wire protocol, production relay, build, or runtime changes. TASK-004 Checkpoints 5/6 and all later stages remain separately unauthorized; do not infer approval from simulator completion.
- **Previous handoff gate — completed:** the sequencing of TASK-004 Checkpoints 5/6 has been reconciled with the D-039 merge contract. See the latest planning checkpoint below.


## Latest planning checkpoint — TASK-004 Checkpoint 5 authorized (2026-12-15)

- The paper-only revision-5 refresh is recorded in [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md) and summarized in [CURRENT_TASK.md](CURRENT_TASK.md). No new D-### owner decision was created.
- The accepted Shipwright working baseline is `task-004-split-save` @ `477696e33992be6fd1ae50c1c72e47cd55c8d488`. Do not restart from the original `ad4168a4e46be941e51965c6b9ad7ad891310030` ancestor.
- The owner explicitly authorized Checkpoint 5 implementation on 2026-12-15. Implement only its declared split-writer/migration/copy-erase scope from the exact accepted Checkpoint 4 branch head. Ordinary runtime split writes remain gated until C6 is separately authorized, completed and accepted. Migration stays developer-only/default OFF. Checkpoint 6 remains unauthorized.
- Preserve the current schema/mask only. The legacy scalar clock mapper is not the later `world.areaClocks` schema; A9 permanent claim identities and operational replication-ledger encoding remain unimplemented. Do not add D-039 merge behavior or infer future schema fields in TASK-004.
- Enforce linearizable save-request admission against synchronous commit/copy/erase; typed commit results must distinguish NOT_COMMITTED, COMMITTED, and INDETERMINATE. Never treat a post-replacement sync failure as "nothing written," and never let INDETERMINATE satisfy a future persist-before-broadcast requirement.
- Checkpoint 6 must establish verified current → `.prev` → `.pre-split.bak` recovery for demonstrated corruption only, test platform file/directory durability, and test copy/erase races, destination preservation on failure, sidecar cleanup, and prevention of stale-save resurrection.
- **Execution checkpoint (2026-12-17):** the owner-authorized C5 implementation is published directly to `PCMan369/Shipwright` branch `task-004-split-save`, 15 commits ahead of baseline `477696e33992be6fd1ae50c1c72e47cd55c8d488` at `5b0a22de81e371cf2ef9360b3bec83679dacf656`. Owner-run CachyOS standalone host tests passed 4/4 at `63388ae` (codec golden, slot golden, write gate, atomic file). Follow-up source review fixed a race where failed load classification could publish non-OK status after releasing `saveMtx`; commit `a3f3f7f` publishes refusal status under the lock, with comments clarified in `eee6f0f` and `a5bc9ce`. The owner syntax-compiled 28/28 selected translation units at the previous tip `a5bc9ce` with GCC 16.2.1 using the generated project compile commands, including `SaveManager.cpp`, `AtomicSaveFile.cpp`, and direct `SaveManager.h` consumers. The later `5b0a22d` hardening commit still needs targeted syntax revalidation. No object generation, linking, full-game build, or runtime integration was performed. C5 remains WIP and unaccepted. No PR or merge exists.
- **Implementation report:** [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md) records the exact source scope, tests, blockers, and local patch verification.
- **Next exact action:** continue the C5 source review at `5b0a22d`, focusing on remaining migration, sibling/partial-save, split-copy, erase, and failure-handling integration gaps; add focused host coverage where production helpers can be tested safely within the approved scope. The standalone 4/4 host suite is complete. The 28/28 syntax-only compile passed at the previous tip `a5bc9ce`; rerun it at current tip `5b0a22d` before acceptance. Full object generation/linking, full-game build and runtime integration were not performed. The owner's MacBook worktree was clean at `63388ae` with the pre-sync draft preserved in a stash; fast-forward it deliberately before further work there. Do not ask for authorization again. Keep ordinary runtime split writes disabled, migration default OFF, and Checkpoint 6 unauthorized.
