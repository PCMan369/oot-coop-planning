# Co-op Acceptance Test Matrix

These tests translate confirmed rules into observable pass/fail scenarios. Expand them as implementation details are agreed.

## Persistent world/player save separation

| ID | Scenario | Expected result |
|---|---|---|
| WPS-01 | Player A earns rupees/items/ammo; Player B's world is synchronized | B receives shared world changes only; B's own currency and personal state are unchanged |
| WPS-02 | Player B is absent while A/C advance the campaign | B receives the latest world state on return; B keeps B's own inventory and progression |
| WPS-03 | Session begins using Player A's selected world snapshot | Each participant's world-state component is aligned to the chosen campaign snapshot; no player-state component is imported from A |
| WPS-04 | Session start is interrupted during world-state propagation | No participant is left with a silently half-applied state; use rollback/retry or a recoverable transaction |
| WPS-05 | Player selects an older world snapshot | UI makes its age/progress visible and requires explicit confirmation; preserve a backup before overwrite |
| WPS-06 | Save and reload a participant after both components have changed | WorldState and PlayerState both round-trip correctly and remain independently addressable |
| WPS-07 | Apply Player A's world snapshot to Player B | B's world component changes to A's selected snapshot; B's player component remains byte-for-byte or semantically unchanged |
| WPS-08 | Update/checkpoint only a player's personal data | The shared world component is not accidentally modified |
| WPS-09 | Update/checkpoint only the shared world | No rupees, ammo, health, equipment, keys, scarecrow songs, or other player-owned data are copied from the source player |
| WPS-10 | Migrate an older vanilla/Anchor save with no explicit world/player split | Migration preserves the old save's meaning, reports ambiguity safely, and never silently discards player data |
| WPS-11 | A participant declines the campaign-world confirmation | Their local save and WorldState remain untouched |
| WPS-12 | A participant accepts the campaign-world confirmation | Only WorldState is replaced; PlayerState remains unchanged and a recoverable pre-replacement WorldState backup exists |
| WPS-13 | A joining player receives the difference summary | The summary identifies meaningful changes such as age/time, completed dungeons, story milestones, and major unlocks; a simple confirmation prompt is acceptable as the initial fallback |

## Shared clock and age

| ID | Scenario | Expected result |
|---|---|---|
| TIME-01 | One player advances the day/night clock | Every participant observes the same world time and day/night state |
| TIME-02 | Players enter different scenes while time advances | Their scenes reflect the same campaign clock rather than independent local clocks |
| AGE-01 | One player triggers a child/adult time-travel progression change | The shared campaign age changes for all participants |
| AGE-02 | A player joins after the campaign changes age | After confirmation, the joining player loads the campaign age without losing personal progression |
| AGE-03 | A player tries to remain in a different age from the campaign | The game prevents or resolves the mismatch; different ages are not maintained within one campaign |

## Exploration, dungeon items, and keys

| ID | Scenario | Expected result |
|---|---|---|
| MAP-01 | Player A explores a dungeon room/floor | The discovery is reflected in shared exploration information for the other players |
| MAP-02 | Player A obtains a dungeon map or compass | Other players do not receive ownership of that map/compass item |
| DUN-01 | Player A obtains a boss key | The boss key remains in A's personal inventory; it is not copied to teammates |
| KEY-01 | A claims a small key from a chest | A receives one key; the pickup location becomes empty for all players |
| KEY-02 | B opens the same chest after A | B receives no duplicate key |
| KEY-03 | A and B attempt to claim the same pickup concurrently | Only one claim succeeds; no duplicate key is created |
| KEY-04 | A spends a key on a locked door | A's personal key count decreases; the door becomes unlocked for the shared world |
| KEY-05 | B returns to the now-unlocked door | B can use the door without spending a second key |
| KEY-06 | A is absent while holding unspent keys | Those keys remain A's personal property; they are not silently transferred or duplicated |

## Gold Skulltula collection modes

| ID | Scenario | Expected result |
|---|---|---|
| GS-01 | Campaign uses shared pickup mode; A collects a Skulltula | A receives one personal token and the location is consumed for everyone |
| GS-02 | Campaign uses shared pickup mode; B visits the same location later | B cannot collect another token from that globally consumed location |
| GS-03 | Campaign uses individual pickup mode; A collects a Skulltula | A receives one personal token; the same location remains available to other participants |
| GS-04 | Campaign uses individual pickup mode; B collects the same location | B receives one personal token; A cannot claim that location twice |
| GS-05 | Participants join with different local Skulltula settings | The campaign's single selected mode is applied consistently; clients cannot use conflicting modes |
| GS-06 | Two players claim the same Skulltula location at nearly the same time | The selected mode is enforced without duplicate claims by one player or incorrect global consumption |

## Story rewards and boss encounters

