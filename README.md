# Ocarina of Time Co-op — Project Planning

This repository is the durable source of truth for owner decisions, technical design, implementation tasks, source references, tests, builds, and handoffs.

**Overall project phase:** RFC-004 design and validation, with the host-only §§10/13 deterministic simulator completed and verified (56/56 scenarios; 18/18 simulator-specific unit tests), including owner-run CachyOS confirmation. See [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md). Later co-op implementation stages remain separately gated.

**Current execution task:** TASK-004 Checkpoint 5 — SaveManager split-save integration. Its live status, source revision, verification, blockers, and next action are maintained only in [CURRENT_TASK.md](CURRENT_TASK.md).

## Start here — every AI session

Follow [START_HERE.md](START_HERE.md) for the short onboarding sequence and recovery path if `CURRENT_TASK.md` is missing or stale.

**Do not read every Markdown file by default.** Follow the task-based index below and load additional references only when the task needs them.

## Read by task

| Work type | Read these documents |
|---|---|
| Shared-world/session design | `SESSION_STATE_MODEL.md`, `OPEN_QUESTIONS.md`, relevant RFC in `FEATURE_RFCS.md`, `TEST_MATRIX.md` |
| D-039 merge planning | `D039_MERGE_CONTRACT.md`, `RFC-002_WORLDSTATE_MERGE.md`, `DECISIONS.md`, `RFC-001_SAVE_SCHEMA.md`, A9 proposal |
| Host-only deterministic crash-state simulator | `SIMULATOR_REPORT.md`, `tools/crashsim/README.md`, `RFC-004_SHARED_EVENTS_CHECKPOINTS.md` |
| Canonical event durability and recovery | `RFC-004_SHARED_EVENTS_CHECKPOINTS.md`, `DECISIONS.md`, `SESSION_STATE_MODEL.md`, and the latest linked Claude review report |
| Independent pre-implementation review | `CLAUDE_FEASIBILITY_REVIEW_PACKET.md` plus every linked source/RFC/evidence document |
| Save architecture/schema | `SAVE_SYSTEM_AUDIT.md`, approved `RFC-001_SAVE_SCHEMA.md`, and any linked unapproved amendment proposal such as `RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md` |
| Source/code implementation | `CURRENT_TASK.md`, applicable approved task plan, `REPO_MAP.md`, relevant audit/RFC, `DECISIONS.md`, `TEST_MATRIX.md`; verify source pins live |
| Platform/build work | `BUILD_MATRIX.md`, `REPO_MAP.md`, `BUILD_HISTORY.md`, `TROUBLESHOOTING.md` |
| Testing or regression work | `TEST_MATRIX.md`, relevant RFC/task report; update build/troubleshooting logs when applicable |
| Historical investigation | `REPO_AUDIT.md`, `CONVERSATION_LOG.md` — only when chronology or old evidence matters |

## Document ownership

| File | Purpose / source-of-truth role |
|---|---|
| `DECISIONS.md` | Confirmed owner requirements and policy (D-###). |
| `CURRENT_TASK.md` | Sole live execution state: active task, checkpoint, evidence, blockers, and next action. |
| `AI_HANDOFF.md` | AI working rules, change control, scoped reading, and account handoff protocol. |
| `START_HERE.md` | Onboarding path and document-authority guide. |
| `PROJECT_CONTEXT.md` | Relatively stable project briefing; links to technical detail rather than tracking live status. |
| `SESSION_STATE_MODEL.md` | Narrative model of world/player ownership and session flow. |
| `OPEN_QUESTIONS.md` | Unresolved owner choices and technical questions only. |
| `FEATURE_RFCS.md` | Index and status of technical proposals. |
| `RFC-001_SAVE_SCHEMA.md` | Approved WorldState/PlayerState schema for TASK-002; amendments are recorded separately until approved/applied. |
| `RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md` | D-072/D-073-approved design intent only: claim identities, critical-outcome evidence, bounded tombstones, and fixed prepared-time rupee redo. Exact encoding, schema/version, migration, compatibility, and write mechanics remain draft; no implementation is authorized. |
| `ROADMAP.md` | Proposed milestone order; not task authorization. |
| `REPO_MAP.md` | Repository roles, source pins, important paths, and boundaries; re-verify moving refs. |
| `SAVE_SYSTEM_AUDIT.md` | Completed TASK-001 save-system evidence and source references. |
| `REPO_AUDIT.md` | Historical preliminary repository audit; not the current task/status source. |
| `BUILD_MATRIX.md` | Target platforms, compatibility requirements, and build strategy. |
| `BUILD_HISTORY.md` | Evidence log of actual builds and test outcomes. |
| `TEST_MATRIX.md` | Observable acceptance/regression scenarios. |
| `TROUBLESHOOTING.md` | Reproducible problems, evidence, and workarounds. |
| `CONVERSATION_LOG.md` | Concise chronology; `DECISIONS.md` remains authoritative for requirements. |
| `SIMULATOR_REPORT.md` | Host-only RFC-004 simulator results, safety/conditional-liveness interpretation, and explicit limits. |
| `D039_MERGE_CONTRACT.md` | Paper-only field-specific D-039 merge contract, operational evidence handling, and remaining prerequisites. |

## Project goal

Build a cooperative Ocarina of Time experience using Ship of Harkinian and the existing Anchor/HarkinianPad work: one shared campaign world with individually owned player progression. See `DECISIONS.md` and `SESSION_STATE_MODEL.md` for the requirements.

## Recordkeeping

- Put owner-approved requirements in `DECISIONS.md`; proposals stay in `OPEN_QUESTIONS.md` or a draft RFC.
- Preserve accepted decisions as concrete constraints. If one proves infeasible or disproportionately risky, stop and ask the owner before changing it; follow the change-control rules in `AI_HANDOFF.md`.
- Keep `CURRENT_TASK.md` as the only live execution-state record; put detailed implementation and verification history in the relevant task report.
- Record actual builds in `BUILD_HISTORY.md` and repeatable issues in `TROUBLESHOOTING.md`.
- Preserve historical reports. Mark them superseded rather than deleting evidence.
