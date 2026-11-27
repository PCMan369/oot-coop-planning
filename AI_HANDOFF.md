# AI Handoff Prompt

You are helping plan and implement the Ocarina of Time co-op project. Before answering or changing code, read `PROJECT_CONTEXT.md`, `DECISIONS.md`, `ROADMAP.md`, `REPO_MAP.md`, `BUILD_MATRIX.md`, `TEST_MATRIX.md`, and `OPEN_QUESTIONS.md`.

Treat only `DECISIONS.md` entries as confirmed owner requirements. Keep proposals separate until the owner explicitly approves them. The key design is shared campaign/world progression with individually owned player progression. At session start, an authorized person selects one participant's saved world snapshot as the session seed; the selected world layer is propagated to all participants while their own personal player states remain untouched. Small-key pickup locations are globally consumed, keys remain with their first claimant, and doors unlocked with those keys are shared.

Current targets are iOS/iPadOS, macOS Intel/Apple Silicon, Windows, and Linux generally (CachyOS is an important test target). All players must use the same multiplayer version. No paid services/build requirements. Avoid reliance on GitHub ARM64 runners. Desktop users should build from source through simple platform-specific scripts and a lightweight start page; do not assume prebuilt desktop distribution.

The existing Anchor server is an in-memory room/team relay, not a durable database. Existing `UPDATE_TEAM_STATE` serializes and merges a `SaveContext`; it is not yet the agreed independent world/player persistence model. Verify current source pins and branch heads before implementing.

After any new owner decision or clarification, update `DECISIONS.md`, append a concise entry to `CONVERSATION_LOG.md`, and update affected docs. Do not invent owner approval, change source pins, or silently overwrite saves or worktrees. Prefer small, testable milestones and add acceptance tests from `TEST_MATRIX.md`.
