# Open Questions and Proposed Safeguards

This file contains unresolved owner decisions and technical questions. Confirmed requirements are recorded in DECISIONS.md.

## Persisted world/player save layout

1. **Resolved by approved RFC-001 (D-035):** use one save container with separate versioned `world` and `player` sections, plus preserved local U/T data and unchanged sibling SaveManager sections. (TASK-003 will validate the offline split/recombine model before any SaveManager integration.)
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain the design?
3. What is the exact field-by-field ownership map, including mixed bitfields and fields whose meaning changes by context?
4. How should older vanilla/Anchor saves migrate into the separated format without losing, duplicating, or incorrectly classifying progress?
5. Which health upgrades, heart pieces/containers, bottles, equipment, trade items, songs and other quest rewards are personal or shared? *(The owner-approved A/B/C/U categories and boundaries are now in D-031 and RFC-001 §1.4. Trade-chain bottles and other U-class rewards remain unsynchronized until separately classified.)*

## Session WorldState merge and joining

D-039 and D-053–D-059 establish the session merge requirements and owner-approved policies. RFC-002 records the current design proposal. Remaining questions are implementation/design details that must be settled before runtime reconciliation:

1. **Gameplay-area identity:** what stable grouping of rooms constitutes one shared-time area, and how does the game determine area membership at scene transitions?
2. **Area clock representation:** how should the current time/day state for an occupied area be represented in WorldState without creating a custom background clock or extra persistence behavior for empty areas/between sessions? RFC-001's single global clock shape needs a reviewed amendment before implementation.
3. **Sun's Song arbitration:** how should near-simultaneous activations in one area be coalesced into one group transition without cancelling or duplicating it?
4. **Temple of Time group transition:** what happens while participants are travelling, waiting, disconnected, or unable to reach the Temple when an age change is initiated? The player-facing direction is group transition, not independent age changes.
5. **Partial dungeon milestone map:** identify each shared, independently meaningful dungeon/story milestone from source behavior. Keep personal rewards/claims and U-class data separate; do not infer a milestone from an unverified flag.
6. **Other mutable WorldState:** define safe conflict behavior for switches, mechanisms, transient puzzle state, and any future active boss state. Water Temple's three level flags are one shared mutually exclusive state (D-056); active boss health/phase remains subject to the boss feature design.
7. **Compatibility UX:** confirm the exact user-facing behavior for saves with a different campaign identity, quest, schema, mask, or campaign-rule identity. Such inputs must not be blended.
8. **Forks and stale saves:** define deliberate campaign fork/reseed behavior and how stale/offline participant snapshots are identified without silently discarding valid progress.
9. **Join summary and consent UI:** define a practical summary of combined milestones, conflicts, contributors, and revisions. If someone declines, remove them and recalculate; obtain fresh acceptance from everyone remaining. Required unresolved conflicts block startup (D-058).
10. **Provenance representation:** specify where contributor IDs, input revisions/content identities, merge-policy version, result digest, and coordinator/publisher identity are stored and displayed. D-059 defines their meanings but not the final schema.
11. **Revision/digest canonicalization:** define semantic-content comparison and canonical digest inputs so different clients produce the same result. D-059's revision behavior remains the requirement.
12. **Persistent application dependency:** safe application requires a recoverable backup and a split-aware WorldState write path. Do not implement or bypass the current SaveManager split-format write refusal; this must be authorized separately and coordinated with Checkpoint 5.

No participant's PlayerState or local U/T data may be changed by reconciliation. Do not reintroduce a single-source selector as a fallback for unresolved conflicts.

## Small-key availability and disconnect soft-locks

1. Under D-004, the first player to collect a small key owns it personally, while the pickup location becomes unavailable to everyone else. Could this leave the rest of the party unable to progress if that player disconnects or keeps the key? Revisit whether small-key locations should be individually claimable (as maps/compasses are under D-026) or whether another recovery rule is needed. Consider dungeon key-balance/challenge implications before changing D-004. **No decision made; current D-004 remains in force.**

## Shared clock, age, and world interactions

Owner-approved behavior is recorded in D-012–D-013 and D-053–D-055:

- Participants in the same gameplay area share that area's time/day-night state; different areas may have different local times and normal SoH time rates.
- Sun's Song affects everyone in the current area and no one in another area.
- Empty-area and between-session behavior follows normal SoH behavior; no added background clock or special persistence system is requested.
- Age is campaign-wide. The intended age-change experience reunites participants at the Temple of Time.

Remaining technical details: gameplay-area boundaries, representation of area time in the save schema, simultaneous Sun's Song arbitration, and the exact group waiting/travel flow for Temple of Time transitions. Epona's shared unlock and personal riding instances remain under D-015.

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
