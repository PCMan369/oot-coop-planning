# AI Work and Handoff Rules

## Start with the active task

1. Read [START_HERE.md](START_HERE.md) for the onboarding path.
2. Read [CURRENT_TASK.md](CURRENT_TASK.md) for the sole live execution state: active task, scope, source pins, evidence, blockers, and next action.
3. Read [DECISIONS.md](DECISIONS.md) for owner policy and authorization, then read the applicable task plan/RFC and only the supporting evidence needed.
4. Verify live GitHub branch heads, commits, and relevant source state before continuing implementation. Separate Claude accounts do not share chat history.

Do not load every Markdown file by default. Follow the task-based reading index in [README.md](README.md).

## Owner decision protection and change control

- Treat confirmed owner decisions in `DECISIONS.md` and explicitly accepted technical design directions as project constraints. Do not silently reverse, weaken, reinterpret, or replace them.
- A decision remains in force until the owner explicitly revises it. A newer idea, convenient implementation, AI preference, or easier alternative is not permission to change it.
- Do not repeatedly ask the owner to reconfirm work that is already explicitly authorized and remains within scope.
- **Stop and escalate to the owner** if source evidence or implementation work indicates that an accepted decision cannot work, creates disproportionate complexity or risk, or that proceeding would exceed the existing authorization. Explain the affected decision, concrete evidence, proposed alternative, player-visible differences, and trade-offs. Do not adopt a policy change or expand scope without owner approval.
- Ordinary low-level implementation choices are allowed when they preserve accepted behavior and do not undermine an owner decision.
- Draft RFC proposals and unresolved questions are not confirmed decisions. Keep their status clear and seek owner review at the appropriate checkpoint.

## Source-of-truth rules

- `DECISIONS.md` is authoritative for confirmed owner requirements and policy.
- `CURRENT_TASK.md` is the sole live execution-state document. Historical reports, the conversation log, README, and context summaries do not independently define current task status.
- The applicable approved task plan/checkpoint record defines technical scope and acceptance requirements, interpreted within `DECISIONS.md`.
- Individual RFCs contain technical proposal/design content; `FEATURE_RFCS.md` is their lifecycle and status index.
- Use `REPO_MAP.md` for repository responsibilities and source-reference orientation. Verify moving branch heads and lockfiles before source work.
- Use the most focused technical report/RFC as evidence. `REPO_AUDIT.md` is a historical preliminary snapshot; use `SAVE_SYSTEM_AUDIT.md` for the completed save audit.

## Scope and implementation

- Follow the active task's allowed-change list exactly. Do not change source pins, branches, saves, or unrelated files unless the task explicitly permits it.
- Implement or test project code only when the active task explicitly authorizes it. Research/design-only tasks must not modify source code.
- The owner does not manually write C++ or other project code. AI agents handle implementation; do not ask the owner to make manual code edits. Ask before an exceptional workflow that would require it.
- Preserve user data and existing work. Never silently overwrite saves, worktrees, or generated artifacts.
- Keep work in small, testable milestones. Use existing SoH debug/warp tools and automated tests before adding custom developer tooling.
- Never start a separately gated checkpoint, full build, runtime test, PR, or merge merely because an earlier stage was authorized.

## Update project records only when relevant

- Update `CURRENT_TASK.md` only when live execution state changes: status, scope, checklist, latest checkpoint, evidence, blockers, or next action. Keep it concise; do not append historical checkpoint narratives.
- Add new owner decisions to `DECISIONS.md`; append a short durable chronology entry to `CONVERSATION_LOG.md` and update only affected records.
- Maintain substantial technical proposals in their focused RFC and update `FEATURE_RFCS.md` for lifecycle/status changes. Do not duplicate full proposals in context files.
- Record actual build attempts and outcomes in `BUILD_HISTORY.md`. Record reproducible setup/build/runtime problems in `TROUBLESHOOTING.md`.
- Update `TEST_MATRIX.md` or the active task report when test coverage or results materially change.
- Historical reports are evidence records. Preserve them; mark them superseded rather than deleting them.

## Checkpoint and account handoff

- Checkpoint after each major work area or roughly every 20–30 minutes, and before usage limits.
- Save detailed verified findings in the task's report. Keep `CURRENT_TASK.md` to status, scope, checklist, latest checkpoint, exact next action, and blockers.
- Before stopping mid-task, set status to `PAUSED — HANDOFF READY`; record source commit, completed work, unresolved points, and the next exact action.
- At task completion, mark it `COMPLETE`, link the finished report, list follow-up tasks, and do not start them automatically.
- A new account reads the latest checkpoint, states what is complete and what remains, then continues without repeating completed work.

## Independent review gate — D-071

- D-071 requires an independent Claude feasibility/realism review at the design review-ready point before co-op source, protocol, build, or implementation work begins.
- The D-071 review gate has been completed. The three reports are [Round 1](CLAUDE_FEASIBILITY_REVIEW_REPORT.md), [Round 2](CLAUDE_FEASIBILITY_REVIEW_REPORT_R2.md), and [Round 3](CLAUDE_FEASIBILITY_REVIEW_REPORT_R3.md); owner dispositions are recorded in D-072/D-073 in `DECISIONS.md`.
- The review is advisory and cannot override owner decisions. For any separately gated later work, follow the active task's review requirements and obtain the required explicit owner authorization.
