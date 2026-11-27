# Ocarina of Time Co-op — Project Planning

This repository is the durable source of truth for co-op requirements, technical decisions, feature proposals, build strategy, test plans, troubleshooting notes, and AI handoffs.

**Status:** Planning and repository audit. No new co-op implementation has been approved or started by this document.

## Read these first

1. [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) — short briefing for a new ChatGPT/code-agent session.
2. [DECISIONS.md](DECISIONS.md) — requirements and decisions confirmed by the project owner.
3. [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md) — persisted world/player separation and session-start world selection.
4. [ROADMAP.md](ROADMAP.md) — proposed implementation order; not every phase is approved as an implementation task.
5. [REPO_MAP.md](REPO_MAP.md) — existing repositories, branches, pins, and responsibilities.
6. [BUILD_MATRIX.md](BUILD_MATRIX.md) — target platforms and the no-paid-build approach.
7. [TEST_MATRIX.md](TEST_MATRIX.md) — acceptance scenarios derived from agreed rules.
8. [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) — unresolved design choices and risks.
9. [FEATURE_RFCS.md](FEATURE_RFCS.md) — focused design proposals and review status.
10. [BUILD_HISTORY.md](BUILD_HISTORY.md) — build attempts, source identities, outcomes, and test evidence.
11. [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — repeatable problems, diagnostic evidence, and verified workarounds.
12. [CONVERSATION_LOG.md](CONVERSATION_LOG.md) — dated record of new decisions and clarifications.
13. [AI_HANDOFF.md](AI_HANDOFF.md) — instructions for starting, resuming, and handing off AI work across accounts.
14. [CURRENT_TASK.md](CURRENT_TASK.md) — live checkpoint and status for the active AI task.
15. [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) — report workspace for the first Claude investigation.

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

## Repository setup

The planning repository is PCMan369/oot-coop-planning. Keep its documents current as the project evolves. Public GitHub Actions usage is intended to avoid paid runner requirements; do not use larger paid runners or assume private-repository included minutes are unlimited.

## AI account continuity

Claude conversations are not shared between accounts. Use `CURRENT_TASK.md` and task reports in this repository as the cross-account source of truth. Each account must read the latest checkpoint before continuing and write a new checkpoint before stopping. See `AI_HANDOFF.md`.

## Recordkeeping rules

- Owner-approved requirements go in DECISIONS.md; undecided ideas stay in OPEN_QUESTIONS.md or a draft RFC.
- Each meaningful clarification gets a dated entry in CONVERSATION_LOG.md.
- Significant technical features receive an RFC before implementation.
- Record every actual build attempt in BUILD_HISTORY.md; never claim a build passed without evidence.
- Record reproducible setup/build issues and verified workarounds in TROUBLESHOOTING.md.
