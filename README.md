# Ocarina of Time Co-op — Project Planning

This repository is the durable source of truth for owner decisions, technical design, implementation tasks, source references, tests, builds, and handoffs.

**Current phase:** the host-only RFC-004 §§10/13 simulator is implemented and verified (56/56 scenarios; 18/18 simulator-specific unit tests), including an owner-run CachyOS confirmation. See [SIMULATOR_REPORT.md](SIMULATOR_REPORT.md) and `CURRENT_TASK.md`. Later save/gameplay/protocol stages remain separately gated.

## Start here — every AI session

Read only:

1. [CURRENT_TASK.md](CURRENT_TASK.md) — active task, exact scope, source pins, allowed edits, and next action.
2. [AI_HANDOFF.md](AI_HANDOFF.md) — working rules and the short reading policy.
3. [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) — compact project briefing.
4. [DECISIONS.md](DECISIONS.md) — confirmed owner requirements.
5. The report/RFC explicitly linked by `CURRENT_TASK.md`.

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
| Source/code implementation | `REPO_MAP.md`, relevant audit/RFC, `DECISIONS.md`, `TEST_MATRIX.md`; check source pins live |
| Platform/build work | `BUILD_MATRIX.md`, `REPO_MAP.md`, `BUILD_HISTORY.md`, `TROUBLESHOOTING.md` |
| Testing or regression work | `TEST_MATRIX.md`, relevant RFC/task report; update build/troubleshooting logs when applicable |
| Historical investigation | `REPO_AUDIT.md`, `CONVERSATION_LOG.md` — only when chronology or old evidence matters |

## Document ownership

| File | Purpose / source-of-truth role |
|---|---|
| `DECISIONS.md` | Only confirmed owner requirements (D-###). |
| `CURRENT_TASK.md` | The one live task and cross-account checkpoint. |
| `PROJECT_CONTEXT.md` | Short briefing; links to detail rather than duplicating it. |
| `SESSION_STATE_MODEL.md` | Narrative model of world/player ownership and session flow. |
| `OPEN_QUESTIONS.md` | Unresolved owner choices and technical questions only. |
| `FEATURE_RFCS.md` | Index and status of technical proposals. |
| `RFC-001_SAVE_SCHEMA.md` | Approved WorldState/PlayerState schema for TASK-002; amendments are recorded separately until approved/applied. |
| `RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md` | D-072/D-073-approved schema direction for permanent claim identities, critical-event recovery metadata, bounded tombstones, and deterministic rupee redo; exact encoding/version/migration remain draft and no implementation is authorized. |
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
| `AI_HANDOFF.md` | AI working rules, scoped reading, and account handoff protocol. |

## Project goal

Build a cooperative Ocarina of Time experience using Ship of Harkinian and the existing Anchor/HarkinianPad work: one shared campaign world with individually owned player progression. See `DECISIONS.md` and `SESSION_STATE_MODEL.md` for the requirements.

## Recordkeeping

- Put owner-approved requirements in `DECISIONS.md`; proposals stay in `OPEN_QUESTIONS.md` or a draft RFC.
- Preserve accepted decisions as concrete constraints. If one proves infeasible, disproportionately difficult/risky, or has a materially simpler alternative with essentially the same in-game result, stop and ask the owner before changing it; follow the change-control rules in `AI_HANDOFF.md`.
- Keep `CURRENT_TASK.md` and its report current; checkpoint before switching accounts or reaching usage limits.
- Record actual builds in `BUILD_HISTORY.md` and repeatable issues in `TROUBLESHOOTING.md`.
- Preserve historical reports. Mark them superseded rather than deleting evidence.