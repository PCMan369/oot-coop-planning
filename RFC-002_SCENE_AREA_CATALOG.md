# RFC-002 — Retail Scene / Logical Area Inventory

**Status:** Technical inventory for owner review; not an implementation map.  
**Source pin:** [PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488](https://github.com/PCMan369/Shipwright/tree/477696e33992be6fd1ae50c1c72e47cd55c8d488)  
**Scope:** OoT retail scene-table entries before the debug-only section. Master Quest and Randomizer scene variants are outside this inventory.

## What this catalogue establishes

The pinned SoH retail scene table has **101 entries** at IDs `0x00–0x64`. The following IDs are explicitly marked debug-only in the source and are excluded: `0x65–0x6D`.

Five scene-ID families are clear day/night/era alternatives for the same named space:

| Logical area ID | Scene IDs |
|---|---|
| `market_entrance` | `0x1B`, `0x1C`, `0x1D` |
| `market_back_alley` | `0x1E`, `0x1F` |
| `market_square` | `0x20`, `0x21`, `0x22` |
| `temple_of_time_exterior` | `0x23`, `0x24`, `0x25` |
| `castle_courtyard_guards` | `0x45`, `0x46` |

For a conservative first pass, other ordinary scene IDs get their own provisional `scene:<SCENE_ENUM>` identity unless another mapping is proven. The five variant families contain **13 original scene IDs** total and become **5 logical-area buckets**:

| Variant family | Original scene IDs | Resulting area buckets |
|---|---:|---:|
| Market Entrance | 3 | 1 |
| Market Back Alley | 2 | 1 |
| Market Square | 3 | 1 |
| Temple of Time Exterior | 3 | 1 |
| Castle Courtyard Guards | 2 | 1 |
| **Total** | **13** | **5** |

Therefore, the provisional scene-level bucket count is **101 − 13 + 5 = 93**. This is **not** a final count of gameplay areas: a scene can be reused for multiple physically separate instances, and auxiliary/cutscene scenes do not necessarily need a persistent clock.

## Important identity caveat: scene IDs are not always areas

Do not treat `sceneId` alone as a complete logical-area key in all cases:

- `SCENE_GROTTOS` (`0x3E`) has 14 room assets in the independent retail ROM census and entrance-table spawn slots 0–13. These are separate grotto destinations represented by one scene ID. The scene's spawn-entry-to-room mapping must be extracted before assigning stable per-grotto area IDs. A single shared `scene:SCENE_GROTTOS` clock would risk combining players in different grottos.
- `SCENE_LON_LON_BUILDINGS` (`0x4C`) has three rooms and separate spawn slots 0–2; its room connectivity and whether buildings are independent clock areas need verification.
- `SCENE_WINDMILL_AND_DAMPES_GRAVE` (`0x48`) has seven rooms and separate spawn slots 0–2; verify which room clusters are distinct play spaces.
- `SCENE_TREASURE_BOX_SHOP` (`0x10`) has seven rooms; verify whether these are one connected minigame space or independently selected layouts.
- Other multi-room scenes may be one connected dungeon/overworld area, but their room-header time settings still need auditing.

The room count and entrance spawn slots are included below as audit aids. A spawn-slot index is **not** itself a room number; the scene's spawn list maps it to a player entry/room. That actual mapping has not been extracted from ROM bytes here.

## Room and alternate-header time settings

The pinned SoH loader executes scene commands when a room finishes loading: [`z_room.c`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_room.c#L617-L625). The generic [`Scene_CommandTimeSettings`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_scene.c#L354-L377) handler can set:
- `dayTime` from the room command's hour/minute when both are not `0xFF`;
- `envCtx.timeIncrement` from the command's speed byte when it is not `0xFF`; otherwise SoH sets the increment to **zero**.

That last point follows the pinned SoH source and is more precise than shorthand descriptions that label `0xFF` as “keep.” Scene and room alternate headers are also selected by `sceneLayer`; the pinned source handler is [`Scene_CommandAlternateHeaderList`](https://github.com/PCMan369/Shipwright/blob/477696e33992be6fd1ae50c1c72e47cd55c8d488/soh/src/code/z_scene.c#L421-L465). Independent ROM-format research identifies command `0x10` as a room-header time command in the 101-scene / 388-room OoT US 1.0 census: [DSLL32/nviewer Ocarina of Time format notes](https://github.com/DSLL32/nviewer/blob/700432e9bf368caebbe3150e86e987e246c851a8/docs/OCARINA_OF_TIME.md#scene-and-room-headers).

**Unfinished data extraction:** this inventory does not contain each room's `TIME_SETTINGS` payload or all reachable room alternate-header payloads. The SoH YAML scene assets identify binary resources/offsets but do not decode those command bytes. Therefore no numeric `timeIncrement` values or per-room frozen/advancing classifications are claimed here beyond the two owner-identified examples below.

The extraction must meet all three requirements:

1. **Inspect every room header.** A scene-level time setting is insufficient because a room header can run its own `TIME_SETTINGS` command when that room loads and can therefore override the scene's current time and/or rate.
2. **Inspect every reachable alternate header.** Resolve the actual child-day, child-night, adult-day, adult-night, and reachable cutscene-layer selections for scene headers and room headers. The default child-day header is not a substitute for other reachable configurations. “Reachable” must be established from the scene's alternate-header pointers and the supported entrance/scene-layer paths, not by assuming every numerically possible layer exists.
3. **Record the effective result, not only the raw command.** For each reachable scene-layer/room-layer/room configuration, resolve the selected headers and apply their time commands in the exact order the pinned SoH loader executes them. Record both the raw command bytes and the resulting behavior:
   - whether `dayTime` is explicitly set to a fixed hour/minute or left at the previously established value;
   - the resulting `envCtx.timeIncrement` after handler semantics, including the `0xFF` speed case that sets it to zero in this SoH revision;
   - the active `gTimeSpeed` separately. The pinned handler copies `envCtx.timeIncrement` into `gTimeSpeed` only when `sunsSongState == SUNSSONG_INACTIVE`; therefore the two values must not be assumed identical in every runtime state;
   - the effective clock classification (frozen or advancing), actual active `gTimeSpeed`, and normal SoH day/night advancement behavior. The pinned `z_kankyo.c` update adds `gTimeSpeed` during the day and normally doubles it at night, except when `gTimeSpeed >= 0x190`;
   - whether a later room load changes `dayTime`, `envCtx.timeIncrement`, active `gTimeSpeed`, or leaves each unchanged. Record relevant `sunsSongState` and cutscene/scene-layer conditions.

The effective result must be derived by simulating the relevant command sequence through the pinned handler semantics, including scene/room alternate-header selection and room-load execution. Distinguish the configured increment (`envCtx.timeIncrement`) from the active progression speed (`gTimeSpeed`), and account for the handler's Sun's Song condition. The normal update advances `dayTime` using `gTimeSpeed`; it ordinarily applies a 2× nighttime multiplier unless `gTimeSpeed >= 0x190`. Pause/message/transition conditions can suppress a tick and must not be mistaken for a configured frozen clock. Do not label a room “frozen” or “advancing” from a raw byte alone, and do not treat a missing command as a universal default without tracing the state it inherits.

## Runtime clock observation contract — cross-platform proposal (Step 1)

**Status:** Draft for owner review. The owner approved beginning the cross-platform compatibility audit with this platform-neutral contract on 2026-12-14. This section records a technical proposal, not a final API decision or implementation authorization.

### Portability target

The detector belongs in common Shipwright gameplay code. It must compile as part of the same game logic on every target currently listed in [BUILD_MATRIX.md](BUILD_MATRIX.md):

- Windows x86_64;
- Linux x86_64, with CachyOS as the first validation environment;
- macOS Intel x86_64 and Apple Silicon arm64;
- iOS/iPadOS arm64 through HarkinianPad.

The current project target matrix does not establish Linux ARM as a supported co-op target; do not silently add it to the acceptance scope. Consoles remain out of scope.

HarkinianPad's owner-confirmed active build branch is codemagic/anchor-ios-unsigned-ipa at e0d0b63e59340627034c7ae11ae8e840a30bed34. Its sources.lock.json pins PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030. The owner-tested desktop source revision is PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488. Before implementation, re-check both moving branch/lockfile identities and compare the exact changed functions again.

### Verified runtime command path

The active OTR resource path is the relevant observation point—not the old decompilation-only C command loop.

On the owner-tested desktop revision 477696e...:

- Initial scene commands are executed by OTRPlay_SpawnScene through OTRScene_ExecuteCommands (soh/soh/z_play_otr.cpp, especially the call around line 84).
- When a room is actually activated, OTRfunc_800973FC invokes OTRScene_ExecuteCommands for roomCtx->roomToLoad (soh/soh/z_scene_otr.cpp, around lines 471–485).
- Scene_CommandAlternateHeaderList selects an alternate header and recursively calls the same OTRScene_ExecuteCommands interpreter (around lines 337–374).
- The command dispatch table routes SCENE_CMD_ID_TIME_SETTINGS to Scene_CommandTimeSettings, implemented in this same OTR file (around lines 251–282 and 416–438).

The HarkinianPad active branch's pinned source revision ad4168a... has the same z_play_otr.cpp / z_scene_otr.cpp entry points, recursive alternate-header dispatch, and time-setting handler structure. This confirms a common SoH-level path exists in both currently relevant source lines; it does not prove a co-op build or Anchor session has been tested on iOS.

z_room.c contains a decompilation path after an unconditional return to OTRfunc_800973FC; the code after that return is not the live OTR room-command path. Do not place the detector solely around the old C Scene_ExecuteCommands call.

### Observation boundary and event

Use a scoped observation around actual command-stream execution:

1. Begin a **scene-header** observation at the scene-spawn call that executes the scene's OTR command stream.
2. Begin a **room-header** observation only when the room-load completion path is committing roomCtx->roomToLoad as the active room, immediately around its OTRScene_ExecuteCommands call. Do not emit an observation merely because a room resource was requested, read, cached, or preloaded.
3. Observe every Scene_CommandTimeSettings invocation reached by that command stream, in execution order. The observation scope must remain active through recursive alternate-header execution so it records the header actually selected by sceneLayer, including the adult-night fallback to adult-day when that is what SoH selects.
4. Finalize one header observation after the outer command stream completes. This finalization is required even when the selected header contains no time-settings command.

The exact code wrapper/API is not fixed by this draft. The important contract is that the observer knows whether the outer execution is a scene or room header, retains context through nested alternate headers, and records the actual execution path rather than inferring it from a resource pointer or an assumed default layer.

### Data to observe

The proposed immutable observation payload should contain only copied, stable values—never pointers to PlayState, SOH::Scene, resource objects, or command memory.

**Header context**
- header kind: scene or room;
- current scene ID and, for a room observation, the active room identity/index;
- actual sceneLayer;
- selected header path: base header, selected alternate, or SoH fallback selection;
- whether the execution was a normal active load, not a background resource operation.

**Command history**
- number of time-settings commands encountered;
- for every invocation, the raw hour, minute, and requested time-increment bytes;
- dayTime, envCtx.timeIncrement, and gTimeSpeed immediately before and after the handler;
- sunsSongState at the time the handler runs;
- the relevant cutscene/entrance context needed to explain special header selection and SoH behavior.

**Final header result**
- whether zero, one, or multiple time-settings commands ran;
- the final dayTime, envCtx.timeIncrement, and active gTimeSpeed after the complete selected command stream;
- whether dayTime was explicitly set by a command or inherited from the pre-execution state;
- whether the header made no time-setting change because it contained no such command.

A missing time-settings command and an explicit speed byte of 0xFF are different observations. In the pinned handler, an explicit 0xFF speed sets envCtx.timeIncrement to zero; if no command runs, the handler makes no such assignment. Likewise, envCtx.timeIncrement and active gTimeSpeed must remain separate: the handler updates gTimeSpeed only when sunsSongState == SUNSSONG_INACTIVE.

### Interpretation and area-clock policy boundary

The observer reports what SoH actually did; it does not itself decide which participants share an area or overwrite a shared clock.

- LogicalAreaId is resolved separately from scene/room-instance identity. Do not infer that two rooms share an area merely because their time settings match, or that different rooms are separate areas merely because their settings differ.
- The first participant entering an unoccupied area follows normal SoH setup; the resulting effective state initializes that area's active shared clock.
- A later participant entering an occupied area adopts the existing area's active dayTime after local scene/room setup. A room transition within an occupied area must not reset the shared dayTime merely because the newly loaded header has a fixed starting time.
- The observation may identify a new room's effective rate, but it must not make “last room loaded wins” the policy. If rooms assigned to one logical area produce incompatible effective rates, flag a mapping/policy conflict for resolution; either the area identity is wrong or a deterministic shared-area rate policy must be explicitly defined. That aggregation policy remains open.
- Sun's Song remains scoped to the current area (D-054). Its active state must be represented in the observation because the time-settings handler may update envCtx.timeIncrement without replacing gTimeSpeed.
- The effective base progression uses active gTimeSpeed. Normal SoH night-time advancement may apply its existing 2× rule, except where the existing threshold suppresses it. This is part of SoH behavior, not a platform-specific rate calculation.
- Pause, message, transition, and other per-frame tick suppression must not be classified as an area's configured frozen-time behavior.
- An area's active clock exists only while at least one participant occupies that area; remove it when the last participant leaves (D-063). No empty-area background clock or wall-clock catch-up is added.

### Cross-platform implementation constraints

- Keep observation and interpretation in shared Shipwright game code, using ordinary fixed-width values and common C/C++ facilities.
- Do not use operating-system clocks/timers, UIKit, AppKit, Win32, POSIX-specific timing, SDL wall-clock APIs, platform background workers, or platform-specific app lifecycle code to detect room time behavior.
- Do not advance a shared game clock from elapsed real-world time. SoH's game update remains the clock source; the observer reads state around the actual SoH command execution.
- Keep observation synchronous with the game-thread command execution. Do not retain live game/resource pointers or let callbacks outlive the command scope.
- The observation's logical values must be independent of CPU architecture, compiler, rendering backend, input method, and whether the client is desktop or HarkinianPad.
- Anchor transport and app suspension/reconnect are separate from this detector contract and are the next compatibility checkpoint, especially for iOS/iPadOS.

### Step 1 completion criteria

- The actual OTR scene and room command paths are identified and source-pinned.
- Header observation detects both executed time commands and the absence of a time command.
- Selected alternate-header execution is captured without assuming a layer or flattening away fallback behavior.
- Raw request values are separated from effective dayTime, envCtx.timeIncrement, and gTimeSpeed.
- Logical area identity is kept separate from clock behavior.
- No per-platform detector, wall-clock simulation, or “last room loaded wins” rule is introduced.

**Step 1 result:** this contract is drafted from source review at the owner-tested desktop revision and HarkinianPad's active iOS source pin. It is ready for owner review; it is not yet a final approved implementation specification. No Shipwright or HarkinianPad source files were modified, and no builds or runtime tests were run for this design checkpoint.

## Step 2 — Anchor transport and iOS suspension/resume audit

**Status:** Source audit complete; owner policy and protocol design remain open. This is a design/research checkpoint only. No Shipwright, libultraship, HarkinianPad, Anchor-server source, or protocol was changed.

### Exact source identities reviewed

- HarkinianPad active build branch: codemagic/anchor-ios-unsigned-ipa at e0d0b63e59340627034c7ae11ae8e840a30bed34.
- Its sources.lock.json pins PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030 and chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd.
- Owner-tested desktop source revision: PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488.
- Compared six relevant networking files between the iOS-pinned branch and the owner-tested desktop revision: Network.cpp, Network.h, Anchor.cpp, HookHandlers.cpp, Packets/RequestTeamState.cpp, and Packets/UpdateClientState.cpp. All six file contents are byte-identical at those two revisions. This supports one shared Anchor implementation; it does not constitute an iOS build or runtime test.

### Existing HarkinianPad background/foreground behavior

The maintained libultraship pin already contains an iOS lifecycle path:

- SDL_APP_WILLENTERBACKGROUND sets the SDL window backend's mIsBackgrounded flag, synchronously saves window/configuration settings, and pauses the SDL audio device.
- SDL_APP_DIDENTERFOREGROUND refreshes connected SDL gamepads, refreshes ImGui gamepad state, resumes audio, and clears mIsBackgrounded.
- GfxWindowBackendSDL2::IsFrameReady() returns false while backgrounded.
- The exported WindowIsFrameReady() bridge first calls window->HandleEvents(), checks both running/frame-ready state, and sleeps for 16 ms when a frame is not ready. The SoH iOS graph loop calls this bridge before RunFrame(). Thus it keeps pumping lifecycle events and yielding while suppressing ordinary game-frame simulation/rendering; it does not simply spin on a false readiness flag.
- This is a platform lifecycle gate, not a clock source. It must not be used to advance or estimate game time.

Relevant source:
- SDL lifecycle and frame-readiness handling: https://github.com/chrissotraidis/libultraship/blob/3aef4880ed40ad6f5a080c78b41da2c957cd3cfd/src/fast/backends/gfx_sdl2.cpp#L711-L775
- WindowIsFrameReady event-pump bridge: https://github.com/chrissotraidis/libultraship/blob/3aef4880ed40ad6f5a080c78b41da2c957cd3cfd/src/libultraship/bridge/windowbridge.cpp#L22-L35
- SoH graph-loop gate: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/src/code/graph.c#L509-L517
- HarkinianPad physical lifecycle acceptance gate: https://github.com/PCMan369/harkinianpad/blob/e0d0b63e59340627034c7ae11ae8e840a30bed34/docs/remaining-work.md#L129-L153

The HarkinianPad evidence ledger records a Simulator lifecycle slice: three consecutive 20-second background/foreground cycles returned to the live title sequence on the same process, with simulation/rendering paused and persistent files verified. The current M6b gate still requires repeated active-gameplay lifecycle tests on a physical iPhone/iPad, including background termination/cold relaunch and save/settings integrity. This Simulator evidence does not prove Anchor networking or clock resynchronization on a physical iOS device.
- Simulator lifecycle evidence and physical-device gate: https://github.com/PCMan369/harkinianpad/blob/e0d0b63e59340627034c7ae11ae8e840a30bed34/docs/remaining-work.md#L659-L695

Apple's documented lifecycle model treats ordinary background apps as suspended; continued arbitrary game/network-thread execution must not be assumed. The background transition is the opportunity to finish critical work, not a basis for running an independent clock:
- Apple background execution sequence: https://developer.apple.com/documentation/uikit/about-the-background-execution-sequence
- Apple preparing an app to be suspended: https://developer.apple.com/documentation/uikit/preparing-your-ui-to-run-in-the-background

### Existing Anchor client behavior

The current client has three distinct stages:

1. Network::ReceiveFromServer() runs on a std::thread, maintains the SDL_net TCP connection, parses null-terminated JSON, and calls Anchor::OnIncomingJson().
2. Anchor::OnIncomingJson() validates/filters the packet and places it in a mutex-protected incoming JSON queue.
3. ProcessIncomingPacketQueue() runs from the OnGameFrameUpdate hook, so packet effects are applied on the game thread, not the network worker.

Outgoing gameplay hooks queue JSON for the network worker. Handshake packets are sent directly by the network thread. This separation is useful, but it creates a frame-boundary dependency: queued incoming events are not applied while the iOS game loop is suspended.

Reconnect behavior currently works as follows:

- Anchor::OnConnected() sends a new HANDSHAKE, registers hooks, and calls SendPacket_RequestTeamState() if a save is loaded.
- Loading a save after an existing connection also requests team state through justLoadedSave.
- There is no corresponding Anchor hook in the current iOS foreground event path. If the TCP connection survives suspension, OnConnected() does not run again and no explicit team/clock snapshot request is made solely because the app returned to the foreground.
- If the TCP connection is lost and re-established, the handshake/request path runs. If the connection remains open, packets received while the game loop is paused can accumulate in the incoming queue and are processed when frames resume.

Relevant source:
- Network receive thread and TCP send path: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp#L6-L159
- Anchor connect, queues, and incoming packet handling: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp#L30-L170
- Anchor per-frame incoming queue processing: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/HookHandlers.cpp#L87-L112
- Team-state request and response handling: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/RequestTeamState.cpp#L17-L35

### Existing relay behavior

The public Anchor server is a live in-memory relay/cache, not durable campaign storage:

- It sends a server HEARTBEAT to an online client after 30 seconds without activity. Successful writes update the server-side client's lastActivity.
- A room with no activity for five minutes is deleted.
- When a client disconnects, the server marks its cached state online=false and isSaveLoaded=false, but retains its client record in the room while the room remains.
- A reconnect using the same client ID and room can reattach to the existing room client record. The server retains the current in-memory team state and queued team events during that period.
- Team event queues are bounded at 512; when they overflow, the oldest entries are dropped. The current queue record increments an internal dropped count, but the reviewed client/server response path does not expose a reliable per-client sequence/acknowledgement barrier for those dropped events.
- A server process restart loses room/team state because it is held in process memory.

Relevant source:
- Relay heartbeat and room inactivity policy: https://github.com/garrettjoecox/anchor/blob/main/server.go#L19-L25
- Heartbeat and inactive-room cleanup loops: https://github.com/garrettjoecox/anchor/blob/main/server.go#L83-L127
- Client reconnect and same-ID room reattachment: https://github.com/garrettjoecox/anchor/blob/main/server.go#L194-L251
- Server client send queue and disconnect behavior: https://github.com/garrettjoecox/anchor/blob/main/client.go#L13-L55
- Disconnect state and retained client record: https://github.com/garrettjoecox/anchor/blob/main/client.go#L203-L231
- Cached team state and bounded event queue: https://github.com/garrettjoecox/anchor/blob/main/client.go#L92-L155 and https://github.com/garrettjoecox/anchor/blob/main/team.go#L13-L43

### Recovery gaps and concurrency risks

1. Foreground without TCP reconnect: there is no explicit foreground-triggered Anchor resynchronization. Existing state recovery is triggered by OnConnected() or save load, not merely by returning from suspension.
2. No connection generation or event sequence: packets do not carry a session/connection incarnation or monotonic event sequence that lets a client reject stale pre-suspension data, identify a gap, deduplicate replay, or establish a snapshot watermark.
3. Queues survive reconnect: the client incoming/outgoing JSON queues are not cleared or tagged with connection generation in OnDisconnected()/OnConnected(). Incoming messages may be applied after resume; outgoing packets remaining queued across a connection break may be sent after a later connection. Queue limits and stale-message policy are not defined in the current client.
4. Send failure is not surfaced: the client calls SDLNet_TCP_Send() without checking its return value. New sends are dropped when isConnected is false, but the current path does not provide reliable per-message acknowledgement/retry.
5. Network thread touches live game state: OnConnected() runs from the receive thread and builds a handshake through PrepClientState(), which reads gPlayState/gSaveContext. That is a potential game-thread race during connect/foreground resume. Connection lifecycle callbacks should not build a live game-state snapshot on the network worker.
6. Polling/retry behavior needs hardening: the receive thread uses SDLNet_CheckSockets(..., 0) in a tight polling loop and retries SDLNet_TCP_Open() without explicit backoff. This is a separate cross-platform network robustness issue, not a clock detector requirement.

### Recommended clock/session behavior after suspension

- Do not run a background or wall-clock-driven OoT clock on iOS. The normal game simulation is paused while the app is backgrounded; no elapsed real time is added on resume.
- On foreground, first restore normal SoH frame execution. Then establish that the client is still in the same compatible Anchor session and obtain a fresh coherent session-state result for every currently occupied area relevant to that participant. This must use D-039's all-participant reconciliation rules; do not treat the current legacy UPDATE_TEAM_STATE snapshot or one participant's SaveContext as globally authoritative.
- The foreground resync must run even when the TCP connection survived; relying only on OnConnected() is insufficient. A foreground snapshot must establish a clear ordering boundary: apply the newest complete snapshot, discard older snapshots, and apply any newer complete replacement snapshot that arrives before the relay's latest watermark is reached.
- Canonical clock/world state uses D-069's one session-wide sessionSequence plus connectionGeneration/resyncId. Process a fresh full snapshot first, then only newer complete snapshots; discard stale queued messages and coalesce superseded state rather than replaying a per-stream event history.
- If a connection is lost, reconnect using the current handshake, then reconcile from the current session state rather than replaying arbitrary old local outgoing events as if they were still current.
- Keep this recovery logic in shared Shipwright/Anchor game code. The iOS lifecycle events only signal pause/resume; they must not calculate clock rates or simulate time.

### Open owner policy

D-063 defines an active area clock by participant occupancy, but it does not yet say whether an iOS app that is merely backgrounded—or temporarily disconnected while the process remains suspended—continues to count as occupying its last known area. This must be decided separately from the transport's online flag. The first implementation must not use wall-clock catch-up in either case.

### Step 2 result and limits

The iOS lifecycle layer already has a source-backed pause/event-pump/resume path, and the SoH Anchor transport code is identical in the iOS-pinned and owner-tested desktop source revisions for the inspected core files. The current client also has a reconnect handshake and team-state request. However, the existing Anchor protocol is not yet sufficient to guarantee clean foreground resynchronization for shared area clocks: it lacks an explicit foreground snapshot barrier, generation/sequence tracking, and stale-queue handling.

The HarkinianPad Simulator lifecycle checks are useful evidence for the local pause/resume path. No Anchor multiplayer session on a physical iPhone/iPad, no network-loss/reconnect scenario on iOS, and no shared-clock resume behavior have been recorded as passed. The physical HarkinianPad lifecycle matrix remains open.

No source code, protocol, builds, or runtime behavior were changed in this audit.
## Owner decision D-068 — suspended/disconnected area occupancy

**Status:** Accepted owner policy, 2026-12-14. This defines occupancy semantics; it does not define the wire protocol or authorize implementation.

- **App background/suspension:** A participant who backgrounds or suspends the app remains an occupant of their last known logical area while they remain in the session. App lifecycle state is not an area-exit event.
- **Unexpected transport loss:** Preserve the participant's last known area occupancy during a reconnect grace period. A reconnect within that period resumes the existing occupancy. If the grace period expires without reconnection, release the occupancy; if it was the last occupant, remove the active area clock under D-063.
- **Intentional departure:** An explicit area exit or session leave releases occupancy immediately, without waiting for the reconnect grace period.
- **Return/resume:** Reconcile the returning participant to the current shared state for the area. Never add elapsed wall-clock time to the OoT clock for a suspended/disconnected interval. If another participant remains active in the area, the shared clock continues through that participant's ordinary gameplay updates.
- **Separate concepts:** Anchor transport online/offline status and app foreground/background status must not be treated as synonyms for logical-area occupancy.

The grace-period duration and the race-safe ordering of a reconnect arriving at expiry remain open technical details. This policy is independent of the foreground snapshot barrier, which still needs to be specified using D-039's all-participant reconciliation model. No source, protocol, build, or runtime behavior was changed.


## RFC-002 Step 3 — foreground resynchronization barrier proposal

**Status:** D-069 and D-070 owner-approved the session-wide sequence and primary/backup recovery policy. The snapshot/relay fence and handoff mechanics below remain technical proposals; the full wire protocol and implementation are not approved.  
**Date:** 2026-12-14  
**Inputs:** D-034, D-039, D-059, D-060, D-063, D-068, D-069; Step 2 Anchor/iOS lifecycle source audit above. Rechecked source heads on 2026-12-14: Shipwright anchor-ios-networking ad4168a4e46be941e51965c6b9ad7ad891310030; owner-tested task-004-split-save 477696e33992be6fd1ae50c1c72e47cd55c8d488; Anchor relay main 55971905898c5716d9e14896034b02d676eeda36.

### Goal and non-negotiable boundaries

A client returning from app suspension or transport loss must rejoin the current live session state without replaying stale packets, missing changes committed during its absence, or replacing its own personal save data.

This is not a new session-start merge:

- If the same live session still exists, resynchronize from its canonical live WorldState, which was formed from all eligible participant contributions under D-039 and then updated by accepted session events. The publisher's local SaveContext is not the snapshot source.
- If the live session state no longer exists, the group must create or recover a session through D-039 again: collect every eligible participant's compatible saved WorldState, apply field-specific merge and conflict/consent rules, and produce a new canonical result. Do not select one participant's save, the newest timestamp, the highest revision, or Anchor's cached team.state as a substitute.
- A foreground/reconnect snapshot updates only the returning participant's shared WorldState and applicable active-area clock. It never overwrites PlayerState or local U/T data.
- App lifecycle and transport status remain distinct from area occupancy under D-068. Do not add wall-clock catch-up.

### Proposed protocol identity and ordering

Use three separate identities; do not overload one counter for all purposes:

1. **sessionEpoch** identifies one live incarnation of a campaign session. A genuinely new session/reconciliation gets a new epoch. A TCP reconnect or foreground event alone does not.
2. **connectionGeneration** identifies one client transport connection. Increment it after every new TCP connection. A foreground resync also gets a new local **resyncId**, even when the TCP socket survives.
3. **sessionSequence** is a monotonically increasing sequence for accepted canonical shared-state changes within one sessionEpoch. The session's state coordinator serializes accepted changes and assigns the sequence. This stream includes WorldState mutations and discrete/approved area-clock state updates; high-frequency transient player-position/presence packets stay outside it.

The sequence is ordering metadata, not a vote or authority rule. The coordinator may serialize and publish the already-accepted canonical result; it cannot choose a participant's whole save as authoritative, bypass field-specific merge policy, or resolve mutable conflicts except under the narrow owner-approved D-060 rule. Critical events must still satisfy D-034's durable-write-before-broadcast rule. The relay transports messages; it is not the durable campaign database or semantic authority.

**Owner decision D-069:** use one monotonically increasing session-wide sequence for accepted canonical shared-state changes within a live session epoch, covering WorldState mutations and approved active-area clock state updates. Transient presence/player-position telemetry is excluded. The sequence is ordering metadata, not authority. This direction is accepted; do not substitute per-stream/per-area sequences without first presenting the concrete problem and obtaining owner approval under the change-control rule in AI_HANDOFF.md.

### Snapshot contents

The full resync snapshot should contain:

- Compatibility identity: campaign ID, session ID/epoch, game build, network protocol, quest, campaign/save schema, mask and rule versions.
- A snapshot ID, the exact sessionSequence watermark represented by the snapshot, and a canonical snapshot digest.
- The canonical merged WorldState, its semantic digest, and D-059 contributor/merge provenance, including merge-policy version and contributing input identities/revisions.
- Only currently occupied area clocks under D-063. Each includes stable logicalAreaId, a fresh areaClockInstanceId for that occupancy lifetime, current dayTime, and the clock revision/state needed to reject stale updates.
- The returning participant's occupancy result: whether their prior area occupancy is still retained and whether that active clock instance still exists.
- Explicit status records for pending critical event IDs supplied by the client: accepted and included at a stated sequence, rejected, or not found/not yet decided.

Do not include another participant's PlayerState, any participant's local U/T data, or an unfiltered whole SaveContext. nightFlag is derived from dayTime; bgsDayCount stays personal and totalDays is not an area-clock input (D-067).

### Required resync fence and message order

The coordinator's game-thread single-writer creates the immutable canonical snapshot; the relay provides the recipient-side atomic buffer/fan-out fence. Use the following order:

1. The client enters RESYNC_REQUIRED, stops applying shared-state packets, and gates shared-state-changing gameplay until synchronization completes. Keep the platform lifecycle/event pump running. A surviving TCP socket is not proof that the client is current.
2. The client sends RESYNC_REQUEST with campaign/session identity, expected sessionEpoch, connectionGeneration, resyncId, last applied sessionSequence, local compatibility identity, current scene/room/logical area, and IDs of critical events whose outcomes were not acknowledged.
3. **Before forwarding that request to the coordinator**, the relay marks the recipient RESYNCING and, under the team lock, captures its current latest complete canonical snapshot at accepted watermark H. While the recipient is catching up, the relay maintains at most one pending newer full snapshot for it; each newer accepted snapshot replaces the pending older one. Do not buffer/replay an event tail.
4. An already-active epoch must have a valid relay latest-snapshot cache. If the cache is missing/corrupt, treat that as relay/session-state loss; do not let the primary or a client repopulate a blank relay from its local save, because the relay's accepted watermark has been lost. Fence/close the old live epoch and start D-039 recovery in a new epoch. A full initial baseline at sequence 0 is published only when a new session has just completed D-039, all remaining participants accepted the result, and the designated initial coordinator durably established that canonical baseline.
5. The relay sends the complete latest snapshot captured at H. If newer canonical snapshots are accepted while it is in flight, the relay coalesces them into one latest pending snapshot rather than queueing every intermediate version. After the client applies H, it applies the newest pending complete snapshot, if any. Under the same team lock used for publication, the relay switches the recipient to LIVE only when the client's applied sequence/digest equals the relay's current latest watermark; otherwise it sends the newest replacement snapshot. No accepted state change can fall between the final equality check and LIVE transition.
6. The client validates and atomically applies each complete WorldState snapshot and relevant active-area clock fields, preserving local PlayerState/U/T. Older sequence snapshots are discarded; the same sequence with a different digest fails closed; a newer complete snapshot may replace W even if intermediate snapshots were missed. It enters ACTIVE only after its applied sequence/digest equals the relay's current accepted watermark under the resync fence. It then publishes fresh presence/player-position state for the current connection generation; old transient packets are discarded.

Snapshot capture is serialized with canonical mutations by the coordinator's single game-thread writer. The relay's latest-snapshot replacement and RESYNCING-to-LIVE transition are serialized with publication by its per-team control lock. Both boundaries are required. If there is a stale epoch/term, digest mismatch, truncated/oversized snapshot, changed connection generation, or repeated failure to reach the relay's latest watermark, abort the attempt and request a fresh full snapshot while the primary is healthy; if no valid live snapshot remains, enter D-039 coordinator recovery. Never apply partial state.

### Canonical snapshot publisher and role separation

The **session coordinator** is the existing D-034 current event coordinator / current authoritative participant for runtime commit coordination. It also acts as the canonical snapshot publisher and single-writer event sequencer for the live session. This is a runtime coordination role only:

- It publishes the canonical WorldState that resulted from D-039's accepted all-participant merge and subsequent accepted session events. It must use the live session's dedicated canonical WorldState representation, never serialize its own whole SaveContext and call that the campaign state.
- It does not get to choose the initial winning save, discard another participant's valid contribution, bypass field-specific merge policy, or resolve a mutable conflict outside D-060.
- It is not automatically the Anchor room admin. The Anchor admin's D-060 authority remains limited to tie-breaking a specific unresolved mutable field during reconciliation. Store `sessionCoordinatorId` separately from `room.ownerClientId` / admin identity.
- Session creation must explicitly record which participant has the D-034 coordinator role. Recommended default if the existing startup flow does not already designate one: the participant who initiates and completes the accepted D-039 session-start merge. This is a technical proposal, not a new owner decision.
- Other participants submit shared-state event proposals to the coordinator. The coordinator validates and serializes accepted changes under the approved field/event rules; clients do not independently allocate competing canonical sequence numbers.

The canonical event sequencer must be a **single game-thread writer**. Incoming network callbacks only validate framing/connection tags and enqueue immutable packet values. The game thread processes event proposals, accepted state mutations, sequence assignment, snapshot requests, and handoff barriers in one order. Do not build snapshots or read live PlayState/SaveContext from the network worker. This also addresses the current OnConnected/PrepClientState path, which can read live game state from the receive thread; new handshake/session snapshots must be captured on the game thread and then handed to transport as immutable data.

For a critical shared event, preserve D-034: validate and durably commit the required state before publishing it. Only after the commit succeeds does the sequencer assign the next sessionSequence and publish the event. If the write fails, do not consume a sequence or broadcast success; resolve the stable event ID as failed/retryable. Noncritical shared-state changes may be sequenced in memory and persisted within D-034's existing maximum 30-second window. Snapshot requests are serialized in the same writer order, so a snapshot cannot observe half of an event.

The coordinator keeps an outbound pending-publication record for each critical eventId/sequence until the relay acknowledges the complete canonical snapshot that contains its committed outcome. Retries reuse the same eventId, sequence, and snapshot identity; they never allocate a replacement sequence. The relay acknowledges only after validating and replacing its latest full snapshot under the per-team lock. A transport send return is not proof of relay acceptance; use an application-level acknowledgement. The coordinator resolves pending publications before responding to a resync request, and a snapshot may not claim a watermark that the relay has not accepted.

**Source basis:** [Anchor client event dispatch and queueing](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Anchor.cpp), [Anchor TCP worker](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Network.cpp), and [legacy whole-SaveContext team snapshot](https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/Network/Anchor/Packets/UpdateTeamState.cpp). These are the HarkinianPad-pinned Shipwright source files; the active iOS branch and owner-tested desktop source pins were rechecked at their current heads on 2026-12-14.

### Coordinator handoff and fencing

Keep these identities separate:

- `sessionEpoch`: one live incarnation of the campaign session; changes only when a genuinely new/recovered session is formed through D-039.
- `sessionSequence`: D-069's single monotonic order of accepted canonical shared-state changes inside that epoch.
- `coordinatorTerm`: a relay-issued fencing generation incremented on each successful coordinator handoff. It prevents a disconnected former coordinator from publishing into the successor's stream.
- `connectionGeneration`: one client's TCP connection generation; a transport reconnect changes this without automatically changing the session epoch or coordinator term.

**Graceful handoff proposal**

1. The current coordinator stops accepting new shared mutations at sequence H and completes all accepted critical commits through H.
2. A nominated connected participant must have applied every shared event through H and match the canonical semantic digest at H. It flushes the resulting WorldState mirror to its own save and confirms durable readiness for H.
3. The relay performs one atomic compare-and-swap under the team's control lock: verify the old coordinator/term and candidate readiness, increment coordinatorTerm, and install the new coordinator ID. Only then may the new coordinator publish H+1. The old coordinator is fenced and rejoins as an ordinary client.
4. The promoted client's snapshot is still a mirrored canonical WorldState, not its personal SaveContext. D-039's merge authority rules do not change.

**Unexpected coordinator loss proposal**

1. When the relay detects coordinator transport loss, it immediately stops accepting new sequenced publications from that coordinator term. It records the last accepted sequence H and digest and marks the session COORDINATOR_UNAVAILABLE. It does not appoint an arbitrary client or accept competing sequences.
2. Prefer a connected participant whose applied sequence and semantic digest match H. If a candidate is behind, the relay's latest complete canonical WorldState snapshot can replace its older W state. The candidate is ineligible until it validates, durably flushes, and verifies that exact H/digest.
3. Before promotion, the candidate durably flushes its canonical WorldState mirror through H. The relay then increments coordinatorTerm and grants the role with H as the base; the next accepted event is H+1. Use a stable participant roster order to make candidate preference deterministic when multiple clients are equally eligible.
4. If the former coordinator reconnects before any handoff succeeds, it must first resynchronize to the relay's accepted H and digest. If another coordinatorTerm has already been granted, the former coordinator cannot reclaim the old term; it rejoins as a follower and obtains a fresh snapshot.
5. If no connected participant can receive and durably verify the exact latest snapshot through H, do not perform a same-epoch handoff. Invoke D-070 verified-checkpoint/D-039 recovery and establish a new sessionEpoch. D-068 occupancy grace is independent and does not require waiting for the former coordinator. Do not promote legacy Team.state or another participant's arbitrary older save as canonical.

This design makes coordinator failover an availability operation over an already-identical canonical replica. It does not choose which participant's progress wins. A promoted replica must prove the same accepted sequence/digest and persist its mirror before promotion; possession of the highest revision or being Anchor admin is insufficient.

### Owner-approved replica durability and fallback policy (D-070)

The owner selected a **primary coordinator + designated durable backup** as the normal live-session arrangement, with **verified-checkpoint recovery plus D-039 reconciliation** as the fallback. This replaces the earlier proposal to leave shared progression paused indefinitely while waiting for the original coordinator.

- The backup receives accepted complete canonical snapshots in D-069 `sessionSequence` order and maintains its own canonical WorldState replica, active occupied-area clocks, and verification metadata. It may replace an older in-memory replica with a newer complete snapshot; no historical event tail is required. It never mirrors another participant's PlayerState or local U/T as shared authority.
- A critical shared event is not officially committed/broadcast until both the primary and the designated backup have durably saved the matching event/state identity. The backup's durable acknowledgement is an additional D-034 requirement; ordinary participant mirrors remain asynchronous and do not form an all-player quorum.
- Noncritical WorldState changes retain D-034's batching and flush rules. Before promotion, a candidate behind the relay's accepted sequence/digest receives the latest complete canonical snapshot, then durably flushes and verifies that exact watermark.
- On primary loss, the relay fences the former coordinator term. It promotes only a candidate that proves the accepted sequence/digest, has no gap, and confirms durable readiness. The relay must not promote an arbitrary participant, the room admin merely because they are admin, or the legacy Team.state cache.
- If the designated backup is lost while the primary remains active, the primary attempts to appoint another fully caught-up participant. If no eligible backup exists, the session may continue in clearly indicated **degraded-durability mode** under D-034's original primary-only durable-write-before-broadcast rule. The absence of a backup alone does not freeze gameplay.
- If the primary then fails and no safe replica can be promoted, recover from the best verifiable durable checkpoint. Roll mutable shared state back to the last checkpoint whose identity/content is verifiable; do not accept uncertain later mutable changes based on a newer timestamp/revision. Salvage additional valid monotonic progress through D-039's all-participant, field-specific merge. If no common checkpoint can be established, use D-039 across all eligible compatible WorldStates rather than choosing one entire save. Apply D-060 to any remaining mutable conflicts, preserve all PlayerState and local U/T, and start a new sessionEpoch.
- No separate whole-save selection popup is being added. The existing D-039 reconciliation and D-060 field-specific conflict handling are reused.

This policy is owner-approved. The proposed mechanics for replica identity, backup selection, critical-event acknowledgement ordering, event outcomes, degraded mode, checkpoint verification, and coordinator fencing are documented separately in [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md), which remains Draft and requires owner review. No Shipwright or Anchor source/protocol change is authorized by D-070.

### Related technical RFC — canonical events and recovery

D-070's backup/replica mechanics are tracked separately in [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md) to keep this RFC focused on scene/area clocks and the foreground resynchronization barrier. RFC-004 is a technical proposal only; it does not authorize a wire protocol or implementation.

### Relay findings and why a small control-plane change is required

The current pinned relay is not yet capable of this contract:

- [client.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/client.go) forwards REQUEST_TEAM_STATE to an online teammate or returns the in-memory team snapshot plus queued packets; UPDATE_TEAM_STATE replaces Team.state and clears the queue. The generic targeted-team packet path does not verify that the sender is the current canonical coordinator.
- [team.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/team.go) holds Team.state and a bounded 512-event queue; when it overflows, it drops oldest events. That is not an acceptable silent recovery policy for a sequenced shared-state stream.
- [room.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/room.go) records an ownerClientId in room state, but that identity is not the session coordinator and must not be reused as one without an explicit role mapping.
- [server.go](https://github.com/garrettjoecox/anchor/blob/55971905898c5716d9e14896034b02d676eeda36/server.go) keeps rooms and clients in memory and removes inactive rooms after five minutes. This remains transport/session infrastructure, not a durable campaign database.

The minimal relay extension is therefore a per-team control plane for epoch/term/sequence validation, resync subscriptions and bounded ordered buffers. It must not deserialize/merge WorldState or make gameplay ownership decisions. Relay restart destroys that ephemeral control plane; clients must then use D-039 with participant saves to create a fresh sessionEpoch.
### Pending outgoing work and stale queues

A client must not blindly replay an old outgoing queue after reconnect:

- Old PLAYER_UPDATE and other transient packets are discarded; publish a fresh one only after resync.
- A shared critical event submitted before suspension/disconnect must have a stable idempotency/event ID. The resync request lists unresolved IDs; the coordinator reports whether each is already committed/included, rejected, or still unknown. Retry only after resolving its outcome, using the same event ID so a retry cannot duplicate a claim or progression event.
- An event with an unknown outcome is not automatically replayed and must not be treated as committed. Keep the client gated until the event is resolved or the session recovery path is invoked.
- Incoming packets are tagged with the receiving connectionGeneration and sessionEpoch. Drop packets from an old connection generation or wrong session epoch before they reach game-thread dispatch. The resync fence then handles ordering within the current generation.

This requires changes beyond the current Anchor queues, which lack connection-generation tags and application-level sequence/ack barriers. Existing team-state request/snapshot packets are not sufficient for this contract.

### Area-clock application and occupancy

- Keep the participant's last logical-area occupancy during app backgrounding/suspension (D-068). An unexpected transport loss retains it only until the agreed reconnect grace period expires. Explicit area/session exit releases it immediately.
- If occupancy is still retained, apply the snapshot's active clock for that same logical area and clock instance. Use the actual current scene/area identity rather than assuming the old one.
- Apply shared dayTime after the returning client's scene/room command stream has completed, so SoH room/alternate-header TIME_SETTINGS commands do not subsequently overwrite the synchronized clock. If scene loading is still in progress, retain the received clock as pending and apply it at the active-room commit boundary defined by Step 1.
- If the reconnect grace period expired, the participant is no longer an occupant. Treat re-entry using D-063: adopt an existing active clock if other participants still occupy that area; otherwise use normal SoH scene-entry setup and create a new clock instance. Never resurrect an expired clock or catch up by wall time.
- If no participant occupies an area, there is no active clock to send or retain.

### Failure and recovery behavior

- Incompatible campaign/session/schema/protocol identity: refuse to apply the snapshot and require the appropriate compatibility or new-session flow.
- Missing live session state or unavailable coordinator: first attempt D-070's fenced promotion of a fully verified durable backup. If none is safe, invoke D-070's verified-checkpoint fallback and D-039 all-participant reconciliation; never fall back to Anchor's relay cache or one participant's whole saved snapshot.
- Snapshot digest failure, truncation, sequence gap that cannot be replayed, or unresolved critical event: remain gated; retry a full snapshot or enter explicit session recovery. Never silently mark resync successful.
- A relay restart/room expiry can destroy the relay's in-memory cache. The relay cannot reconstruct canonical live state after that loss. D-034's durable participant saves remain the recovery inputs; the relay is not promoted to durable authority by this proposal.

### Open implementation/design details

This proposal does not decide the reconnect grace-period duration (D-068), final durable representation of event idempotency outcomes, the latest-snapshot size/framing cap, or cadence/encoding of area-clock updates. D-069's single sequence and D-070's primary/backup plus verified-checkpoint fallback policy are owner-approved. The snapshot publisher and two-layer serialization fence remain technical proposals. RFC-004's D-071 reconciliation now proposes one volatile latest full WorldState snapshot per relay team rather than a retained event tail or chunked transfer. Remaining engineering work includes initial coordinator assignment if the D-034 startup flow does not already define it, backup selection/replacement and eligibility, durable acknowledgement ordering, checkpoint identity/verification and retention, degraded-mode signalling, mixed-event outcome recovery, worst-case snapshot measurement, area-clock update cadence, and D-068 grace-period/race handling. The player-facing choice between indefinite pause and a recovery path is resolved by D-070.

No Shipwright source, Anchor protocol, HarkinianPad integration, build, or runtime behavior is changed or authorized by this design draft.

## Full retail scene inventory

- `SCENE_HYRULE_FIELD` (`0x51`): advancing-time example confirmed by the owner.
- `SCENE_KOKIRI_FOREST` (`0x55`): frozen-time example confirmed by the owner.
- All other values remain pending until room command payloads and active alternate headers are audited. The alias groups above also require checking that their room/layer settings are compatible.

| Scene ID | Scene enum | Binary scene symbol | Rooms | Entrance spawn slots | Provisional area ID | Clock behavior |
|---|---|---|---:|---|---|---|
| 0x00 | `SCENE_DEKU_TREE` | `ydan_scene` | 12 | 2 (0,1) | `scene:SCENE_DEKU_TREE` | Room/layer time settings pending verification |
| 0x01 | `SCENE_DODONGOS_CAVERN` | `ddan_scene` | 17 | 2 (0,1) | `scene:SCENE_DODONGOS_CAVERN` | Room/layer time settings pending verification |
| 0x02 | `SCENE_JABU_JABU` | `bdan_scene` | 16 | 2 (0,1) | `scene:SCENE_JABU_JABU` | Room/layer time settings pending verification |
| 0x03 | `SCENE_FOREST_TEMPLE` | `Bmori1_scene` | 23 | 3 (0,1,2) | `scene:SCENE_FOREST_TEMPLE` | Room/layer time settings pending verification |
| 0x04 | `SCENE_FIRE_TEMPLE` | `HIDAN_scene` | 27 | 2 (0,1) | `scene:SCENE_FIRE_TEMPLE` | Room/layer time settings pending verification |
| 0x05 | `SCENE_WATER_TEMPLE` | `MIZUsin_scene` | 23 | 2 (0,1) | `scene:SCENE_WATER_TEMPLE` | Room/layer time settings pending verification |
| 0x06 | `SCENE_SPIRIT_TEMPLE` | `jyasinzou_scene` | 29 | 5 (0,1,2,3,4) | `scene:SCENE_SPIRIT_TEMPLE` | Room/layer time settings pending verification |
| 0x07 | `SCENE_SHADOW_TEMPLE` | `HAKAdan_scene` | 23 | 4 (0,1,2,3) | `scene:SCENE_SHADOW_TEMPLE` | Room/layer time settings pending verification |
| 0x08 | `SCENE_BOTTOM_OF_THE_WELL` | `HAKAdanCH_scene` | 7 | 2 (0,1) | `scene:SCENE_BOTTOM_OF_THE_WELL` | Room/layer time settings pending verification |
| 0x09 | `SCENE_ICE_CAVERN` | `ice_doukutu_scene` | 12 | 2 (0,1) | `scene:SCENE_ICE_CAVERN` | Room/layer time settings pending verification |
| 0x0A | `SCENE_GANONS_TOWER` | `ganon_scene` | 10 | 3 (0,1,2) | `scene:SCENE_GANONS_TOWER` | Room/layer time settings pending verification |
| 0x0B | `SCENE_GERUDO_TRAINING_GROUND` | `men_scene` | 11 | 1 (0) | `scene:SCENE_GERUDO_TRAINING_GROUND` | Room/layer time settings pending verification |
| 0x0C | `SCENE_THIEVES_HIDEOUT` | `gerudoway_scene` | 6 | 13 (0,1,2,3,4,5,6,7,8,9,10,11,12) | `scene:SCENE_THIEVES_HIDEOUT` | Room/layer time settings pending verification |
| 0x0D | `SCENE_INSIDE_GANONS_CASTLE` | `ganontika_scene` | 20 | 8 (0,1,2,3,4,5,6,7) | `scene:SCENE_INSIDE_GANONS_CASTLE` | Room/layer time settings pending verification |
| 0x0E | `SCENE_GANONS_TOWER_COLLAPSE_INTERIOR` | `ganon_sonogo_scene` | 5 | 8 (0,1,2,3,4,5,6,7) | `scene:SCENE_GANONS_TOWER_COLLAPSE_INTERIOR` | Room/layer time settings pending verification |
| 0x0F | `SCENE_INSIDE_GANONS_CASTLE_COLLAPSE` | `ganontikasonogo_scene` | 2 | 1 (0) | `scene:SCENE_INSIDE_GANONS_CASTLE_COLLAPSE` | Room/layer time settings pending verification |
| 0x10 | `SCENE_TREASURE_BOX_SHOP` | `takaraya_scene` | 7 | 1 (0) | `scene:SCENE_TREASURE_BOX_SHOP (provisional)` | Multi-room grouping and room settings require review |
| 0x11 | `SCENE_DEKU_TREE_BOSS` | `ydan_boss_scene` | 2 | 1 (0) | `scene:SCENE_DEKU_TREE_BOSS` | Room/layer time settings pending verification |
| 0x12 | `SCENE_DODONGOS_CAVERN_BOSS` | `ddan_boss_scene` | 2 | 1 (0) | `scene:SCENE_DODONGOS_CAVERN_BOSS` | Room/layer time settings pending verification |
| 0x13 | `SCENE_JABU_JABU_BOSS` | `bdan_boss_scene` | 2 | 1 (0) | `scene:SCENE_JABU_JABU_BOSS` | Room/layer time settings pending verification |
| 0x14 | `SCENE_FOREST_TEMPLE_BOSS` | `moribossroom_scene` | 2 | 1 (0) | `scene:SCENE_FOREST_TEMPLE_BOSS` | Room/layer time settings pending verification |
| 0x15 | `SCENE_FIRE_TEMPLE_BOSS` | `FIRE_bs_scene` | 2 | 1 (0) | `scene:SCENE_FIRE_TEMPLE_BOSS` | Room/layer time settings pending verification |
| 0x16 | `SCENE_WATER_TEMPLE_BOSS` | `MIZUsin_bs_scene` | 2 | 1 (0) | `scene:SCENE_WATER_TEMPLE_BOSS` | Room/layer time settings pending verification |
| 0x17 | `SCENE_SPIRIT_TEMPLE_BOSS` | `jyasinboss_scene` | 4 | 2 (0,2) | `scene:SCENE_SPIRIT_TEMPLE_BOSS` | Room/layer time settings pending verification |
| 0x18 | `SCENE_SHADOW_TEMPLE_BOSS` | `HAKAdan_bs_scene` | 2 | 1 (0) | `scene:SCENE_SHADOW_TEMPLE_BOSS` | Room/layer time settings pending verification |
| 0x19 | `SCENE_GANONDORF_BOSS` | `ganon_boss_scene` | 1 | 1 (0) | `scene:SCENE_GANONDORF_BOSS` | Room/layer time settings pending verification |
| 0x1A | `SCENE_GANONS_TOWER_COLLAPSE_EXTERIOR` | `ganon_final_scene` | 1 | 8 (0,1,2,3,4,5,6,7) | `scene:SCENE_GANONS_TOWER_COLLAPSE_EXTERIOR` | Room/layer time settings pending verification |
| 0x1B | `SCENE_MARKET_ENTRANCE_DAY` | `entra_scene` | 1 | 3 (0,1,2) | `market_entrance` | Room/layer time settings pending verification |
| 0x1C | `SCENE_MARKET_ENTRANCE_NIGHT` | `entra_n_scene` | 1 | 3 (0,1,2) | `market_entrance` | Room/layer time settings pending verification |
| 0x1D | `SCENE_MARKET_ENTRANCE_RUINS` | `enrui_scene` | 1 | 3 (0,1,2) | `market_entrance` | Room/layer time settings pending verification |
| 0x1E | `SCENE_BACK_ALLEY_DAY` | `market_alley_scene` | 1 | 5 (0,1,2,3,4) | `market_back_alley` | Room/layer time settings pending verification |
| 0x1F | `SCENE_BACK_ALLEY_NIGHT` | `market_alley_n_scene` | 1 | 5 (0,1,2,3,4) | `market_back_alley` | Room/layer time settings pending verification |
| 0x20 | `SCENE_MARKET_DAY` | `market_day_scene` | 1 | 11 (0,1,2,3,4,5,6,7,8,9,10) | `market_square` | Room/layer time settings pending verification |
| 0x21 | `SCENE_MARKET_NIGHT` | `market_night_scene` | 1 | 11 (0,1,2,3,4,5,6,7,8,9,10) | `market_square` | Room/layer time settings pending verification |
| 0x22 | `SCENE_MARKET_RUINS` | `market_ruins_scene` | 1 | 11 (0,1,2,3,4,5,6,7,8,9,10) | `market_square` | Room/layer time settings pending verification |
| 0x23 | `SCENE_TEMPLE_OF_TIME_EXTERIOR_DAY` | `shrine_scene` | 1 | 2 (0,1) | `temple_of_time_exterior` | Room/layer time settings pending verification |
| 0x24 | `SCENE_TEMPLE_OF_TIME_EXTERIOR_NIGHT` | `shrine_n_scene` | 1 | 2 (0,1) | `temple_of_time_exterior` | Room/layer time settings pending verification |
| 0x25 | `SCENE_TEMPLE_OF_TIME_EXTERIOR_RUINS` | `shrine_r_scene` | 1 | 2 (0,1) | `temple_of_time_exterior` | Room/layer time settings pending verification |
| 0x26 | `SCENE_KNOW_IT_ALL_BROS_HOUSE` | `kokiri_home_scene` | 1 | 1 (0) | `scene:SCENE_KNOW_IT_ALL_BROS_HOUSE` | Room/layer time settings pending verification |
| 0x27 | `SCENE_TWINS_HOUSE` | `kokiri_home3_scene` | 1 | 1 (0) | `scene:SCENE_TWINS_HOUSE` | Room/layer time settings pending verification |
| 0x28 | `SCENE_MIDOS_HOUSE` | `kokiri_home4_scene` | 1 | 1 (0) | `scene:SCENE_MIDOS_HOUSE` | Room/layer time settings pending verification |
| 0x29 | `SCENE_SARIAS_HOUSE` | `kokiri_home5_scene` | 1 | 1 (0) | `scene:SCENE_SARIAS_HOUSE` | Room/layer time settings pending verification |
| 0x2A | `SCENE_KAKARIKO_CENTER_GUEST_HOUSE` | `kakariko_scene` | 1 | 1 (0) | `scene:SCENE_KAKARIKO_CENTER_GUEST_HOUSE` | Room/layer time settings pending verification |
| 0x2B | `SCENE_BACK_ALLEY_HOUSE` | `kakariko3_scene` | 1 | 1 (0) | `scene:SCENE_BACK_ALLEY_HOUSE` | Room/layer time settings pending verification |
| 0x2C | `SCENE_BAZAAR` | `shop1_scene` | 1 | 2 (0,1) | `scene:SCENE_BAZAAR` | Room/layer time settings pending verification |
| 0x2D | `SCENE_KOKIRI_SHOP` | `kokiri_shop_scene` | 1 | 1 (0) | `scene:SCENE_KOKIRI_SHOP` | Room/layer time settings pending verification |
| 0x2E | `SCENE_GORON_SHOP` | `golon_scene` | 1 | 1 (0) | `scene:SCENE_GORON_SHOP` | Room/layer time settings pending verification |
| 0x2F | `SCENE_ZORA_SHOP` | `zoora_scene` | 1 | 1 (0) | `scene:SCENE_ZORA_SHOP` | Room/layer time settings pending verification |
| 0x30 | `SCENE_POTION_SHOP_KAKARIKO` | `drag_scene` | 1 | 3 (0,1,2) | `scene:SCENE_POTION_SHOP_KAKARIKO` | Room/layer time settings pending verification |
| 0x31 | `SCENE_POTION_SHOP_MARKET` | `alley_shop_scene` | 1 | 1 (0) | `scene:SCENE_POTION_SHOP_MARKET` | Room/layer time settings pending verification |
| 0x32 | `SCENE_BOMBCHU_SHOP` | `night_shop_scene` | 1 | 2 (0,1) | `scene:SCENE_BOMBCHU_SHOP` | Room/layer time settings pending verification |
| 0x33 | `SCENE_HAPPY_MASK_SHOP` | `face_shop_scene` | 1 | 1 (0) | `scene:SCENE_HAPPY_MASK_SHOP` | Room/layer time settings pending verification |
| 0x34 | `SCENE_LINKS_HOUSE` | `link_home_scene` | 1 | 2 (0,1) | `scene:SCENE_LINKS_HOUSE` | Room/layer time settings pending verification |
| 0x35 | `SCENE_DOG_LADY_HOUSE` | `impa_scene` | 1 | 1 (0) | `scene:SCENE_DOG_LADY_HOUSE` | Room/layer time settings pending verification |
| 0x36 | `SCENE_STABLE` | `malon_stable_scene` | 1 | 1 (0) | `scene:SCENE_STABLE` | Room/layer time settings pending verification |
| 0x37 | `SCENE_IMPAS_HOUSE` | `labo_scene` | 1 | 2 (0,1) | `scene:SCENE_IMPAS_HOUSE` | Room/layer time settings pending verification |
| 0x38 | `SCENE_LAKESIDE_LABORATORY` | `hylia_labo_scene` | 1 | 2 (0,1) | `scene:SCENE_LAKESIDE_LABORATORY` | Room/layer time settings pending verification |
| 0x39 | `SCENE_CARPENTERS_TENT` | `tent_scene` | 1 | 1 (0) | `scene:SCENE_CARPENTERS_TENT` | Room/layer time settings pending verification |
| 0x3A | `SCENE_GRAVEKEEPERS_HUT` | `hut_scene` | 1 | 1 (0) | `scene:SCENE_GRAVEKEEPERS_HUT` | Room/layer time settings pending verification |
| 0x3B | `SCENE_GREAT_FAIRYS_FOUNTAIN_MAGIC` | `daiyousei_izumi_scene` | 1 | 4 (0,1,2,3) | `scene:SCENE_GREAT_FAIRYS_FOUNTAIN_MAGIC` | Room/layer time settings pending verification |
| 0x3C | `SCENE_FAIRYS_FOUNTAIN` | `yousei_izumi_tate_scene` | 1 | 1 (0) | `scene:SCENE_FAIRYS_FOUNTAIN` | Room/layer time settings pending verification |
| 0x3D | `SCENE_GREAT_FAIRYS_FOUNTAIN_SPELLS` | `yousei_izumi_yoko_scene` | 1 | 3 (0,1,2) | `scene:SCENE_GREAT_FAIRYS_FOUNTAIN_SPELLS` | Room/layer time settings pending verification |
| 0x3E | `SCENE_GROTTOS` | `kakusiana_scene` | 14 | 14 (0,1,2,3,4,5,6,7,8,9,10,11,12,13) | `INSTANCE MAPPING REQUIRED` | Room-specific; candidate one clock per grotto instance |
| 0x3F | `SCENE_REDEAD_GRAVE` | `hakaana_scene` | 1 | 1 (0) | `scene:SCENE_REDEAD_GRAVE` | Room/layer time settings pending verification |
| 0x40 | `SCENE_GRAVE_WITH_FAIRYS_FOUNTAIN` | `hakaana2_scene` | 1 | 1 (0) | `scene:SCENE_GRAVE_WITH_FAIRYS_FOUNTAIN` | Room/layer time settings pending verification |
| 0x41 | `SCENE_ROYAL_FAMILYS_TOMB` | `hakaana_ouke_scene` | 3 | 2 (0,1) | `scene:SCENE_ROYAL_FAMILYS_TOMB` | Room/layer time settings pending verification |
| 0x42 | `SCENE_SHOOTING_GALLERY` | `syatekijyou_scene` | 1 | 2 (0,1) | `scene:SCENE_SHOOTING_GALLERY` | Room/layer time settings pending verification |
| 0x43 | `SCENE_TEMPLE_OF_TIME` | `tokinoma_scene` | 2 | 7 (0,2,3,4,5,6,7) | `scene:SCENE_TEMPLE_OF_TIME` | Room/layer time settings pending verification |
| 0x44 | `SCENE_CHAMBER_OF_THE_SAGES` | `kenjyanoma_scene` | 1 | 2 (0,1) | `scene:SCENE_CHAMBER_OF_THE_SAGES` | Room/layer time settings pending verification |
| 0x45 | `SCENE_CASTLE_COURTYARD_GUARDS_DAY` | `hairal_niwa_scene` | 1 | 2 (0,1) | `castle_courtyard_guards` | Room/layer time settings pending verification |
| 0x46 | `SCENE_CASTLE_COURTYARD_GUARDS_NIGHT` | `hairal_niwa_n_scene` | 1 | 2 (0,1) | `castle_courtyard_guards` | Room/layer time settings pending verification |
| 0x47 | `SCENE_CUTSCENE_MAP` | `hiral_demo_scene` | 1 | 1 (0) | `auxiliary:SCENE_CUTSCENE_MAP` | Auxiliary/cutscene scene; no persistent area clock assumed |
| 0x48 | `SCENE_WINDMILL_AND_DAMPES_GRAVE` | `hakasitarelay_scene` | 7 | 3 (0,1,2) | `scene:SCENE_WINDMILL_AND_DAMPES_GRAVE (provisional)` | Multi-room grouping and room settings require review |
| 0x49 | `SCENE_FISHING_POND` | `turibori_scene` | 1 | 1 (0) | `scene:SCENE_FISHING_POND` | Room/layer time settings pending verification |
| 0x4A | `SCENE_CASTLE_COURTYARD_ZELDA` | `nakaniwa_scene` | 1 | 2 (0,1) | `scene:SCENE_CASTLE_COURTYARD_ZELDA` | Room/layer time settings pending verification |
| 0x4B | `SCENE_BOMBCHU_BOWLING_ALLEY` | `bowling_scene` | 1 | 1 (0) | `scene:SCENE_BOMBCHU_BOWLING_ALLEY` | Room/layer time settings pending verification |
| 0x4C | `SCENE_LON_LON_BUILDINGS` | `souko_scene` | 3 | 3 (0,1,2) | `scene:SCENE_LON_LON_BUILDINGS (provisional)` | Multi-room grouping and room settings require review |
| 0x4D | `SCENE_MARKET_GUARD_HOUSE` | `miharigoya_scene` | 1 | 1 (0) | `scene:SCENE_MARKET_GUARD_HOUSE` | Room/layer time settings pending verification |
| 0x4E | `SCENE_POTION_SHOP_GRANNY` | `mahouya_scene` | 1 | 1 (0) | `scene:SCENE_POTION_SHOP_GRANNY` | Room/layer time settings pending verification |
| 0x4F | `SCENE_GANON_BOSS` | `ganon_demo_scene` | 1 | 1 (0) | `scene:SCENE_GANON_BOSS` | Room/layer time settings pending verification |
| 0x50 | `SCENE_HOUSE_OF_SKULLTULA` | `kinsuta_scene` | 1 | 1 (0) | `scene:SCENE_HOUSE_OF_SKULLTULA` | Room/layer time settings pending verification |
| 0x51 | `SCENE_HYRULE_FIELD` | `spot00_scene` | 1 | 18 (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17) | `hyrule_field` | Advancing — owner-identified example |
| 0x52 | `SCENE_KAKARIKO_VILLAGE` | `spot01_scene` | 1 | 16 (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15) | `scene:SCENE_KAKARIKO_VILLAGE` | Room/layer time settings pending verification |
| 0x53 | `SCENE_GRAVEYARD` | `spot02_scene` | 2 | 9 (0,1,2,3,4,5,6,7,8) | `scene:SCENE_GRAVEYARD` | Room/layer time settings pending verification |
| 0x54 | `SCENE_ZORAS_RIVER` | `spot03_scene` | 2 | 5 (0,1,2,3,4) | `scene:SCENE_ZORAS_RIVER` | Room/layer time settings pending verification |
| 0x55 | `SCENE_KOKIRI_FOREST` | `spot04_scene` | 3 | 13 (0,1,2,3,4,5,6,7,8,9,10,11,12) | `kokiri_forest` | Frozen — owner-identified example |
| 0x56 | `SCENE_SACRED_FOREST_MEADOW` | `spot05_scene` | 1 | 4 (0,1,2,3) | `scene:SCENE_SACRED_FOREST_MEADOW` | Room/layer time settings pending verification |
| 0x57 | `SCENE_LAKE_HYLIA` | `spot06_scene` | 1 | 10 (0,1,2,3,4,5,6,7,8,9) | `scene:SCENE_LAKE_HYLIA` | Room/layer time settings pending verification |
| 0x58 | `SCENE_ZORAS_DOMAIN` | `spot07_scene` | 2 | 5 (0,1,2,3,4) | `scene:SCENE_ZORAS_DOMAIN` | Room/layer time settings pending verification |
| 0x59 | `SCENE_ZORAS_FOUNTAIN` | `spot08_scene` | 1 | 6 (0,1,2,3,4,5) | `scene:SCENE_ZORAS_FOUNTAIN` | Room/layer time settings pending verification |
| 0x5A | `SCENE_GERUDO_VALLEY` | `spot09_scene` | 1 | 5 (0,1,2,3,4) | `scene:SCENE_GERUDO_VALLEY` | Room/layer time settings pending verification |
| 0x5B | `SCENE_LOST_WOODS` | `spot10_scene` | 10 | 10 (0,1,2,3,4,5,6,7,8,9) | `scene:SCENE_LOST_WOODS` | Room/layer time settings pending verification |
| 0x5C | `SCENE_DESERT_COLOSSUS` | `spot11_scene` | 1 | 9 (0,1,2,3,4,5,6,7,8) | `scene:SCENE_DESERT_COLOSSUS` | Room/layer time settings pending verification |
| 0x5D | `SCENE_GERUDOS_FORTRESS` | `spot12_scene` | 2 | 19 (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18) | `scene:SCENE_GERUDOS_FORTRESS` | Room/layer time settings pending verification |
| 0x5E | `SCENE_HAUNTED_WASTELAND` | `spot13_scene` | 2 | 3 (0,1,2) | `scene:SCENE_HAUNTED_WASTELAND` | Room/layer time settings pending verification |
| 0x5F | `SCENE_HYRULE_CASTLE` | `spot15_scene` | 1 | 5 (0,1,2,3,4) | `scene:SCENE_HYRULE_CASTLE` | Room/layer time settings pending verification |
| 0x60 | `SCENE_DEATH_MOUNTAIN_TRAIL` | `spot16_scene` | 1 | 6 (0,1,2,3,4,5) | `scene:SCENE_DEATH_MOUNTAIN_TRAIL` | Room/layer time settings pending verification |
| 0x61 | `SCENE_DEATH_MOUNTAIN_CRATER` | `spot17_scene` | 2 | 6 (0,1,2,3,4,5) | `scene:SCENE_DEATH_MOUNTAIN_CRATER` | Room/layer time settings pending verification |
| 0x62 | `SCENE_GORON_CITY` | `spot18_scene` | 4 | 4 (0,1,2,3) | `scene:SCENE_GORON_CITY` | Room/layer time settings pending verification |
| 0x63 | `SCENE_LON_LON_RANCH` | `spot20_scene` | 1 | 11 (0,1,2,3,4,5,6,7,8,9,10) | `scene:SCENE_LON_LON_RANCH` | Room/layer time settings pending verification |
| 0x64 | `SCENE_OUTSIDE_GANONS_CASTLE` | `ganon_tou_scene` | 1 | 5 (0,1,2,3,4) | `scene:SCENE_OUTSIDE_GANONS_CASTLE` | Room/layer time settings pending verification |

## Required completion checks before implementation

1. Extract every retail scene's `ROOM_LIST`, `SPAWN_LIST`, room headers, and scene/room alternate-header lists from the supported OoT ROM version(s).
2. Resolve each gameplay entrance/spawn slot to its player entry and start room; construct room connectivity/instance groups rather than using scene IDs or room numbers blindly.
3. Inspect **all room headers**, not just scene headers, for `TIME_SETTINGS` commands.
4. Enumerate **all reachable alternate headers** for each relevant scene and room: child day/night, adult day/night, and each reachable cutscene layer. Do not use the default child-day header as a proxy for other configurations.
5. For every reachable configuration, record raw time-command bytes and calculate the **effective result** by applying the actual pinned SoH header-selection, scene-command, room-load, and time-setting handler semantics in execution order. Record fixed-versus-inherited `dayTime`, resulting `envCtx.timeIncrement`, active `gTimeSpeed` (including the `sunsSongState` condition), and whether the effective clock is frozen or advancing with its normal SoH nighttime multiplier and tick-suppression conditions kept distinct.
6. Verify that every participant who can occupy the same logical area observes compatible effective time settings/rates. Where room settings differ, decide whether the grouping is wrong or a deterministic shared-rate rule is required.
7. Verify room transitions and later entrants cannot reset an already occupied area's shared `dayTime` through a local room-load command; the accepted D-063 behavior requires adoption of the occupied area's active clock after setup.
8. Keep every scene/layer/room grouping change versioned in the area catalogue. Do not start implementation from the provisional rows above.

## D-072 alignment — active relay cache loss

D-072 confirms the strict cache-loss rule already stated in the foreground-resynchronization barrier above: if an already-active epoch's relay latest-snapshot cache is missing or corrupt, treat the relay's accepted watermark as lost, fence/close the old epoch, and start a new epoch through D-039. The primary, backup, or any participant mirror must not repopulate the blank relay cache from local state. A sequence-0 baseline may be published only after the new D-039 session has been accepted. This section is a cross-reference to D-072 and does not authorize relay changes.
