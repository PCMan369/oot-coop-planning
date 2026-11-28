# Open Questions and Proposed Safeguards

This file contains unresolved owner decisions and technical questions. Confirmed requirements are recorded in DECISIONS.md.

## Persisted world/player save layout

1. Should WorldState and PlayerState be separate physical files, or separate independently serialized records/sections in one save container? The logical and serialization separation is confirmed; the physical layout remains open pending the save audit.
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain the design?
3. What is the exact field-by-field ownership map, including mixed bitfields and fields whose meaning changes by context?
4. How should older vanilla/Anchor saves migrate into the separated format without losing, duplicating, or incorrectly classifying progress?
5. Which health upgrades, heart pieces/containers, bottles, equipment, trade items, songs other than scarecrow songs, and other quest rewards are personal, shared, or individually claimable? *(Partly resolved by D-024: songs, heart pieces, essential equipment and major rewards are personal and individually claimable. Bottles, trade items and the exact "major reward" list remain open — see RFC-001 §1.2.)*

## Session world-source selection and joining

1. Should the source list show every participant's most recent world snapshot, or only snapshots for the selected campaign ID?
2. Which metadata should appear in the source selector beyond the joining confirmation summary: owner, timestamp, campaign identity, revision, dungeon/quest progress, and last-session summary?
3. Should only the room owner/admin select the source, or can the group vote / another designated player decide?
4. At what points should the selected snapshot be copied to participant-local WorldState saves: session start, each accepted world event/checkpoint, session end, or a combination?
5. How should stale snapshots and deliberately branching/reseeding a campaign be represented?
6. What should happen to session membership when a participant declines the joining confirmation? The local save must remain untouched; whether they can remain in the room as a spectator is not yet decided.

## Shared clock, age, and world interactions

1. What exact clock rules should apply during pauses, menus, scene transitions, and when all players are inactive?
2. How should time-changing actions such as Sun's Song be arbitrated when participants trigger them near-simultaneously?
3. Which age-dependent actor, event, and cutscene states need explicit shared progression handling beyond the current age value?
4. How should Epona availability and each player's separate riding instance be represented across scene changes, disconnections, and save/load?

## Collectibles and reward claims

1. What should the default Gold Skulltula collection mode be for a new campaign?
2. Can the group change the Skulltula mode after collection has begun, or should it lock when the campaign first records a Skulltula claim?
3. Which other collectible locations are globally unique versus independently claimable by each player? *(Default per D-024: ordinary unique pickups are globally consumed unless classified as individual rewards; the explicit list is being derived in RFC-001.)*
4. Beyond the Spiritual Stones example, which major rewards should use per-player claim records, and which story milestones should be shared?
5. How should player-specific reward presentation work when a shared dungeon/boss is already complete before a player reaches the reward location?

## Co-op settings

1. Which additional mechanics, if any, genuinely need a SoH behaviour versus Co-op behaviour option?
2. Should campaign rules be locked at campaign creation, or can the host change permitted options later? Any change must be synchronized and clearly presented to all participants.

## Durability, checkpointing, and authority

The design direction is confirmed: Anchor's room/server lifetime must not determine campaign durability. The server can remain a temporary relay; participant-local WorldState and PlayerState save components are the durable copies. No paid always-on server or permanent Anchor database is required merely to retain progress.

Still unresolved:

1. What exactly counts as a committed world event, and at what point can the UI tell players it is saved?
2. Is the authoritative participant required to write the world event durably before broadcasting it, or should the event be committed only after one or more participant devices acknowledge their local checkpoint?
3. What is the intended maximum loss window for a sudden app/device/server crash? Should each unique pickup/door/boss transition be synchronously checkpointed, with less critical world data batched?
4. Should durable writes use a full snapshot each time, a journal/event log plus periodic snapshots, or a hybrid?
5. How should a host/admin handoff work if the current coordinator disconnects or shuts down?
6. Should a campaign export/import file be offered as an additional backup/recovery mechanism?
7. What exact server-side authorization is needed for selecting a world source, changing session rules, and accepting authoritative world events? The current Anchor room owner controls only client UI visibility; the relay does not enforce owner-only updates.
8. How should a participant recover when their local world mirror is older than the session's last saved revision and the former room/server no longer exists?
9. How should simultaneous events be ordered, deduplicated, and reconciled when a relay disconnects or a client misses an event?

## Platform/build distribution

1. Should macOS builds be native per architecture, or should we attempt a universal Intel + Apple Silicon output where dependencies permit it?
2. What is the minimum supported macOS version and Linux baseline?
3. For mobile, should the owner build/share an unsigned IPA, or should family members build/sign their own?
4. The desktop start page can be HTML, but actual compilation needs platform scripts. Is a one-command PowerShell/Bash build launcher acceptable?

## Testing scope

1. The four-player scenario is a required test case. Is four also the intended maximum player count, or should the architecture remain open to more?
2. Which devices are available for regular Apple Silicon Mac validation, and who can run those tests?
