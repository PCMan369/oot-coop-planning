# Open Questions and Proposed Safeguards

This file contains unresolved owner decisions and technical questions. Confirmed requirements are recorded in DECISIONS.md.

## Persisted world/player save layout

1. **Resolved by approved RFC-001 (D-035):** use one save container with separate versioned `world` and `player` sections, plus preserved local U/T data and unchanged sibling SaveManager sections. (TASK-003 will validate the offline split/recombine model before any SaveManager integration.)
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain the design?
3. What is the exact field-by-field ownership map, including mixed bitfields and fields whose meaning changes by context?
4. How should older vanilla/Anchor saves migrate into the separated format without losing, duplicating, or incorrectly classifying progress?
5. Which health upgrades, heart pieces/containers, bottles, equipment, trade items, songs and other quest rewards are personal or shared? *(The owner-approved A/B/C/U categories and boundaries are now in D-031 and RFC-001 §1.4. Trade-chain bottles and other U-class rewards remain unsynchronized until separately classified.)*

## Session WorldState merge and joining

D-039 resolves the core rule: session start/resume merges every participating player's compatible saved WorldState. No single participant's snapshot is authoritative. The following implementation details remain open:

1. What exact compatibility checks are required before snapshots can be merged (campaign ID, quest identity, schema version, mask version, and any campaign-rule identity)? How should incompatible or unrelated campaign saves be presented?
2. Which WorldState fields are monotonic achievements, and what is the correct merge operation for each field? The implementation must preserve all valid progress without assuming numeric maximum or bitwise OR globally.
3. What explicit conflict rules should apply to non-monotonic or mutable fields such as campaign clock/time-of-day, current age/time-travel state, switches/mechanisms that can toggle, active boss health/phase, or other transient shared state?
4. How should unresolved field conflicts be presented, and should session start be blocked until every field has an approved deterministic rule?
5. How should the merged WorldState revision be generated? A higher revision or newer timestamp on one participant's save must not make that entire snapshot the winner.
6. Which snapshot provenance should appear in the merge preview (participant, save time, revision, progress contributed, compatibility, and conflicts)?
7. How should stale/offline participant saves, deliberate campaign forks/reseeding, and participants who decline the join confirmation be handled without losing otherwise unique progress?
8. Should every current participant's save contribute before each participant confirms applying the merged result, or should a participant who declines be excluded from the merge inputs? The local save of anyone who declines must remain untouched.

Do not reintroduce a single-source selector as a fallback for unresolved merge conflicts.

## Small-key availability and disconnect soft-locks

1. Under D-004, the first player to collect a small key owns it personally, while the pickup location becomes unavailable to everyone else. Could this leave the rest of the party unable to progress if that player disconnects or keeps the key? Revisit whether small-key locations should be individually claimable (as maps/compasses are under D-026) or whether another recovery rule is needed. Consider dungeon key-balance/challenge implications before changing D-004. **No decision made; current D-004 remains in force.**

## Shared clock, age, and world interactions

1. What exact clock rules should apply during pauses, menus, scene transitions, and when all players are inactive?
2. How should time-changing actions such as Sun's Song be arbitrated when participants trigger them near-simultaneously?
3. Which age-dependent actor, event, and cutscene states need explicit shared progression handling beyond the current age value?
4. How should Epona availability and each player's separate riding instance be represented across scene changes, disconnections, and save/load?

## Collectibles and reward claims

1. Which other collectible locations are globally unique versus independently claimable by each player? *(The owner-approved A/B/C/U categories are in D-031 and RFC-001 §1.4. Remaining U entries and chest/world-mechanism coupling still require technical classification; they must not be synchronized by default.)*
2. Are there additional non-catalogue story rewards that need per-player claim records beyond the owner-approved categories in D-031? Classify any additions before adding them to a mask version.
3. How should player-specific reward presentation work when a shared dungeon/boss is already complete before a player reaches the reward location?

## Co-op settings

1. Which additional mechanics, if any, genuinely need a SoH behaviour versus Co-op behaviour option?
2. Should campaign rules be locked at campaign creation, or can the host change permitted options later? Any change must be synchronized and clearly presented to all participants.

## Durability, checkpointing, and authority

The v1 policy for questions 1–4 is owner-approved in D-034:

1. A critical event is committed only after its required data is validated and durably written on the current authoritative participant's device. When both WorldState and PlayerState change, both are committed together.
2. Critical claims and progression milestones are durably written before broadcast. Other participants may persist and acknowledge their mirrors after receipt; their acknowledgements do not block continued play.
3. Acknowledged critical claims and milestones have a zero-loss window. Noncritical WorldState-only changes may batch for at most 30 seconds, with earlier flushes on scene exit, explicit save, app backgrounding, or clean shutdown.
4. Version 1 uses full atomic snapshots plus a verified `.prev` copy, not a journal. The implementation must verify platform-appropriate file and directory flush/sync behavior; re-parse and rename alone are insufficient proof of power-loss durability.

Still unresolved:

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
