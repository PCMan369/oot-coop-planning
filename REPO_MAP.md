# Existing Repository Map

> **Authority:** Non-authoritative, dated repository orientation and historical source map. Branch heads, pins, paths, and implementation status must be re-verified live before work. This file does not authorize changes or override CURRENT_TASK.md, DECISIONS.md, or primary technical records.

Snapshot date: 2026-11-27. Re-check all branch heads and pins before implementation; these are moving repositories.

## `PCMan369/Shipwright`

- Role: Main Ship of Harkinian source fork. Shared gameplay, save model, networking, pickups, dungeon interactions, enemy/boss synchronization belong here.
- Default branch: `develop` at `a353b6e7ceaf7e48e2b06ffda58a871ddffbb2ef` when inspected.
- Required HarkinianPad/Anchor branch: `anchor-ios-networking` at `ad4168a4e46be941e51965c6b9ad7ad891310030`.
- That branch is 113 commits ahead and 0 behind `develop` (merge base is the inspected `develop` head). It contains the iOS build integration and current Anchor-enabled app source. Do not casually replace it with `develop`, rebase it, or change the submodule pin.
- Fork ancestry: `PCMan369/Shipwright` is forked from `chrissotraidis/Shipwright`, whose upstream source is `HarbourMasters/Shipwright`.
- HarkinianPad's Anchor build branch pins this exact Shipwright commit; it is the best current candidate for a common source baseline across platforms, subject to desktop build verification.

### Save and Anchor code inspected at `ad4168a4...`

Important files:

- `soh/include/z64save.h` — persistent `SaveContext`, `Inventory`, and `ShipSaveContextData` structures.
- `soh/src/code/z_sram.c` — game save initialization/opening paths.
- `soh/src/code/z_ss_sram.c` — save storage calls through `Ctx_WriteSaveFile` / `Ctx_ReadSaveFile`.
- `soh/soh/Network/Anchor/JsonConversions.hpp` — JSON mapping for `Inventory`, `ShipSaveContextData`, and selected `SaveContext` fields.
- `soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp` — serializes a `SaveContext` snapshot and merges it into the receiving client's save.
- `soh/soh/Network/Anchor/Packets/RequestTeamState.cpp` — requests the current teammate/server-cached team snapshot.
- `soh/soh/Network/Anchor/Packets/UpdateDungeonItems.cpp` — synchronizes dungeon item flags and dungeon key counts.
- `soh/soh/Network/Anchor/Packets/GiveItem.cpp` — grants received items into the local save.
- `soh/soh/Network/Anchor/Packets/SetFlag.cpp` and `UnsetFlag.cpp` — event/scene flag replication.
- `soh/soh/Network/Anchor/HookHandlers.cpp` — save, item, flag, dungeon key, and selected actor hooks.
- `soh/soh/Network/Anchor/Menu.cpp` and `AnchorRoomWindow.cpp` — current room, admin, version, and seed UI.
- `soh/soh/Network/Network.cpp` — SDL_net TCP receive loop and null-terminated JSON framing.

### Existing behavior and design gaps

- `OnSaveFile` sends `UPDATE_TEAM_STATE` only for the base save section. A full team snapshot is tied to the normal game save path, not every world event.
- Current JSON `SaveContext` mapping includes both world-like and player-like data. `HandlePacket_UpdateTeamState` applies world flags and ultimately assigns received `inventory` after selective attempts to preserve local bottles/ammo. This is not the independent WorldState/PlayerState model.
- `Inventory` mixes personal fields (items, ammo, equipment, upgrades, defense hearts) with potentially shared/contended fields (quest items, dungeon items, dungeon keys, GS tokens). Ownership requires a field/bit-level audit, not copying the whole struct.
- `SaveContext` also contains rupees, health, magic, equipment state, scene flags, story flag tables, scarecrow songs, horse data, high scores, timers, quest state and other mixed data. A dedicated save-field ownership map is mandatory before serialization changes.
- `GIVE_ITEM` currently distributes a received item to teammates. That would wrongly copy individually earned rewards unless replaced with player-targeted grants/claim rules.
- `UPDATE_DUNGEON_ITEMS` currently shares dungeon item bits and key counts; the approved small-key rule instead requires a personal key count plus a globally consumed pickup claim and shared opened door.
- `SET_FLAG` / `UNSET_FLAG` and selected actor hooks are useful starting points for shared world interactions. They are bespoke and need coverage tests; this is not complete general actor synchronization.
- `PLAYER_UPDATE` sends avatar state every frame to clients in the same scene. It does not synchronize ordinary enemies or boss entities.
- `GAME_COMPLETE` is a final-completion notification, not a shared boss state/health/phase simulation.
- Existing client version handling compares a commit-derived version and displays mismatch warnings, but there is no explicit protocol version plus independently versioned WorldState/PlayerState schemas with formal handshake rejection.

The current Anchor implementation is a useful starting point for transport, remote avatars, flags, and selected mechanics. It is not already the shared-world/individual-progression system described in the decisions.

