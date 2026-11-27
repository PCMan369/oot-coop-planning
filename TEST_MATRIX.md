# Co-op Acceptance Test Matrix

These tests translate confirmed rules into observable pass/fail scenarios. Expand them as implementation details are agreed.

## Persistent world/player save separation

| ID | Scenario | Expected result |
|---|---|---|
| WPS-01 | Player A earns rupees/items/ammo; Player B's world is synchronized | B receives shared world changes only; B's own currency and personal state are unchanged |
| WPS-02 | Player B is absent while A/C advance the campaign | B receives the latest world state on return; B keeps B's own inventory and progression |
| WPS-03 | Session begins using Player A's selected world snapshot | Each participant's world-state component is aligned to the chosen campaign snapshot; no player-state component is imported from A |
| WPS-04 | Session start is interrupted during world-state propagation | No participant is left with a silently half-applied state; use rollback/retry or a recoverable transaction |
| WPS-05 | Player selects an older world snapshot | UI makes its age/progress visible and requires explicit confirmation; preserve a backup before overwrite (recommended safeguard) |
| WPS-06 | Save and reload a participant after both components have changed | WorldState and PlayerState both round-trip correctly and remain independently addressable |
| WPS-07 | Apply Player A's world snapshot to Player B | B's world component changes to A's selected snapshot; B's player component remains byte-for-byte or semantically unchanged |
| WPS-08 | Update/checkpoint only a player's personal data | The shared world component is not accidentally modified |
| WPS-09 | Update/checkpoint only the shared world | No rupees, ammo, health, equipment, keys, or other player-owned data are copied from the source player |
| WPS-10 | Migrate an older vanilla/Anchor save with no explicit world/player split | Migration preserves the old save's meaning, reports ambiguity safely, and never silently discards player data |

## Small keys and doors

| ID | Scenario | Expected result |
|---|---|---|
| KEY-01 | A claims a small key from a chest | A receives one key; the pickup location becomes empty for all players |
| KEY-02 | B opens the same chest after A | B receives no duplicate key |
| KEY-03 | A and B attempt to claim the same pickup concurrently | Only one claim succeeds; no duplicate key is created |
| KEY-04 | A spends a key on a locked door | A's personal key count decreases; the door becomes unlocked for the shared world |
| KEY-05 | B returns to the now-unlocked door | B can use the door without spending a second key |
| KEY-06 | A is absent while holding unspent keys | Those keys remain A's personal property; they are not silently transferred or duplicated |

## Session membership / disconnect

| ID | Scenario | Expected result |
|---|---|---|
| SES-01 | Four players complete 1/3 of a dungeon; A/B/C later reach 2/3 while D is absent | On return D sees 2/3 campaign progress but retains D's own rupees, Deku Nuts, items, and personal progression |
| SES-02 | One player disconnects during a shared switch/door event | The canonical world event is recorded once and is present after reconnect |
| SES-03 | All clients disconnect; Anchor process restarts | The campaign remains recoverable from durable storage or participant saves; RAM-only relay state is not the sole copy |

## Version compatibility

| ID | Scenario | Expected result |
|---|---|---|
| VER-01 | Windows and macOS clients built from the same multiplayer release | They can join and play together |
| VER-02 | CachyOS/Linux and iPadOS clients built from the same multiplayer release | They can join and play together |
| VER-03 | A client has a different network protocol or campaign save schema version | Join/load is blocked with a clear compatibility message |
| VER-04 | Same display app version but different gameplay source revision | Compatibility is decided by embedded build/protocol/schema IDs, not the display string alone |

## Cross-platform smoke test

- Windows x86_64 ↔ CachyOS x86_64
- Windows x86_64 ↔ macOS Intel
- Windows x86_64 ↔ macOS Apple Silicon
- macOS ↔ iPadOS/iOS
- Linux ↔ iPadOS/iOS
- Four mixed-platform clients in one campaign

## Test data hygiene

Use locally supplied, legally acquired game data. Do not commit ROMs, ROM-derived assets, or generated game archives to the planning repository or source-control history.
