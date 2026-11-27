# Conversation Log

Append dated entries whenever the project owner adds a decision or clarifies an existing one. Keep summaries focused on durable requirements; do not dump unrelated chat text here.

## 2026-11-27 — Initial co-op rules, platform scope, and build constraints

- Confirmed small-key ownership and globally consumed pickup locations: first claimant owns the key, everyone else sees the source empty, and unlocking a door is shared.
- Confirmed separate world and player progression, including the four-player absent-player example: late players catch up on campaign/dungeon progress but do not receive other players' rupees, Deku Nuts, or personal items.
- Added session-start world-source selection: an authorized person chooses one participant's saved world state as the seed; that world state is synchronized to the group without touching their player-state saves.
- Agreed to consider per-feature normal SoH versus co-op behaviour settings where the correct behaviour is uncertain; mandatory anti-duplication and save-separation rules are not optional.
- Limited current platform scope to iOS/iPadOS, macOS Intel/Apple Silicon, Windows, and Linux (CachyOS priority); consoles deferred.
- Confirmed every player must use the same multiplayer version at playtime.
- Confirmed no paid tooling/services and no dependency on GitHub ARM64 runners because previous ARM64 runner starts failed.
- Confirmed desktop family members should build their own copies from source using a simple guided workflow; mobile can be handled differently.
- Identified the need for durable world-state storage: the existing Anchor server keeps team/room state in memory and clears inactive rooms after five minutes.

## 2026-11-27 — Persisted save separation and project continuity

- Clarified that world state and player state should be separate components in each participant's persistent save data, not merely separated transiently when packets are sent.
- Confirmed that choosing a participant's world at session start applies that selected world component to the group while preserving every participant's own player component.
- Left the physical storage layout open: separate files versus separate records/sections in one save container should be decided after inspecting SoH save handling and migration constraints.
- Approved three project-continuity documents: feature RFCs, build history, and troubleshooting journal.
- Located the new public planning repository, PCMan369/oot-coop-planning, and will use it as the source of truth for planning decisions and AI handoffs.
