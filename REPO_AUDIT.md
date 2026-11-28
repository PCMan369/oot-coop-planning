# Repository Audit — 2026-11-27

This document preserves the preliminary source-level repository audit from 2026-11-27. It is historical evidence, not the live repository map or task status. For current repository roles/pins use `REPO_MAP.md`; for the completed detailed save audit use `SAVE_SYSTEM_AUDIT.md`; for current work use `CURRENT_TASK.md`. Keep this report for historical context; do not repeat its investigation steps unless a later task identifies a specific gap.

## Executive summary

The existing Anchor integration is a useful base, but it is not yet a shared-world co-op architecture.

Confirmed gaps:

1. Anchor's current team snapshot serializes SaveContext and merges selected fields, including the full Inventory structure. This is not a clean WorldState/PlayerState boundary.
2. Dungeon key counts are currently synchronized to teammates. The required personal key ownership plus globally claimed pickup location is not implemented.
3. Existing hooks synchronize selected world flags, mechanisms, doors, and player avatars, but there is no general shared ordinary-enemy state or shared boss-fight replication.
4. The Go Anchor service keeps team state and queued events in RAM. It is not a durable campaign database; inactive rooms expire and event queues are bounded.
5. Shipwright's SaveManager already has versioned JSON save files, named/versioned data sections, and a temporary-file/flush/sync/replace write path. This is a strong candidate foundation for storing separate logical WorldState and PlayerState sections without changing the low-level SaveContext memory layout. This is a candidate, not an approved storage decision.
6. HarkinianPad is the iOS/iPadOS app and build integration layer. Core co-op gameplay rules should live in Shipwright so all platforms share the same logic.

No source-code implementation was changed during this audit.

## 1. Core repository and source pins

### PCMan369/Shipwright

- Purpose: main Ship of Harkinian fork; appropriate home for shared gameplay rules, save-state mapping, Anchor client behavior, and entity synchronization.
- Default branch at audit: develop, commit a353b6e7ceaf7e48e2b06ffda58a871ddffbb2ef.
- Required iOS/Anchor work branch: anchor-ios-networking, commit ad4168a4e46be941e51965c6b9ad7ad891310030.
- The Anchor/iOS branch was 113 commits ahead of develop and 0 behind when compared. Treat it as a distinct integrated source line. Do not casually replace it with develop or rebase it without understanding the iOS changes and locked dependencies.
- Its .gitmodules points to the maintained libultraship fork and upstream Torch.

Useful source locations:

- soh/soh/SaveManager.cpp, soh/soh/SaveManager.h
- soh/include/z64save.h
- soh/soh/Network/Network.cpp, Network.h
- soh/soh/Network/Anchor/Anchor.cpp, Anchor.h
- soh/soh/Network/Anchor/HookHandlers.cpp
- soh/soh/Network/Anchor/JsonConversions.hpp
- soh/soh/Network/Anchor/Packets/

### PCMan369/harkinianpad

- Purpose: iOS/iPadOS app shell, touch/controller/UI integration, source pins, iOS platform build scripts, and IPA packaging.
- The inspected Anchor symbol-check branch is codemagic/anchor-ios-symbol-check, commit 7b1f5f4abf72d060adb5d137692ab57b497fd4da.
- Its sources.lock.json pins:
  - Shipwright: PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030
  - libultraship: chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd
  - Torch: HarbourMasters/Torch@2ab12fe9660aec04e02ee89fe81baed304a1a1d6
- The locked Shipwright pin matches the anchor-ios-networking branch commit above. Always verify the lock file on the exact branch/workflow being built.
- The symbol-check workflow builds an unsigned iOS device .app, checks Anchor and SDL2_net symbols and the local-network permission string, and explicitly does not package an IPA.
- The separate codemagic/anchor-ios-unsigned-ipa branch is four commits ahead of the symbol-check branch at the time of comparison. Its workflow includes an unsigned IPA packaging and validation job. That artifact still requires signing before normal device installation.
- Current iOS configuration targets ARM64 and sets target device family to iPhone and iPad. The configure script defaults to iOS 15.0 deployment target in the inspected branch.
- Symbol presence is compile/link evidence only. It does not prove live multiplayer connectivity or correct runtime packet handling on an iPhone/iPad.

### garrettjoecox/anchor

