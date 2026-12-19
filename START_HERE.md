# Start Here — Project Onboarding

> **Purpose:** Minimal entry point for a new AI session or contributor. This is a navigation guide, not an authority for project policy, task status, or technical requirements.

## Normal path

1. Read [CURRENT_TASK.md](CURRENT_TASK.md) for the sole live execution state: active task, exact scope, branch/revision pins, permissions, verification, blockers, and next action.
2. Read [AI_HANDOFF.md](AI_HANDOFF.md) for working rules and the efficient reading policy.
3. Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for a compact project overview.
4. Read [DECISIONS.md](DECISIONS.md) for owner-confirmed requirements and authorization boundaries.
5. Read only the task plan, report, RFC, or evidence documents linked by `CURRENT_TASK.md` and needed for the requested work.

Do not load every Markdown file by default. Follow the task-based index in [README.md](README.md).

## If CURRENT_TASK.md is missing, unavailable, or appears stale

Do not guess the active task or assume that an old handoff is current.

1. Read [DECISIONS.md](DECISIONS.md) to recover authoritative owner decisions and explicit authorization boundaries.
2. Read [AI_HANDOFF.md](AI_HANDOFF.md) for repository workflow and change-control rules.
3. Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for orientation.
4. Read [README.md](README.md) for the document map and task-based reading index.
5. Inspect the latest relevant task plan/report and its linked source branch/revision. For TASK-004, start with [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md), [TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md](TASK-004_CHECKPOINT5_IMPLEMENTATION_REPORT.md), and [BUILD_HISTORY.md](BUILD_HISTORY.md).
6. Verify live GitHub branch heads, commits, open PRs, and recent file history before treating any status as current. If the active task or authorization cannot be established confidently, stop and ask the owner rather than proceeding.

## Which document controls what?

- **Owner policy and decisions:** [DECISIONS.md](DECISIONS.md).
- **Live execution state:** [CURRENT_TASK.md](CURRENT_TASK.md), when current and available. It is the only live task-status source.
- **Task scope and acceptance requirements:** the applicable approved task plan/checkpoint record, interpreted within [DECISIONS.md](DECISIONS.md).
- **RFC lifecycle/status index:** [FEATURE_RFCS.md](FEATURE_RFCS.md); individual RFCs contain their technical proposal text.
- **Overall project phase and navigation:** [README.md](README.md); it does not define live task status.
- **Orientation only:** [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md), [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md), and [REPO_MAP.md](REPO_MAP.md) are not independent approval or authorization records.

When sources conflict, do not resolve the conflict by relying on a summary. Use the authority labels in the relevant documents, verify the latest owner decision and task record, and ask the owner if the conflict affects scope or permission.
