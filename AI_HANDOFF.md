# AI Work and Handoff Rules

## Start with the active task

1. Read `CURRENT_TASK.md` first. It defines the active task, exact source revisions, allowed files/repos, and next action.
2. Read `PROJECT_CONTEXT.md`, `DECISIONS.md`, and this file.
3. Read only the report/RFC and supporting documents linked or needed by the active task. Do not load the entire repository by default.
4. Check the latest GitHub commit and checkpoint before continuing. Claude accounts do not share chat history.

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