# Existing Repository Map

Snapshot date: 2026-11-27. Re-check all branch heads and pins before implementation; these are moving repositories.

## `PCMan369/Shipwright`

- Role: Main Ship of Harkinian source fork where core gameplay changes and Anchor integration live.
- Default branch: `develop` at `a353b6e7ceaf7e48e2b06ffda58a871ddffbb2ef` when inspected.
- Relevant branch: `anchor-ios-networking` at `ad4168a4e46be941e51965c6b9ad7ad891310030` when inspected.
- The `anchor-ios-networking` branch is 113 commits ahead of `develop` at the time of inspection; it contains the iOS build integration and changes needed for the iOS/Anchor build. Do not casually rebase or replace this branch with `develop`.
- Fork ancestry: `PCMan369/Shipwright` is a fork of `chrissotraidis/Shipwright`, whose source repository is `HarbourMasters/Shipwright`.
- Anchor source location: `soh/soh/Network/Anchor/`.
- Network foundation: `soh/soh/Network/Network.*` uses SDL_net TCP and null-delimited JSON packets.

### Existing Anchor implementation observed

- Player avatars/positions are synchronized with `PLAYER_UPDATE` packets.
- Team save recovery uses `REQUEST_TEAM_STATE` and `UPDATE_TEAM_STATE`.
- World/event synchronization includes `SET_FLAG`, `UNSET_FLAG`, entrance discovery, randomizer check status, room state, and other event packets.
- Item synchronization includes `GIVE_ITEM` and `UPDATE_DUNGEON_ITEMS`.
- `UPDATE_DUNGEON_ITEMS` currently synchronizes dungeon item bits and dungeon key counts; it is not the required globally unique chest/pickup claim ledger.
- `UPDATE_TEAM_STATE` sends a `SaveContext` and the receiver merges selected fields. This currently mixes shared progression with personal data at the save-structure level and is not the desired clean two-layer data model.
- `HookHandlers.cpp` contains hooks for selected world mechanisms and doors, but not a generic shared ordinary-enemy/boss synchronization system.
- `RoomState` includes a broad `syncItemsAndFlags` option plus PvP/location/teleport settings. A per-feature SoH/co-op settings model may be needed.

## `PCMan369/harkinianpad`

- Role: Native iOS/iPadOS wrapper, touch/controller/UI integration, pinned source assembly, and iOS build scripts.
- Default branch when inspected: `main` at `2a0525a0211d034d4fd80f3e3741f61552b11c00`.
- Relevant working branch: `codemagic/anchor-ios-symbol-check` at `7b1f5f4abf72d060adb5d137692ab57b497fd4da`.
- Other relevant branch: `codemagic/anchor-ios-unsigned-ipa`.
- The default `main` branch's `sources.lock.json` pins an older HarkinianPad/Shipwright source line (`chrissotraidis/Shipwright@2c8d4fb...`). The inspected Anchor symbol-check branch pins the user's `PCMan369/Shipwright@ad4168a...` iOS networking branch instead. Always inspect the lock file on the exact branch being built.
- `scripts/build-ios.sh --device` produces an unsigned iOS device `.app` under `build-ios-soh/soh/Release-iphoneos/HarkinianPad.app`.
- The inspected `codemagic/anchor-ios-symbol-check` workflow is a compile + symbol verification job and explicitly does not package an IPA.
- `.github/workflows/ios-build.yml` performs an unsigned iOS build on a standard macOS GitHub runner.

## `chrissotraidis/libultraship` and `Kenix3/libultraship`

- Role: libultraship dependency used by Shipwright.
- The iOS HarkinianPad lock inspected on the Anchor symbol-check branch pins `chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd`.
- This fork carries SDL2 UIKit scene/window ownership and orientation patches for iOS. Keep that exact dependency relation in mind when adjusting Shipwright's submodule.

## `garrettjoecox/anchor`

- Role: Existing Go client/server relay for Anchor packets.
- Uses room/team state and forwards packets; game-specific interpretation happens in the Shipwright client.
- `Team.state`, event `queue`, room state, and room/client maps are held in memory in the current server implementation.
- Queued team events are bounded (`MAX_TEAM_QUEUE` is 512); the server may drop older queued events after overflow.
- Inactive rooms are removed after five minutes (`INACTIVITY_TIMEOUT`).
- No durable campaign database was present in the inspected source. A server restart or room cleanup must not be assumed to preserve a campaign.

## Recommended responsibility split (proposal)

- Shipwright: gameplay hooks, world/player state model, pickup/door rules, enemy/boss replication, version handshake.
- libultraship: only platform/network/system facilities genuinely needed by the shared game; avoid game-rule logic here.
- HarkinianPad: iOS/iPadOS application shell, input/UI/build integration; no separate implementation of co-op game rules.
- Anchor server: session transport, membership/authorization, state/event relay and, if required, persistence. Durable campaign ownership/storage design remains open.
- Planning repository: decisions, source pins, roadmap, tests, build matrix, conversation handoff.
