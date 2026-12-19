# Project Context — Compact Briefing

> **Authority:** Non-authoritative, relatively stable project overview. This file provides orientation only; it must not create, modify, or override owner decisions, task authorization, RFC status, source pins, or test evidence. See [DECISIONS.md](DECISIONS.md) for owner policy and [CURRENT_TASK.md](CURRENT_TASK.md) for live execution state.

## Goal

Build shared-world, individual-progression Ocarina of Time co-op on Ship of Harkinian (SoH), using the existing Anchor multiplayer work and HarkinianPad iOS/iPadOS port.

## Core model

- Each campaign has one shared `WorldState`; each participant keeps their own `PlayerState`. World synchronization must never copy another player's health, hearts, rupees, wallet, ammunition, equipment, keys, songs, or personal reward claims.
- Session start/resume uses compatible saved WorldStates from participating players; no single participant's snapshot is authoritative (D-039). Declines, mutable conflicts, cross-campaign operations, and backup requirements follow D-058–D-062 and the relevant RFCs.
- Shared campaign progression includes area-specific clocks/day/night, campaign-wide age/time travel, exploration, stable mechanisms, doors, semantic story/dungeon milestones, and shared boss state. Personal progression and individual reward claims remain local.
- Small keys are personal; their pickup locations are globally consumed and unlocked doors are shared. Maps, compasses, and boss keys are personal; map/compass reward locations are individually claimable. Skulltula mode follows D-018 and D-026–D-029.
- Vanilla co-op comes first; Randomizer support is deferred. Keep campaign settings small and testing practical. Prefer isolated local clients, existing SoH debug/warp tools, a few test saves, and automated state tests.

See [DECISIONS.md](DECISIONS.md) for confirmed requirements, [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md) for the conceptual session model, [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md) for D-039 merge design, and [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md) for event durability and recovery design.

## Technical architecture

- Local persistence is built around the existing `gSaveContext` model with versioned world/player sections in one save container; TASK-004's implementation and checkpoint gates are documented in [TASK-004_SAVE_MANAGER_PLAN.md](TASK-004_SAVE_MANAGER_PLAN.md).
- Anchor is a temporary relay, not durable campaign storage. Accepted campaign progress is persisted in participant-local saves; no paid always-on server or database is required (D-011). D-070 defines primary/backup and verified-checkpoint recovery policy; technical proposals are in RFC-004.
- Core co-op logic belongs in common Shipwright code. HarkinianPad is the iOS/iPadOS wrapper/build layer; libultraship remains a platform/engine dependency; Anchor provides session transport. See [REPO_MAP.md](REPO_MAP.md) for repository roles and source-reference orientation.
- D-072/D-073 approve A9 design direction only. Exact encoding, serialized shape, schema/version, compatibility, migration, and implementation mechanics remain technical work; see [RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md](RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md).

## Platforms and constraints

- Targets: iOS/iPadOS, macOS Intel and Apple Silicon, Windows x64, and Linux (CachyOS is a priority test environment). Consoles are out of scope.
- All clients need compatible game, protocol, and save-schema identities. Avoid required paid services/build infrastructure and GitHub-hosted ARM64 runners.
- Desktop family members should build from source using guided platform scripts; do not require distributing prebuilt desktop executables.
- The owner does not manually write C++ or project code. AI agents handle implementation when a task explicitly authorizes it; the owner makes design decisions and runs practical tests.

## Where to look

- Live task, checkpoint, current source revision, blockers, and next action: [CURRENT_TASK.md](CURRENT_TASK.md).
- Owner decisions and authorization: [DECISIONS.md](DECISIONS.md).
- AI workflow: [AI_HANDOFF.md](AI_HANDOFF.md).
- RFC lifecycle/status: [FEATURE_RFCS.md](FEATURE_RFCS.md).
- Session architecture: [SESSION_STATE_MODEL.md](SESSION_STATE_MODEL.md).
- D-039 merge contract: [D039_MERGE_CONTRACT.md](D039_MERGE_CONTRACT.md).
- Repository roles and source references: [REPO_MAP.md](REPO_MAP.md).
- Build and test evidence: [BUILD_HISTORY.md](BUILD_HISTORY.md), [TEST_MATRIX.md](TEST_MATRIX.md), and task-specific reports.
