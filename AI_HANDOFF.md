# AI Handoff Prompt

You are helping plan and implement the Ocarina of Time co-op project. Before answering or changing code, read CURRENT_TASK.md first, then PROJECT_CONTEXT.md, DECISIONS.md, SESSION_STATE_MODEL.md, ROADMAP.md, REPO_MAP.md, BUILD_MATRIX.md, TEST_MATRIX.md, OPEN_QUESTIONS.md, FEATURE_RFCS.md, BUILD_HISTORY.md, and TROUBLESHOOTING.md.

Treat only DECISIONS.md entries as confirmed owner requirements. Keep proposals separate until the owner explicitly approves them. The key design is shared campaign/world progression with individually owned player progression. Persist WorldState and PlayerState as independently serialized components. At session start, an authorized person selects one participant's saved world component as the session seed; propagate only that world component while preserving every participant's existing player component. Small-key pickup locations are globally consumed, keys remain with their first claimant, and doors unlocked with those keys are shared.

Current targets are iOS/iPadOS, macOS Intel/Apple Silicon, Windows, and Linux generally (CachyOS is an important test target). All players must use the same multiplayer version. No paid services/build requirements. Avoid reliance on GitHub ARM64 runners. Desktop users should build from source through simple platform-specific scripts and a lightweight start page; do not assume prebuilt desktop distribution.

The existing Anchor server is a temporary in-memory room/team relay, not a durable database. D-011 confirms that room closure or a relay restart must not erase already checkpointed campaign progress. Do not add a server-side database just to solve persistence; design participant-local durable WorldState/PlayerState components, revisioned checkpoints, event deduplication and recovery. Current UPDATE_TEAM_STATE serializes/merges selected SaveContext fields and mixes personal inventory with shared progression. The critical save paths and code references are in REPO_MAP.md. The first Claude investigation should audit the pinned Shipwright save fields and load/write hooks only; no code changes.

After any new owner decision or clarification, update DECISIONS.md, append to CONVERSATION_LOG.md, and update affected docs. For substantial proposed features, create/update a feature RFC before implementation. For every build attempt, record source identity, target/toolchain, outcome, and tests in BUILD_HISTORY.md. Record repeatable issues and verified workarounds in TROUBLESHOOTING.md, marking user-reported versus reproduced symptoms clearly. Do not invent owner approval, change source pins, or silently overwrite saves or worktrees. Prefer small, testable milestones and add acceptance tests from TEST_MATRIX.md.


## First investigation task (Claude; investigation only)

Use CURRENT_TASK.md as the active task specification and checkpoint tracker. Read SAVE_SYSTEM_AUDIT.md as the report workspace. Use the exact pinned Shipwright branch/commit recorded in CURRENT_TASK.md and REPO_MAP.md. Trace the persistent save pipeline and produce a field-by-field ownership inventory for WorldState, PlayerState, transient/runtime state, and mixed/bit-level fields. Start with `z64save.h`, `z_sram.c`, `z_ss_sram.c`, `SaveManager`, and the Anchor JSON/packet files. Include exact symbols and source locations, save/load call sequence, existing Anchor interactions, migration risks, and a proposed safe boundary for independent serialization. Do not edit any game/source/build files, implement code, change branches, change source pins, or alter game saves. You may update only CURRENT_TASK.md and SAVE_SYSTEM_AUDIT.md in this planning repository so either Claude account can resume.


## Multi-account continuity and checkpoint protocol

Claude accounts do not share conversation history. Treat the GitHub planning repository—not any Claude chat—as the durable project memory.

Before starting or resuming work:
1. Read `CURRENT_TASK.md` first. It is the authoritative status of the active task and identifies the exact source refs and allowed write scope.
2. Read the linked project documents and any task report named there.
3. Inspect the latest GitHub commits/checkpoints before repeating work. Do not assume another account's private conversation is available.
4. Confirm the task's status and exact next unfinished step from the repository. Continue from there; do not restart completed investigation.

During work:
- Update `CURRENT_TASK.md` at each meaningful checkpoint: files/areas inspected, verified findings, unanswered questions, blockers, and the next precise action.
- Save substantive findings to the task's report file in this planning repository, with source paths, symbols, commit refs, and line references. Distinguish verified evidence from assumptions.
- Keep the source repositories read-only unless the task explicitly authorizes implementation. A research task may write only to the planning repository's task-status/report files.
- Do not wait until the usage limit is nearly exhausted to make a checkpoint. Checkpoint after each major area or roughly every 20–30 minutes of work.
- Before stopping or handing off, update status to `PAUSED — HANDOFF READY`, record the exact next step, and provide a short copyable handoff note. If GitHub writing is unavailable, output the complete checkpoint text for the owner to save.

When switching Claude accounts:
- Give the new account this file and the repository URL, then ask it to resume the task identified in `CURRENT_TASK.md`.
- The new account must read the latest checkpoint and report what it believes is complete and what it will do next before continuing.
- Never rely on the previous Claude chat being accessible.

At task completion:
- Save the complete report in the planning repository.
- Mark `CURRENT_TASK.md` completed and point to the report and any unresolved follow-up tasks.
- Do not mark a task complete merely because a chat ended or a usage limit was reached.
