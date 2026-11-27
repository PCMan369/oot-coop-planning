# Ocarina of Time Co-op — Project Planning

This repository is intended to be the durable source of truth for the co-op design, technical decisions, build strategy, test plan, and AI handoffs.

**Status:** Planning and repository audit. No new co-op implementation has been approved or started by this document.

## Read these first

1. [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) — short briefing for a new ChatGPT/code-agent session.
2. [`DECISIONS.md`](DECISIONS.md) — requirements and decisions confirmed by the project owner.
3. [`SESSION_STATE_MODEL.md`](SESSION_STATE_MODEL.md) — the session-start world-source selection model.
4. [`ROADMAP.md`](ROADMAP.md) — proposed implementation order; not every phase is approved as an implementation task.
5. [`REPO_MAP.md`](REPO_MAP.md) — existing repositories, branches, pins, and their responsibilities.
6. [`BUILD_MATRIX.md`](BUILD_MATRIX.md) — supported targets and the no-paid-build approach.
7. [`TEST_MATRIX.md`](TEST_MATRIX.md) — acceptance scenarios derived from the agreed rules.
8. [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) — unresolved design choices and risks.
9. [`CONVERSATION_LOG.md`](CONVERSATION_LOG.md) — dated record of new decisions and clarifications from planning conversations.

## Project goal

Create a co-operative Ocarina of Time experience based on Ship of Harkinian and the existing Anchor multiplayer work. The intended experience is a shared world with separate player progression: players can explore different dungeon branches, contribute to shared world progress, and return in later sessions without inheriting another player's inventory or currency.

## Scope

- iOS and iPadOS
- macOS on Intel and Apple Silicon
- Windows
- Linux generally, with CachyOS as an important local test environment
- No console targets in the current scope
- Every participant must run a compatible, matching multiplayer version
- No paid services or build infrastructure
- Desktop players should build their own game from source using a simple, guided launcher; mobile distribution may use a different approach

## Repository setup note

This starter pack was prepared before the dedicated GitHub planning repository could be created. The connected GitHub actions available during setup could inspect repositories and write files to existing repositories, but did not expose repository creation. Create an empty repository, then upload these files as its initial contents. Recommended name: `oot-coop-planning`.

A public repository is recommended if free standard GitHub Actions runners are needed later. GitHub documents standard GitHub-hosted runner use in public repositories as free; larger runners are not included in that free use. See [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage).
