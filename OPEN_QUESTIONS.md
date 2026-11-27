# Open Questions and Proposed Safeguards

These are not yet owner-approved requirements. Keep them here until resolved.

## Session world-source selection

1. Should the source list show every participant's most recent world snapshot, or only snapshots for the selected campaign ID?
2. What should the UI show before the admin confirms: owner, timestamp, dungeon/quest progress, campaign name/ID, and last session summary are proposed.
3. Should only the room owner/admin select the source, or can the group vote / another designated player decide?
4. Should the source snapshot be copied to all participant-local world saves at session start, at each accepted world event/checkpoint, at session end, or all three?
5. Preserve an automatic pre-overwrite backup and allow restoring it? Strongly recommended to prevent an accidental stale-world selection from destroying progress.
6. If one player has an older world snapshot, should it be marked `out of date` and require an extra confirmation before it can be selected?
7. Is a campaign permanently tied to one world identity, or can a group deliberately branch/reseed it from another player's world snapshot?

## World state and personal state schema

1. Exact list of fields in shared world state versus player state.
2. Are heart containers/heart pieces, health capacity, magic capacity, bottles, equipment, songs, quest items, and trade items personal or shared?
3. Which collectibles are globally unique, individually repeatable, or controlled by the SoH/co-op option?
4. Are maps/compasses shared, personally awarded, or configurable?
5. How are player-specific events/cutscenes handled when the campaign world event is shared?
6. Are keys always personal, including boss keys and special keys, or is the confirmed rule specifically for small keys? The current explicit requirement covers small keys.

## SoH / co-op settings

1. Which uncertain mechanics should expose `SoH behaviour` versus `Co-op behaviour`?
2. Which settings are selected by the session admin, and which can each player control locally?
3. Do settings become locked after the first world mutation, or can the admin change them mid-campaign?
4. What is the default for a new campaign: SoH behaviour or co-op behaviour?

## Hosting and persistence

1. Where is the canonical campaign snapshot durably stored if no paid always-on server is allowed?
2. Can each player keep a local mirror of the shared world state, with the Anchor server acting only as a live relay?
3. What is the fallback if the current host/admin goes offline during a session?
4. Is an export/import campaign file an acceptable recovery mechanism?
5. How should simultaneous world events be ordered and de-duplicated?

## Platform/build distribution

1. Should the planning repository and eventual source repositories be public? Public repositories allow standard GitHub-hosted Actions use without a runner charge; private usage is subject to included compute and billing rules.
2. Should macOS builds be native per architecture, or should we attempt a universal Intel + Apple Silicon output where dependencies permit it?
3. What is the minimum supported macOS version and Linux baseline?
4. For mobile, should the owner build/share an unsigned IPA, or should family members build/sign their own?
5. The desktop start page can be HTML, but actual compilation needs platform scripts. Is a one-command PowerShell/Bash build launcher acceptable?

## Testing scope

1. The four-player scenario is a required test case. Is four also the intended maximum player count, or should the architecture remain open to more?
2. Is vanilla OoT the sole first target, with randomizer compatibility deferred?
3. Which devices are available for regular Intel Mac, Apple Silicon Mac, Windows, Linux, iPhone, and iPad validation?