## `PCMan369/harkinianpad`

- Role: Native iOS/iPadOS app wrapper, touch/controller/UI integration, source pinning, and iOS build/package scripts. Core co-op rules should remain in shared Shipwright C++ code, not be duplicated in this wrapper.
- Default branch: `main` at `2a0525a0211d034d4fd80f3e3741f61552b11c00` when inspected. Its `sources.lock.json` pins `chrissotraidis/Shipwright@2c8d4fb...`, an older source line without the current user Anchor branch.
- Anchor symbol-check branch: `codemagic/anchor-ios-symbol-check` at `7b1f5f4abf72d060adb5d137692ab57b497fd4da`.
- **Active iOS build branch (owner-confirmed):** `codemagic/anchor-ios-unsigned-ipa` at `e0d0b63e59340627034c7ae11ae8e840a30bed34`, 10 commits ahead and 0 behind `main` when inspected. This is the branch the owner currently uses to build the iOS app.
- Both Anchor build branches use the intended source pins `PCMan369/Shipwright@ad4168a4...` and `chrissotraidis/libultraship@3aef4880...`; verify the lock file in the exact branch being built rather than assuming default `main` has those pins.
- The pinned source set also includes Torch at `2ab12fe9660aec04e02ee89fe81baed304a1a1d6`.
- `scripts/build-ios.sh --device` builds an unsigned iOS device `.app`; `scripts/package-ios.sh` separately validates and packages a local IPA.
- The `codemagic/anchor-ios-symbol-check` workflow compiles the app and checks Anchor/SDL2_net symbols plus local-network usage metadata. It explicitly does **not** package or upload an IPA.
- The `codemagic/anchor-ios-unsigned-ipa` branch's `codemagic.yaml` adds a separate unsigned-IPA workflow, including packaging and post-package checks. This is workflow configuration, not proof that an actual build passed.
- The repository's GitHub Actions iOS workflow uses a standard macOS runner, compiles the unsigned app, and includes repository/build checks.

## `chrissotraidis/libultraship` / `Kenix3/libultraship`

- Role: Shared Shipwright engine/platform dependency and SDL integration.
- HarkinianPad pin: `chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd`; upstream base is `Kenix3/libultraship@da6daf1a50a5e46d6641408d52227e31e85e46df`.
- The fork includes iOS UIKit scene-startup, window ownership, orientation, and window-resizing fixes for SDL 2.32.10 under modern iOS SDKs (`cmake/dependencies/patches/sdl2-uikit-scenes.patch` and `sdl2-uikit-window-ownership.patch`).
- Its patch helper deliberately preserves dependency edits and errors on incompatible patch state instead of resetting the dependency.
- Preserve this pinned fork relationship while working on iOS. Do not move gameplay/co-op state logic into libultraship.

## `garrettjoecox/anchor`

- Role: Generic Go relay for Anchor packets. Game-specific state interpretation is in Shipwright.
- Inspected `main` commit: `55971905898c5716d9e14896034b02d676eeda36`.
- Room/client maps, room state, `Team.state`, and team event queues are held in process memory. No durable campaign database or shutdown persistence path was found in the inspected server code.
- Inactive rooms are cleaned up after `INACTIVITY_TIMEOUT = 5 minutes`.
- Team event queue is bounded by `MAX_TEAM_QUEUE = 512`; old events can be discarded when it overflows. The server also bounds outgoing client queues and packet size.
- A `REQUEST_TEAM_STATE` can be forwarded to a connected teammate; otherwise the server returns the last in-memory team snapshot and queued events. This cache disappears with a server restart or room deletion.
- `UPDATE_TEAM_STATE` replaces the cached snapshot and clears its team queue.
- Room owner identity is tracked, but the current server does not enforce owner-only authorization for room-state changes; current client UI hides admin controls based on owner identity, which is not server-side security.
- This is appropriate as a live relay/cache, not the durable campaign store. Under D-011, there is no need to add a database just to preserve progress: participants' saved WorldState/PlayerState components must do that job.
- New event/snapshot protocol should include revision IDs, deduplication, gap detection, and durable checkpoint acknowledgment so transient relay queue loss cannot silently become permanent campaign loss.

## Recommended responsibility split (proposal)

- Shipwright: gameplay hooks, world/player state model, pickup/door rules, enemy/boss replication, version handshake.
- libultraship: only platform/network/system facilities genuinely needed by the shared game; avoid game-rule logic here.
- HarkinianPad: iOS/iPadOS application shell, input/UI/build integration; no separate implementation of co-op game rules.
- Anchor server: temporary session transport, membership/authorization, and state/event relay. D-011 assigns durable campaign persistence to participant-local WorldState/PlayerState saves; a permanent Anchor database is not required. Server-side authority/authorization details remain a future design task.
- Planning repository: decisions, source pins, roadmap, tests, build matrix, conversation handoff.
