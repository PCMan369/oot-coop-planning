# Project Context — Compact Briefing

> **Authority:** Non-authoritative summary only. This file provides orientation and links to primary records; it must not create, modify, or override owner decisions, task authorization, RFC status, source pins, or test evidence. Resolve conflicts using DECISIONS.md for policy, CURRENT_TASK.md for live task state, and the relevant primary RFC/report/source.

## Goal

Build shared-world, individual-progression Ocarina of Time co-op on Ship of Harkinian (SoH), using the existing Anchor multiplayer work and HarkinianPad iOS/iPadOS port.

## Core model

- Each campaign has one shared `WorldState`; each participant keeps their own `PlayerState`. World synchronization must never copy another player's health, hearts, rupees, wallet, ammunition, equipment, keys, songs, or personal reward claims.
- At session start/resume, merge every joining participant's compatible saved WorldState; no single participant's snapshot is authoritative (D-039). Lower-revision saves from the same compatible campaign remain eligible. A participant who declines is excluded and triggers recalculation; participants first try to agree on mutable conflicts, with the Anchor admin breaking ties (D-058, D-060). Cross-campaign merging is a separate, explicitly confirmed operation with named source/destination campaigns and a retained backup of the original campaign (D-062). Accepting applies only merged WorldState after backup.
- Shared campaign progression includes area-specific shared clocks/day/night, campaign-wide age/time travel, exploration, stable mechanisms, doors, partial story/dungeon milestones, and shared boss state. Sun's Song affects only the current area; initiating an age change at the Temple of Time offers connected participants a magical teleport, which they may decline without blocking the shared transition (D-061). Personal progression and individual reward claims remain with each player.
- Small keys are personal; their pickup locations are globally consumed and their unlocked doors are shared. Maps, compasses, and boss keys are personal; map/compass reward locations are individually claimable. Skulltula mode defaults to individual, locks after the first claim, and supports shared mode by group choice (D-004, D-016–D-020, D-026–D-029).
- Vanilla co-op comes first; Randomizer is deferred. Keep campaign settings small and testing low-effort: prefer two isolated local clients, existing SoH debug/warp tools, a few test saves, and automated state tests. Do not build a polished debug panel unless existing tools prove insufficient.

See `DECISIONS.md` for owner-confirmed rules, `SESSION_STATE_MODEL.md` for the session merge workflow, and `RFC-002_WORLDSTATE_MERGE.md` for the current D-039 design draft. The precise area-to-clock mapping and field-level partial-dungeon milestone map remain to be completed before runtime reconciliation.

## Current technical direction

- TASK-001 is complete. Its audit recommends retaining `gSaveContext` and adding ownership-mask serializers for `world` and `player` sections in one save container.
- TASK-002 is defining that schema and migration. `RFC-001_SAVE_SCHEMA.md` is a draft until reviewed and approved; do not treat its proposals as implemented or final.
- Anchor is a temporary relay, not durable campaign storage. Persist accepted campaign progress in participant-local saves; no paid always-on server or database is required (D-011). D-070 selects a primary plus one designated durable backup, with verified-checkpoint/D-039 recovery if no safe replica can be promoted; the current technical proposal is in RFC-004.
- Core co-op logic belongs in common Shipwright code. HarkinianPad is the iOS/iPadOS wrapper/build layer; libultraship remains a platform/engine dependency; Anchor provides session transport. See `REPO_MAP.md` and the relevant audit for exact paths and evidence.

## Platforms and constraints

- Targets: iOS/iPadOS, macOS Intel and Apple Silicon, Windows x64, and Linux (CachyOS is a priority test environment). Consoles are out of scope.
- All clients need compatible game, protocol, and save-schema identities. Avoid required paid services/build infrastructure and GitHub-hosted ARM64 runners.
- Desktop family members should build from source using guided platform scripts; do not require distributing prebuilt desktop executables.
- The owner does not manually write C++ or project code. AI agents handle implementation when a task explicitly authorizes it; the owner makes design decisions and runs practical tests.

## Where to look

- Live task and exact scope: `CURRENT_TASK.md`.
- AI rules and efficient file-reading policy: `AI_HANDOFF.md`.
- Confirmed requirements: `DECISIONS.md`.
- Session architecture: `SESSION_STATE_MODEL.md`.
- Canonical event replication and recovery: `RFC-004_SHARED_EVENTS_CHECKPOINTS.md` (D-072/D-073-reconciled Draft; implementation remains unbuilt).
- Independent feasibility gate: all three D-071 Claude review rounds have been received and considered; owner choices are recorded in D-072/D-073. The owner-approved next task is the host-only simulator in RFC-004 §§10/13; it has not been started.
- Current source pins/roles: `REPO_MAP.md` (re-check live before implementation).
- Save evidence and current schema direction: `SAVE_SYSTEM_AUDIT.md`, `RFC-001_SAVE_SCHEMA.md`, and the D-072/D-073-approved-but-not-implemented A9 amendment.
- Platform/build, tests, unresolved questions: `BUILD_MATRIX.md`, `BUILD_HISTORY.md`, `TEST_MATRIX.md`, `OPEN_QUESTIONS.md`.