- Purpose: Go TCP relay/server used by the existing Anchor client.
- The server relays packets and maintains temporary room/team state. Shipwright clients interpret game-specific state.
- The server's team state, room state, client maps, and queued packets are held in memory.
- The inactivity timeout is five minutes; inactive rooms are cleaned up.
- A team's event queue is capped at 512 entries. Older entries are removed on overflow. The server tracks a dropped-entry count internally, but the inspected state-response path does not expose a recovery marker to clients.
- When a client requests team state, the server either asks an online teammate for a current snapshot or returns the latest in-memory team snapshot and remaining queue.
- An UPDATE_TEAM_STATE replaces the server's team snapshot and clears the queued event list.
- The server does not persist campaign state across process restarts. Room cleanup also removes the only server-side copy.
- The inspected packet paths do not implement durable world revisions, event IDs/idempotency, selected-world admin authorization, or robust stale-snapshot conflict checks. These are areas to design, not existing features.

### Supporting dependencies

- chrissotraidis/libultraship is a fork of Kenix3/libultraship. The iOS pin is 14 commits ahead of its recorded upstream base and contains UIKit/SDL window/scene ownership, Metal/window and controller/input integration changes. This is platform integration, not the home for OoT co-op rules.
- HarbourMasters/Torch is pinned to an upstream commit in the HarkinianPad lock; no separate co-op role was found.
- Keep gameplay-specific WorldState, PlayerState, pickup, dungeon, enemy, and boss logic in Shipwright unless a narrowly scoped shared platform facility is genuinely required.

## 2. Save architecture findings

### Existing storage is already sectioned

In the inspected Shipwright branch:

- Save slots are JSON files under the application data Save/ directory, named file1.sav, file2.sav, and so on.
- Each file has a top-level save version and a sections object.
- Each section has its own version and data.
- SaveManager registers named/versioned load and save functions. Existing sections include base game data and several SoH extension sections.
- SaveSection copies the current gSaveContext before writing. Full base saves write sections configured to save with the base section; targeted section saves can update one section.
- WriteFileSafely writes a temporary file, flushes and syncs it (fsync on supported POSIX targets or _commit on Windows), closes it, and replaces the destination. This is a useful crash-conscious foundation.

This makes separate logical WorldState and PlayerState SaveManager sections a plausible approach within one save container. Separate physical files are not ruled out, but should not be chosen without evaluating slot lifecycle, cross-file atomicity, backup behavior, cloud/file copy behavior, and platform storage.

### SaveContext is a mixed runtime structure

- The low-level SaveContext is defined in soh/include/z64save.h. Its layout contains fields for live game state, player progress, scene/world flags, UI/runtime state, save bookkeeping, and SoH-specific data.
- Inventory itself mixes personal-looking fields (items, ammo, equipment, upgrades) with fields currently used by dungeon progression (dungeon item bits and dungeon key counts).
- The existing Anchor JSON converter serializes a selected subset of SaveContext, including scene flags, event flags, item-get flags, info-table flags, gold-skulltula flags, inventory, and Ship extension data.
- The current packet receiver applies some special-case preservation logic, but then assigns the incoming loadedData.inventory to the local gSaveContext.inventory.

Do not simply broadcast or wholesale copy SaveContext or Inventory. A field-by-field ownership map is required. The safer direction to investigate is separate logical data-transfer structs that map to/from the active engine context, without casually altering the binary layout or offsets of SaveContext.

### Save-field classification is not finished

The audit did not attempt to make a final personal/shared classification for every flag and field. Important ambiguous examples include health capacity, heart containers/pieces, magic upgrades, songs, bottles, equipment, trade items, Gold Skulltula rewards, horse state, time-of-day, age, dungeon maps/compasses, and quest/cutscene flags. These require a deliberate vanilla-first field map and test coverage.

## 3. Existing Anchor client functionality and gaps

### Existing functionality found

- PLAYER_UPDATE sends player scene, position, rotation, age, and animation-related data for remote dummy-player avatars. It is sent frequently and is a visualization/update channel, not a shared simulation engine.
- REQUEST_TEAM_STATE and UPDATE_TEAM_STATE provide the current full team-save snapshot and queued event replay.
- SET_FLAG / UNSET_FLAG, scene flag hooks, entrance discovery, randomizer check status, item-give packets, and room settings provide useful starting points for shared events.
- HookHandlers.cpp manually handles selected actor mechanisms and environmental interactions such as chests/collectibles, doors, bombable walls, switches, and dungeon mechanisms.
- The existing client has a queue between the network receive thread and the game thread.

### Confirmed mismatches with the intended design