| ID | Scenario | Expected result |
|---|---|---|
| REW-01 | A completes a dungeon and defeats its boss | Dungeon completion and boss defeat become shared WorldState; A receives their personal reward |
| REW-02 | B visits that completed dungeon later | B can claim their personal Spiritual Stone without fighting the boss again |
| REW-03 | C and D later claim the same reward | Each gets their own personal copy once; no duplicate claim for an individual player |
| REW-04 | A shared boss takes damage from multiple players | All clients see one boss health/phase state; damage is not applied twice due to duplicated network events |
| REW-05 | One player disconnects during a boss fight | Rejoining clients recover the authoritative shared boss state and defeat/reward status |
| REW-06 | A boss is defeated while one participant is absent | The boss remains defeated globally; the absent participant can later claim their eligible personal reward |

## Personal songs and Epona

| ID | Scenario | Expected result |
|---|---|---|
| PERS-01 | A records a scarecrow song | The song is stored for A only; B's recording remains unchanged |
| EPONA-01 | A unlocks Epona | Epona becomes available to all participants as shared campaign progression |
| EPONA-02 | A and B ride Epona in separate instances | Each player's horse/riding state is independent; one player's position/control does not overwrite the other's |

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

### Executed owner smoke test — CachyOS ↔ Intel macOS (recorded 2026-12-13)

| ID | Scenario | Result | Evidence boundary |
|---|---|---|---|
| XP-SMOKE-01 | Run the same Shipwright revision (`477696e33992be6fd1ae50c1c72e47cd55c8d488`) on CachyOS x86_64 and Intel macOS x86_64; exercise existing Anchor connection/synchronization | PASS, owner-reported | Exact host/client direction, player count, reconnect sequence and synchronized event list were not captured. This is a basic smoke test, not exhaustive compatibility certification or a D-039 test. |

Related CachyOS save regression tests: transferred vanilla legacy save load → modify → save → close/reopen → reload passed; new save creation in a separate empty slot passed without damaging the old save. Manual copy, delete and Reset / Return to Spawn tests remain outstanding/not reported.

D-039's multi-participant WorldState merge is not implemented or tested by XP-SMOKE-01. Full details: [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md).
## Test data hygiene

Use locally supplied, legally acquired game data. Do not commit ROMs, ROM-derived assets, or generated game archives to the planning repository or source-control history.


## TASK-004 C5 closeout verification — 2026-12-20

| ID | Scenario | Result | Evidence boundary |
|---|---|---|---|
| C5-HOST-01 | Expanded standalone codec/storage/write-gate/atomic-save suite at ba54349 | PASS, 5/5 | CachyOS Linux x86_64; BH-008. |
| C5-COMP-01 | Targeted syntax-only compilation at ba54349 | PASS, 29/29 | GCC 16.2.1; three implementation units plus 26 selected consumers; BH-009. |
| C5-BUILD-01 | Full Linux game build/link at 7a730c5, followed by current-tip incremental rebuild/relink at ba54349 | PASS | Linux x86_64 only; the final changed modal translation unit was also syntax-checked at ba54349; BH-005. |
| C5-RUNTIME-01 | M2 INDETERMINATE warning and same-session write refusal | PASS | One-shot sandbox-only directory-fsync error; not a power-loss test; BH-006. |
| C5-RUNTIME-02 | Fresh-session slot reclassification and subsequent save | PASS | Disposable legacy save; BH-007. |
| C5-RUNTIME-03 | Split-save startup warning appears in main game window and dismisses | PASS | Synthetic split fixture; migration OFF. |
| C5-RUNTIME-04 | Two independent legacy slots load correctly | PASS | Slot 1 showed 17 rupees; Slot 2 showed 29 rupees. |
| C5-RUNTIME-05 | Partial save preserves sibling sections and the other slot | PASS | Only Slot 1 sohStats changed; Slot 2 remained byte-identical. |
| C5-RUNTIME-06 | New legacy slot creation, save, close, and reload | PASS | New Slot 2 retained the collected rupee; Slot 1 unchanged. |
| C5-RUNTIME-07 | Legacy file-select copy preserves source and removes destination sidecars | PASS | Source and copied destination hashes matched the known fixture; destination sidecar sentinels removed. BH-011. |
| C5-RUNTIME-08 | Legacy file-select erase and source-sidecar cleanup | NOT RUN | The in-game erase action was not performed; do not treat as a pass. |
| C5-PLATFORM-01 | iOS/iPadOS target compilation and device save/runtime behavior | DEFERRED | Accepted C5 limitation under D-076. |
| C5-MIGRATION-01 | Legacy-to-split migration in the game | NOT RUN / DEFERRED | Migration remained default-OFF; no normal save was migrated. |

These results close C5 as a bounded owner-accepted milestone. They do not certify hardware/power-loss durability, C6 recovery, atomic split-copy, or copy/erase concurrency. Normal split-format runtime writes remain disabled.