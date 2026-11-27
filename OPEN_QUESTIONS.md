# Open Questions and Proposed Safeguards

These are not yet owner-approved requirements. Keep them here until resolved.

## Persisted world/player save layout

1. Should WorldState and PlayerState be separate physical files, or separate independently serialized records/sections in one save container? The requirement is logical and serialized separation; the physical layout remains open.
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain this design?
3. What is the exact field-by-field ownership map between world and player state?
4. How should older vanilla/Anchor saves migrate into the separated format without losing or duplicating progress?

## Session world-source selection

1. Should the source list show every participant's most recent world snapshot, or only snapshots for the selected campaign ID?
2. What should the UI show before the admin confirms: owner, timestamp, dungeon/quest progress, campaign name/ID, revision, and last-session summary are proposed.
3. Should only the room owner/admin select the source, or can the group vote / another designated player decide?
4. Should the source snapshot be copied to all participant-local world saves at session start, at each accepted world event/checkpoint, at session end, or all three?
5. Preserve an automatic pre-overwrite backup and allow restoring it? Strongly recommended to prevent an accidental stale-world selection from destroying progress.
6. If one player has an older world snapshot, should it be marked out of date and require an extra confirmation before it can be selected?
7. Is a campaign permanently tied to one world identity, or can a group deliberately branch/reseed it from another player's world snapshot?

## World state and personal state schema

1. Are heart containers/heart pieces, health capacity, magic capacity, bottles, equipment, songs, quest items, and trade items personal or shared?
2. Which collectibles are globally unique, individually repeatable, or controlled by the SoH/co-op option?
3. Are maps/compasses shared, personally awarded, or configurable?
4. How are player-specific events/cutscenes handled when the campaign world event is shared?
5. Are keys always personal, including boss keys and special keys, or is the confirmed rule specifically for small keys? The current explicit requirement covers small keys.

## SoH / co-op settings

1. Which uncertain mechanics should expose SoH behaviour versus Co-op behaviour?
2. Which settings are selected by the session admin, and which can each player control locally?
3. Do settings become locked after the first world mutation, or can the admin change them mid-campaign?
4. What is the default for a new campaign: SoH behaviour or co-op behaviour?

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
2. Is vanilla OoT the sole first target, with randomizer compatibility deferred?
3. Which devices are available for regular Apple Silicon Mac validation, and who can run those tests?
