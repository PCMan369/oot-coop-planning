# Open Questions and Proposed Safeguards

This file contains unresolved owner decisions and technical questions. Confirmed requirements are recorded in DECISIONS.md.

## Persisted world/player save layout

1. **Resolved by approved RFC-001 (D-035):** use one save container with separate versioned `world` and `player` sections, plus preserved local U/T data and unchanged sibling SaveManager sections. (TASK-003 will validate the offline split/recombine model before any SaveManager integration.)
2. What existing SoH save slots, file formats, versioning, and platform storage rules constrain the design?
3. What is the exact field-by-field ownership map, including mixed bitfields and fields whose meaning changes by context?
4. How should older vanilla/Anchor saves migrate into the separated format without losing, duplicating, or incorrectly classifying progress?
5. Which health upgrades, heart pieces/containers, bottles, equipment, trade items, songs and other quest rewards are personal or shared? *(The owner-approved A/B/C/U categories and boundaries are now in D-031 and RFC-001 §1.4. Trade-chain bottles and other U-class rewards remain unsynchronized until separately classified.)*

## Session WorldState merge and joining

D-039 and D-053–D-062 establish the owner-approved session merge policies. RFC-002 records the current design. Remaining work is technical/source verification, not additional player-facing policy decisions:

1. **Logical scene-to-area mapping:** source indicates the loaded scene, not individual room, owns the time settings. Build a stable sceneNum-to-areaId map and group scene variants representing the same gameplay area where appropriate.
2. **Area clock representation:** define active occupied-area clocks and what happens when the last participant leaves. nightFlag is derived from dayTime; the semantics of totalDays and day-transition counters need further source review.
3. **Sun's Song arbitration:** represent one idempotent transition per area and coalesce later activations while that transition is active.
4. **Partial dungeon milestone map:** create named shared milestones, using world.completion as a candidate ledger. Existing switch/clear flags cannot be unioned indiscriminately; the blue-warp completion/reward paths and all-U randomizerInf need explicit separation before any legacy derivation.
5. **Other mutable WorldState:** establish safe rules for other switches/mechanisms and defer active boss-state conflict handling to the boss feature design.
6. **Provenance and digest:** specify persisted contributor records, semantic comparison, and deterministic digest canonicalization.
7. **Campaign names and backup implementation:** choose the exact metadata/storage representation for human-readable campaign names and the retained original-campaign backup, including backup naming/collision and restore behavior.
8. **Hard compatibility boundaries:** verify the exact quest/schema/mask/rule/protocol identities that cannot be merged. A lower revision or older checkpoint from the same compatible campaign remains a valid input; a player who was offline contributes when they return and join a later reconciliation.

Player-facing policies now settled:
- Same-campaign auto-reconciliation never silently combines different campaign IDs. A deliberate cross-campaign merge/import is a separate, clearly warned, explicitly confirmed operation that names both campaigns and retains an untouched separate backup of the source campaign (D-062).
- When participants cannot agree on a mutable-field conflict, the current Anchor session admin makes the final field-specific choice (D-060). The conflict blocks startup until decided; participants may still decline and trigger recalculation.
- For a campaign age change, connected participants are offered a magical teleport to the Temple of Time. Accepting teleports them without normal requirements; declining or not responding leaves them in place and does not block the shared age transition (D-061).
- Same-scene rooms share the SoH scene time context; a room-by-room clock key is not supported by the current source model. A logical scene grouping is the starting point for area mapping, not yet a completed grouping decision.
- The v1 ownership mask remains immutable. Current source evidence supports shared room/floor exploration, but does not support broad sharing of switch or clear flags.

No participant's PlayerState or local U/T data may be changed by reconciliation. Never reintroduce a whole-snapshot source selector as a fallback for conflicts or older saves.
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