- UPDATE_TEAM_STATE synchronizes a SaveContext snapshot and the receiver ultimately replaces the receiver's inventory with the sender's inventory (with only a few local-preservation exceptions).
- UPDATE_DUNGEON_ITEMS sends the sender's dungeon item bitfield and dungeon key count for a dungeon index; the receiver assigns both. This conflicts with personal small-key ownership.
- The current small-key hooks send the entire dungeon key count after key acquisition and key use. There is no globally unique pickup-location claim ledger in the inspected implementation.
- The current GAME_COMPLETE path signals Ganon defeat/completion status. It does not synchronize a shared boss actor, boss health, phases, attacks, stagger/vulnerability, or live battle state.
- No general ordinary-enemy actor replication or shared multi-player enemy targeting/AI system was found.
- Selected doors/mechanisms benefit from existing scene-flag synchronization, but a comprehensive audit is still needed to prove all vanilla dungeon progression and branch interactions converge correctly.

## 4. Platform/build findings

The inspected soh/CMakeLists.txt includes platform conditions for:

- Windows (including x64; CMake also has ARM64 and Win32 paths)
- macOS via Darwin
- Linux
- iOS, with Objective-C/Objective-C++ support and HarkinianPad app-bundle configuration

The HarkinianPad iOS configuration compiles an ARM64 device app and an ARM64 simulator app in the inspected branch. iOS sets the target device family to iPhone and iPad.

The build definitions make the user's target matrix plausible, but this is not proof of successful builds on every target. In particular, Intel macOS, Apple Silicon macOS, Windows x64, CachyOS/Linux, iPhone, and iPad builds need actual compile/launch/network smoke-test evidence from the same compatible source/protocol version.

SDL2_net is integrated through CMake: the build can use an installed package or fetch a pinned SDL_net dependency when needed. HarkinianPad's locked iOS workflow explicitly records the SDL2_net revision and checks linked symbols.

## 5. Other repositories in the user's account

| Repository | Audit result | Role in this project |
|---|---|---|
| PCMan369/weeping-multiplayer | Documentation-only planning project for a separate Weeping of the Empire / Tears of the Kingdom co-op effort. Its initial commit describes it as planning/research with no verified multiplayer implementation. | Not a dependency. Its project-record structure may be a process reference, but its game architecture is unrelated. |
| PCMan369/totk-online-research | Current README says the content was removed at the creator's request. | Do not rely on this repository as a technical reference. |
| PCMan369/padmint | Desktop builder / mobile library project with a Windows, macOS, and Linux user-facing build workflow for game ports. | Potential inspiration for a guided self-build experience, not a runtime dependency. No PadMint integration is selected. |

## 6. Recommended responsibility boundaries

These are audit recommendations, not new owner-approved design decisions:

- Shipwright: WorldState/PlayerState data contracts and mapping, save hooks, shared pickup claims, shared doors/mechanisms, event replication, enemies, bosses, version compatibility.
- Anchor server: room/session membership, packet relay, authorization/ownership policy, event/snapshot coordination, and possibly a small persistence facility if local client mirrors are insufficient.
- libultraship: only shared platform/system integration required by Shipwright; keep gameplay rules out.
- HarkinianPad: iOS/iPadOS wrapper, input/UI, app lifecycle, and platform build integration.
- PadMint: optional reference for user-facing source-build orchestration; not required to run co-op.
- oot-coop-planning: requirements, approved decisions, RFCs, source identity, tests, builds, and AI handoffs.

## 7. Original next source-investigation focus (historical; superseded by TASK-001)

The first Claude investigation should remain report-only and narrow. Recommended focus:

1. Map every field serialized in the current Anchor SaveContext snapshot to its source-of-truth and classify it as shared world, personal player, transient/session-only, or uncertain. Include all relevant SaveContext, Inventory, and ShipSaveContextData fields.
2. Trace the normal SaveManager registration, file creation, load, full save, section save, migration, and atomic-write behavior. Recommend a candidate place for logically separate WorldState/PlayerState sections without making a code change.
3. Trace vanilla key acquisition/use and chest/pickup claim hooks, recording the actual actor/flag identity available for a stable pickup ID.
4. Trace existing door/mechanism/world flag hooks and identify gaps for split-dungeon behavior.
5. Confirm exact source files and functions for the above, with commit/path evidence. Do not implement, reformat, or modify files.

Separate later investigations should cover server authority/persistence/revision semantics, generic enemies, shared boss state, and runtime cross-platform tests. Do not bundle all of these into one oversized Claude request.
