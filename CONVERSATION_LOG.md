# Conversation Log

Append dated entries whenever the project owner adds a decision or clarifies an existing one. Keep summaries focused on durable requirements; do not dump unrelated chat text here.

## 2026-11-27 — Initial co-op rules, platform scope, and build constraints

- Confirmed small-key ownership and globally consumed pickup locations: first claimant owns the key, everyone else sees the source empty, and unlocking a door is shared.
- Confirmed separate world and player progression, including the four-player absent-player example: late players catch up on campaign/dungeon progress but do not receive other players' rupees, Deku Nuts, or personal items.
- Added session-start world-source selection: an authorized person chooses one participant's saved world state as the seed; that world state is synchronized to the group without touching their player-state saves.
- Agreed to consider per-feature normal SoH versus co-op behaviour settings where the correct behaviour is uncertain; mandatory anti-duplication and save-separation rules are not optional.
- Limited current platform scope to iOS/iPadOS, macOS Intel/Apple Silicon, Windows, and Linux (CachyOS priority); consoles deferred.
- Confirmed every player must use the same multiplayer version at playtime.
- Confirmed no paid tooling/services and no dependency on GitHub ARM64 runners because previous ARM64 runner starts failed.
- Confirmed desktop family members should build their own copies from source using a simple guided workflow; mobile can be handled differently.
- Identified the need for durable world-state storage: the existing Anchor server keeps team/room state in memory and clears inactive rooms after five minutes.

## 2026-11-27 — Persisted save separation and project continuity

- Clarified that world state and player state should be separate components in each participant's persistent save data, not merely separated transiently when packets are sent.
- Confirmed that choosing a participant's world at session start applies that selected world component to the group while preserving every participant's own player component.
- Left the physical storage layout open: separate files versus separate records/sections in one save container should be decided after inspecting SoH save handling and migration constraints.
- Approved three project-continuity documents: feature RFCs, build history, and troubleshooting journal.
- Located the new public planning repository, PCMan369/oot-coop-planning, and will use it as the source of truth for planning decisions and AI handoffs.

## 2026-11-27 — Completed repository audit and durability clarification

- Confirmed that Anchor room/server lifetime should not define campaign lifetime. Already checkpointed WorldState and each player's PlayerState must survive room closure and relay restart; no permanent server-side database is required. Uncheckpointed/in-flight changes still need an explicit durability policy.
- Audited Anchor server at 55971905898c5716d9e14896034b02d676eeda36: in-memory room/team maps, cached team snapshot, bounded 512-event queue, five-minute inactive-room cleanup, no durable campaign database or shutdown flush. Current owner/admin UI gating is not enforced by the server.
- Audited Shipwright at ad4168a4e46be941e51965c6b9ad7ad891310030: current team snapshot sends selected SaveContext fields; receiver mixes shared flags with inventory assignment. Dungeon key counts and many item grants are shared today, unlike the approved individual player progression. Save hooks and world mechanisms are event-specific.
- Traced the local save pipeline to z_sram.c and z_ss_sram.c (Ctx_WriteSaveFile / Ctx_ReadSaveFile) and reviewed the fields in z64save.h. A separate Claude field-ownership map is the right first technical task before designing the new schema.
- Audited HarkinianPad and libultraship pins. Co-op gameplay logic should remain in common Shipwright; HarkinianPad is the iOS wrapper/build layer. The Anchor symbol-check workflow is not an IPA workflow; the separate unsigned-IPA branch adds packaging checks but is not evidence of a successful build.
- Confirmed current source pins and branch differences in REPO_MAP.md; no builds or runtime tests were performed as part of this source audit.

## 2026-11-27 — HarkinianPad active iOS build branch clarified

- Owner clarified that codemagic/anchor-ios-unsigned-ipa is the branch/workflow configuration currently used to build the iOS app.
- Corrected the project context and repository map: the branch's codemagic.yaml contains both the symbol-check workflow and the unsigned-IPA workflow. The active IPA path is harkinianpad-anchor-ios-unsigned-ipa; do not send the owner back to the symbol-check-only workflow.
- Do not infer the result of a particular build run solely from workflow configuration; record actual run evidence separately.
- Owner plans to switch between two Claude accounts when usage limits interrupt work. GitHub planning files must provide account-independent task checkpoints and handoffs; Claude conversation history is not shared between accounts.

## 2026-11-27 — Confirmed shared-world and personal-progression rules

- Confirmed one campaign-wide day/night clock and shared child/adult age and time-travel progression.
- Confirmed scarecrow songs remain personal. Epona's unlock is shared, but each participant has an individual riding instance.
- Confirmed room/floor exploration discoveries are shared, while map and compass ownership remains personal. Dungeon maps, compasses, and boss keys are personal; small keys retain D-004's personal-key/global-pickup/shared-door rule.
- Approved a campaign-level Gold Skulltula collection choice: either the first collector receives the personal token and globally consumes the location, or every participant can claim that location once for their own token.
- Confirmed shared campaign/story milestones with individually claimable rewards. One player can complete a dungeon and defeat its boss; other players can later visit the completed dungeon and claim their own Spiritual Stone without replaying the boss.
- Confirmed one shared boss encounter/state with individual rewards.
- Deferred Randomizer support until the vanilla co-op experience is reliable.
- Agreed to keep campaign settings small and understandable, with the Skulltula mode as an explicit group-level choice rather than making core co-op invariants optional.
- Confirmed that joining participants should first see a short summary of meaningful campaign-world changes and confirm whether to proceed. A simple confirmation prompt is an acceptable fallback. Declining must leave local data untouched; accepting imports only WorldState and preserves PlayerState.

## 2026-11-27 — Accepted save-schema ownership defaults (TASK-002 start)

- Owner accepted these defaults for the WorldState/PlayerState schema (recorded as D-024): songs and heart pieces are personal and individually claimable; essential equipment and major rewards are personal and individually claimable; ordinary unique pickups are globally consumed unless explicitly classified as individual rewards; overworld area discoveries and stable dungeon puzzle solutions are shared; temporary timers and transient puzzle state are not persistent campaign progression; beans and ammunition are personal; personal statistics and local metadata are never copied between players.
- TASK-002 started: RFC-001 schema and ownership-mask RFC. No implementation. A round-trip test needs real vanilla saves, which are not currently available to the assistant.

## 2026-11-27 — TASK-002 scope clarifications

- Keep TASK-002 design-only: do not request or wait for save files, do not create a splitter script; specify the round-trip test without claiming it passed.
- Unverified bits are not given blanket defaults as sync rules; mark them unresolved, preserve them in migration, do not synchronize until verified (recorded as D-025).
- Ownership table must explicitly cover heart containers, maximum health, heart pieces, wallet upgrades, rupees, capacity upgrades and individual equipment (RFC-001 §1.2).


## 2026-11-27 — Map/compass and Gold Skulltula decisions

- Confirmed maps and compasses can each be claimed once by every participant at the same reward location (D-026).
- Set individual Skulltula collection as the new-campaign default (D-027); the group can change modes only until the first claim, which locks the mode (D-028).
- Confirmed that a legacy save founding a shared-mode campaign seeds the shared consumed-location set from its existing `gsFlags`, while token counts remain personal (D-029).

## 2026-11-28 — TASK-002R audits complete

- Five RFC-001 corrections applied; AUD-SW, AUD-BIT and AUD-CL results recorded in the RFC. RFC-001 remains Needs review. Owner decisions are listed in `CURRENT_TASK.md`.


## 2026-11-28 — Owner approval of RFC-001 audit decisions

- Approved conservative scene-flag ownership: Water Temple `swch` 0x1C–0x1E is W; Forest Temple Poe-fight marker `swch` 0x1B is T; other untraced `swch` and all `clear` bits remain U pending runtime observation. Word-level sharing is rejected (D-030).
- Approved the RFC-001 A/B/C/U reward categories and boundaries, including Great Fairy rewards, static bottle reward chests, the Frog minigame rupee/heart-piece split, and the rule that mechanism-coupled or otherwise unclassified locations remain U (D-031).
- Confirmed `infTable[26]` dungeon-entrance discovery as shared W; `sohStats` discovery statistics remain personal (D-032).
- Approved disabling Bottle Adventure during co-op while preserving affected data locally as U; ordinary single-player behavior remains available (D-033).
- Approved v1 checkpoint policy: durable critical writes before broadcast with zero acknowledged-loss window; at most 30 seconds for noncritical WorldState-only batching; full snapshots plus verified `.prev`; non-authoritative participant mirrors do not block play; Anchor remains relay. Platform file/directory sync durability must be verified (D-034).
- RFC-001 remains **Needs review** pending a final consistency pass. TASK-003, tooling, and all source-code changes remain unauthorized and unstarted.

## 2026-11-29 — TASK-002R final RFC consistency pass

- Applied D-030–D-034 to RFC-001: `randomizerInf` all U in `player.local` (no P field), per-dungeon `Door_Warp1` table and corrected R3, D-031 categories with mechanism-coupled chests U, Water 0x1C–0x1E W / Forest 0x1B T, `infTable[26]` W, Bottle Adventure disabled in co-op, D-034 critical-vs-batched policy in §5, W-consumed fallback removed from §7. Edited `z_door_warp1.c` citations re-verified at the pin. RFC-001 remains Needs review; no approval, TASK-003, tooling or source change.

## 2026-11-29 — §1.2 heart-piece row corrected

- Heart-piece row now records the verified 0–4 packed count and the text-box-close rollover (`z_message_PAL.c` L4667–4672, checked at the pin). Nothing else changed; RFC-001 remains Needs review.


## 2026-11-29 — RFC-001 formally approved

- Owner formally approved RFC-001 as written at `b6cd081df964c4a7c861038907a4d98fb6809577`; recorded as D-035. RFC-001 status and FEATURE_RFCS index updated to **Approved**.
- Resolved OPEN_QUESTIONS persisted-layout question 1: use one save container with separate versioned `world` and `player` sections, retaining local U/T data and unchanged sibling sections.
- Next: TASK-003 — offline ownership-mask and save validation tooling (mask table, classified claim list, pure split/recombine/replace-world library, P1–P10 tests). No Shipwright/game-source changes or SaveManager integration are authorized.
- TASK-003 files have not been created. The owner must choose the tooling location (planning repository `tools/` directory or a separate repository) before implementation begins.


## 2026-11-29 — Small-key disconnect soft-lock concern

- Logged an unresolved risk with D-004: because the first collector owns the small key and the pickup spot is globally consumed, a disconnected or unavailable key-holder could potentially block the remaining party.
- Revisit individual small-key claims versus another recovery rule, including dungeon-balance implications. No decision made; D-004 remains unchanged for now.

## 2026-11-29 — TASK-003 tooling location selected

- Owner selected **Option A**: create TASK-003 tooling under `PCMan369/oot-coop-planning/tools/`.
- No separate repository will be created. TASK-003 is ready for Claude; the implementation must follow the scope and hard limits in `CURRENT_TASK.md`.


## 2026-11-30 — TASK-003 review and TASK-004 planning

- Independently inspected TASK-003 at `dd64211` and the pinned SaveManager baseline at `PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030`. The isMasterQuest inference is correct when no explicit quest override is supplied; however, `run_real()` still passes fixture params with `quest="vanilla"`, bypassing inference. Correct that runner before a future real MQ validation.
- Clarified that CLI totals are 52 synthetic PASS + 18 real-save PASS = 70 PASS, 0 FAIL, 1 table-only real P1 NOT RUN. Real P8 is a Python scratch model, and P9 is still approximate; the only real samples are two early vanilla saves.
- Added `TASK-004_SAVE_MANAGER_PLAN.md` as a proposal covering the C++ codec, split-aware SaveManager read/write, developer-gated legacy migration, startup metadata, backup/recovery, platform durability, tests, checkpoints, and strict non-goals.
- Updated `CURRENT_TASK.md` to make TASK-004 planning the active checkpoint. **No TASK-004 source implementation or builds are approved.** The owner must separately approve the plan before Shipwright changes.


## 2026-11-30 — Review of TASK-003 quest-runner correction

- Verified `main` at `5dc5101`; quest inference is now exercised by real-save paths because `real_params()` omits `quest`. The added tests cover vanilla/MQ inference, same-MQ P5, and mixed-quest P5 reporting.
- Found one remaining test-reporting edge case: mixed-quest P5 catches `SplitError` around both `Split()` and `ReplaceWorld()`. A failure while constructing either split input could be mislabeled as a verified quest-mismatch refusal. Narrow the try/catch to `ReplaceWorld()` after both split inputs are built successfully, and add a regression test.
- Corrected the stale TASK-003 closeout sentence in `CURRENT_TASK.md`. TASK-004 remains proposal-only and unauthorized for source edits/builds.

## 2026-12-03 — D-039: replace single-source session start with WorldState merge

The owner clarified that resuming a campaign must not replace everyone's world with one participant's snapshot, even if a host/admin selects it. Different participants can hold unique valid progress (for example, one has dungeons A and C complete while another has A and B). The session-start/resume rule is now to merge every participating player's compatible saved WorldState, retaining the greatest valid shared progress across the inputs, then distribute the merged WorldState while preserving each participant's PlayerState and local U/T data.

D-039 was added to DECISIONS.md. D-002 is marked superseded. D-010, D-011, and D-023, RFC-001 (A6), SESSION_STATE_MODEL.md, PROJECT_CONTEXT.md, OPEN_QUESTIONS.md, ROADMAP.md, FEATURE_RFCS.md, SAVE_SYSTEM_AUDIT.md, CURRENT_TASK.md, and TASK-004_CHECKPOINT4_PLAN.md were updated to remove the single-source assumption and record field-specific merge requirements. Blanket numeric maximum/bitwise OR is not permitted; mutable-field conflict handling, compatibility/fork UX, and merged-revision rules remain open. This is a design update only: no Shipwright edits, builds, or runtime implementation are authorized by it.

## 2026-12-13 — TASK-004 Checkpoint 4 owner build and runtime verification

- The owner built, linked and launched Shipwright `task-004-split-save` at `477696e33992be6fd1ae50c1c72e47cd55c8d488` on CachyOS x86_64 and Intel macOS x86_64. The MacBook checkout is `~/Projects/Shipwright-coop`; its build directory is `build-cmake-coop`. The CachyOS checkout path was not captured.
- CachyOS: transferred vanilla legacy save loaded; modify/save/close/reopen/reload passed. A new save was created in a separate empty slot without damaging the transferred save. Saving felt a little slower but completed; no timing data exists. Copy/delete/Reset / Return to Spawn remain untested/not reported.
- Intel Mac: CMake 4.4.5, Ninja 1.13.2 and AppleClang 21.0.0.21000101; configure/build/link/launch succeeded. Linker warned that several Homebrew dylibs were built for macOS 14.0/26.0 although the project target was 10.15. Local launch worked; older-macOS support is not established.
- Owner reports the existing Anchor connection and synchronization between CachyOS and Intel macOS worked in a basic smoke test. Exact host direction and reconnect/event coverage were not recorded. This does not implement or validate D-039's all-participant WorldState merge.
- Clarified `global.sav` only contains audio, Z-targeting and language settings; other UI/application settings are stored separately, so the initial observation was expected.
- Created [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) and updated CURRENT_TASK, Checkpoint 4 plan, BUILD_HISTORY, BUILD_MATRIX and TEST_MATRIX. Checkpoint 5 and merge/PR remain unauthorized; D-039 remains unimplemented.


## 2026-12-13 — D-053–D-059: area clocks and D-039 session policies

- Amended D-012: players in the same gameplay area share its day/night time; different areas may have different local time states and retain normal SoH time behavior. No new background clock or special empty-area/between-session persistence behavior is requested.
- Confirmed Sun's Song affects only participants in the current area. Child/adult age remains campaign-wide; the intended group age-change flow reunites participants at the Temple of Time (D-053–D-055).
- Confirmed Water Temple water level is shared by everyone and is one mutually exclusive state, not a set of independent flags (D-056).
- Confirmed D-039 must merge independently meaningful partial dungeon/story milestones, not only completed-dungeon booleans (D-057).
- Confirmed a participant who declines is excluded from the merge; recalculate and request fresh acceptance from the remaining group. Required unresolved conflicts block session startup; saves remain untouched until final acceptance (D-058).
- Defined revisions as accepted campaign-state generations. sourcePlayerId identifies the coordinator/publisher, while contributor provenance is separate; clients should verify a deterministic merged-state digest (D-059).
- Drafted RFC-002_WORLDSTATE_MERGE.md and updated SESSION_STATE_MODEL.md, OPEN_QUESTIONS.md, PROJECT_CONTEXT.md, FEATURE_RFCS.md, RFC-001 schema notes, and CURRENT_TASK.md. This is design documentation only: no Shipwright edits, implementation, builds, or PR.

## 2026-12-13 — D-060–D-062: conflict tie-break, age-transition prompt, and campaign import

- Confirmed that participants should try to agree on mutable shared-world conflicts; if they cannot, the current Anchor session admin makes the final field-specific decision. This does not make the admin's entire saved WorldState authoritative (D-060).
- Confirmed the Temple of Time age-change flow: currently connected participants elsewhere receive an offer to magically teleport to the Temple without normal travel/entrance requirements. Declining or not responding leaves them in place and does not block the campaign-wide age transition (D-061).
- Confirmed human-readable campaign names and a separate, explicit cross-campaign merge/import flow. The UI must name source and destination campaigns, warn that shared progress in the other campaign may change, require confirmation, and preserve an untouched, separately selectable backup of the original campaign/save (D-062).
- Clarified that lower-revision snapshots from the same compatible campaign remain merge inputs because they may contain unique valid progress; offline participants contribute when they return and join a later reconciliation.
- Updated RFC-002, DECISIONS, SESSION_STATE_MODEL, OPEN_QUESTIONS, PROJECT_CONTEXT, FEATURE_RFCS, and CURRENT_TASK. This remains design-only: no Shipwright edits, merge engine, Anchor protocol, SaveManager writes, Checkpoint 5, builds, merge or PR.

## 2026-12-13 — RFC-002 source review: scene clocks and safe dungeon milestones

- Audited pinned Shipwright source PCMan369/Shipwright@477696e33992be6fd1ae50c1c72e47cd55c8d488.
- Clock findings: SaveContext has one active dayTime per game instance; scene command time settings choose the scene's initial time and time rate; rooms in the loaded scene share that environment. Sun's Song already distinguishes moving-time and frozen-time scenes. RFC-002 now proposes a stable logical scene-to-area mapping, clocks only for occupied areas, no empty-area background simulation, derived nightFlag, and per-area idempotent Sun's Song events. totalDays/related counters remain unclassified pending source audit.
- Dungeon findings: room/floor exploration is the established shared discovery state. Most swch flags and all clear flags remain U under D-030; Forest Temple Stalfos logic proves clear flags can be reset, and clear flags can gate chest appearance. Chest/collect sharing remains limited to approved claim-list entries. Several blue-warp flags mix completion and personal reward gating; Spirit/Shadow completion is stored in all-U randomizerInf.
- RFC-002 now proposes world.completion as a semantic ledger of individually named source-verified shared milestones, separate from personal reward claims. It explicitly forbids broad raw-flag unions or speculative legacy inference. The exact scene groupings and milestone list remain unfinished; this is still design-only and authorizes no Shipwright changes or D-039 implementation.

## 2026-12-13 — RFC-002 owner-review package completed

- RFC-002 is now marked Needs review, not Approved. It includes a pinned source audit, five explicit day/night/era scene-variant groups, an active-only area-clock lifecycle, derived nightFlag, per-area Sun's Song arbitration, and D-060 mutable-field tie-breaking.
- The dungeon audit distinguishes the current safe v1 merge baseline (room/floor discovery, world-map/entrance discovery, approved claim-list entries, and Water Temple's mutually exclusive F1/F2/F3 state) from unsupported raw flags. It records why clear flags can be reset, why switch bits remain U/T, and why blue-warp flags mix completion and personal reward gates.
- RFC-002 proposes a semantic world.completion set of stable milestone IDs, separating shared boss/puzzle achievements from per-player reward claims. Ambiguous legacy flags remain local until a versioned per-dungeon converter exists.
- Day-counter review: bgsDayCount remains player-local due Biggoron forging; totalDays is not used to drive multi-area clocks and its long-term schema/mask treatment remains open.
- Updated RFC-001 schema notes, OPEN_QUESTIONS, SESSION_STATE_MODEL, FEATURE_RFCS, CURRENT_TASK, and this log. No Shipwright edits, merge engine, Anchor protocol, SaveManager writes, Checkpoint 5, builds, merge or PR were authorized.


## 2026-12-13 — RFC-002 owner review feedback: clock scope and dungeon milestones

- The owner accepted RFC-002 §11.1 item 2: one active clock per occupied logical area, normal SoH setup on first entry, later entrants adopt the active clock, and the clock is removed when the last participant leaves. No empty-area background or retained clock (D-063).
- The owner accepted §11.1 item 3: represent verified shared dungeon/story progress as stable semantic milestone IDs in `world.completion`, while keeping personal reward claims separate and avoiding raw blue-warp/switch/clear flag unions (D-064). The exact per-dungeon milestone inventory remains open.
- The owner corrected §11.1 item 1: the five listed day/night/era groups are only known multi-scene aliases, not a full gameplay-area list. Every scene needs an area assignment and its own normal frozen/advancing time behavior. Kokiri Forest (time does not pass) and Hyrule Field (time advances) are distinct-area examples (D-065).
- RFC-002 §4.2, §11.1, SESSION_STATE_MODEL, OPEN_QUESTIONS, CURRENT_TASK and DECISIONS were updated. §11.1 items 4–5 remain unreviewed. This remains design-only; no Shipwright source, merge engine, Anchor protocol, SaveManager writes, Checkpoint 5, builds, merge or PR were authorized.

## 2026-12-13 — RFC-002 owner review: conservative legacy dungeon treatment

- The owner accepted RFC-002 §11.1 item 4 (D-066): ambiguous legacy completion/reward flags remain local and are not inferred into shared semantic milestones.
- The first safe version is not required to recover every historical partial dungeon mechanism from old saves. Any later recovery requires a reviewed, versioned, per-dungeon converter that distinguishes shared completion from personal reward claims.
- Updated RFC-002, DECISIONS, CURRENT_TASK, OPEN_QUESTIONS, SESSION_STATE_MODEL, and this log. RFC-002 remains Needs review; item 5 (day-counter treatment) remains unreviewed. This is design/documentation only and does not authorize Shipwright changes, D-039 implementation, Anchor protocol changes, SaveManager writes, Checkpoint 5, builds, merge, or PR.

## 2026-12-14 — RFC-002 owner review: day-counter treatment

- The owner accepted RFC-002 §11.1 item 5 (D-067): `bgsDayCount` remains personal because Biggoron-forging logic uses and clears it per save; `totalDays` is not used to drive or reconcile separate area clocks.
- The long-term schema/mask placement of `totalDays` is still a technical question. Preserve the existing v1 representation until a separately reviewed migration decides whether it remains campaign metadata or moves outside WorldState.
- Updated RFC-002, DECISIONS, CURRENT_TASK, OPEN_QUESTIONS, SESSION_STATE_MODEL, RFC-001 schema notes, and this log. All five owner-review policy items have now received a response, but RFC-002 remains Needs review because the complete scene-to-area/time-behavior map and other technical work remain unfinished. Design/documentation only; no Shipwright implementation or other previously restricted work is authorized.

## 2026-12-14 — RFC-002 scene and room clock audit: first complete inventory

- Added [RFC-002_SCENE_AREA_CATALOG.md](RFC-002_SCENE_AREA_CATALOG.md), generated from the pinned retail `scene_table.h` and `entrance_table.h`, with all 101 scene-table entries (`0x00–0x64`), five known day/night/era variant families, room counts, and used entrance spawn slots. This gives 93 provisional scene-level buckets, not a final logical-area count. Debug-only entries `0x65–0x6D` are excluded.
- Found that scene ID alone is not always an area identity. `SCENE_GROTTOS` has 14 room assets and entrance spawn slots 0–13; `SCENE_LON_LON_BUILDINGS` and `SCENE_WINDMILL_AND_DAMPES_GRAVE` also have multiple room assets and spawn slots. The exact spawn-to-player-entry-to-room mapping and room connectivity are not extracted, so these remain instance-mapping cases rather than approved grouping.
- Pinned SoH source confirms room loading calls `Scene_ExecuteCommands` (`z_room.c:621`). The `Scene_CommandTimeSettings` handler (`z_scene.c:354–377`) can set `dayTime` and `timeIncrement`; a speed byte of `0xFF` sets the increment to zero in this revision. Alternate scene/room headers selected by `sceneLayer` also need coverage. No room/layer payload values or exact rates have been extracted, so no blanket frozen/advancing classification is claimed beyond owner-confirmed Kokiri Forest and Hyrule Field.
- Updated RFC-002 §4.2, CURRENT_TASK, OPEN_QUESTIONS, SESSION_STATE_MODEL, and this log. RFC-002 remains Needs review. The accepted D-063 occupied-area lifecycle must also protect an occupied area's shared time from later room-load commands. This is design/research/documentation only; no Shipwright source or runtime behavior was changed and no implementation work was authorized.

## 2026-12-14 — Correct the provisional scene-bucket arithmetic explanation

- The owner spotted that the 93-bucket result was correct but the explanation omitted the five replacement logical-area buckets.
- The five scene families contain 13 original IDs total: Market Entrance 3, Market Back Alley 2, Market Square 3, Temple of Time Exterior 3, and Castle Courtyard Guards 2. These 13 IDs become five area buckets.
- Correct arithmetic: `101 − 13 + 5 = 93`.
- Corrected the explanation in RFC-002, RFC-002_SCENE_AREA_CATALOG, CURRENT_TASK, and OPEN_QUESTIONS. No design policy or implementation scope changed.

## 2026-12-14 — Owner clarification: exhaustive effective room-clock audit

- The owner specified three required audit steps: (1) inspect all room headers because rooms can override scene-level settings; (2) inspect every reachable alternate header, not just default child-day; and (3) calculate and record the effective result rather than merely transcribing raw commands.
- Updated RFC-002_SCENE_AREA_CATALOG, RFC-002, OPEN_QUESTIONS, CURRENT_TASK, SESSION_STATE_MODEL, and this log with the explicit requirements.
- The required output for each reachable configuration includes raw time-command bytes, fixed-versus-inherited `dayTime`, effective `timeIncrement`, and effective frozen/advancing behavior after applying actual SoH header selection and command execution order, including normal night-rate behavior.
- This clarifies the research acceptance criteria; it does not claim the ROM data has been extracted or authorize implementation. RFC-002 remains Needs review and project work remains design-only.

## 2026-12-14 — Refine effective clock calculation from pinned runtime

- Further source inspection found that `envCtx.timeIncrement` is not sufficient to describe the active clock rate. In the pinned `Scene_CommandTimeSettings` handler (`z_scene.c:354–377`), `gTimeSpeed` is copied from `envCtx.timeIncrement` only when `sunsSongState == SUNSSONG_INACTIVE`.
- The pinned time-update path in `z_kankyo.c:915–955` advances `dayTime` using `gTimeSpeed`; it normally doubles advancement at night unless `gTimeSpeed >= 0x190`. Pause/message/transition conditions can suppress an update tick, which must be kept distinct from an area's configured frozen/advancing behavior.
- Updated the clock audit requirements to record `envCtx.timeIncrement` and active `gTimeSpeed` separately, account for the Sun's Song condition, and distinguish configured rate from per-frame tick suppression. This is pinned-source evidence; ROM command payload extraction is still outstanding. No implementation authorization changed.

## 2026-12-14 — Cross-platform clock-detection audit, Step 1 draft

- The owner agreed that the next clock-design checkpoint is a cross-platform compatibility audit and approved beginning with Step 1: a platform-neutral runtime detection contract. The planned next step is Step 2, auditing Anchor networking and iOS/iPadOS app suspension, resume, and reconnect. This records the work order, not a new gameplay decision.
- Reviewed the current platform target matrix: Windows x86_64; Linux x86_64 (CachyOS first); macOS Intel x86_64 and Apple Silicon arm64; iOS/iPadOS arm64 through HarkinianPad. Linux ARM is not established by the current project matrix and is not claimed as a required target.
- Rechecked HarkinianPad's active branch codemagic/anchor-ios-unsigned-ipa (e0d0b63e59340627034c7ae11ae8e840a30bed34) and its sources.lock.json, which pins PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030. Compared the relevant OTR command path with the owner-tested desktop Shipwright revision 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- Source correction: the active OTR runtime executes initial scene commands from OTRPlay_SpawnScene and room commands from OTRfunc_800973FC, both through OTRScene_ExecuteCommands in z_scene_otr.cpp. Alternate-header selection recursively uses the same interpreter, and Scene_CommandTimeSettings is its time-command handler. The apparent call in z_room.c is after an unconditional return to the OTR wrapper and is not the live room path.
- Step 1 draft requires an outer scene/room header observation boundary plus per-command observations, so a header with no time command is distinguishable from an explicit 0xFF speed command. It captures raw settings and effective before/after dayTime, envCtx.timeIncrement, active gTimeSpeed, Sun's Song state, scene/room/layer and selected alternate-header context. It keeps logical area mapping separate from clock behavior and prohibits last-room-loaded-wins.
- Added the proposal to RFC-002_SCENE_AREA_CATALOG.md, the checkpoint to CURRENT_TASK.md, the unresolved iOS lifecycle item to OPEN_QUESTIONS.md, and the portability gate to BUILD_MATRIX.md; updated the RFC-009 index in FEATURE_RFCS.md.
- **Status:** Step 1 is a source-backed design draft pending owner review. No Shipwright/HarkinianPad source, Anchor protocol, build, or runtime behavior was changed or tested.

## 2026-12-14 — RFC-002 Step 2: Anchor and iOS suspension/resume audit

- The owner accepted Step 1's cross-platform detector contract as the working design direction and proceeded to Step 2.
- Rechecked HarkinianPad active branch codemagic/anchor-ios-unsigned-ipa (e0d0b63e59340627034c7ae11ae8e840a30bed34) and pins: Shipwright ad4168a4e46be941e51965c6b9ad7ad891310030, libultraship 3aef4880ed40ad6f5a080c78b41da2c957cd3cfd. Compared six core Anchor/network files against owner-tested desktop Shipwright 477696e33992be6fd1ae50c1c72e47cd55c8d488; all six are byte-identical.
- Verified HarkinianPad's maintained SDL lifecycle path: background event saves window/config settings and pauses audio; foreground event reconciles SDL gamepads, resumes audio, and clears the background flag. WindowIsFrameReady pumps lifecycle events and sleeps briefly when not ready; the SoH iOS graph loop checks it before running a frame. This suppresses normal game-frame simulation while backgrounded.
- Reviewed the HarkinianPad evidence ledger: Simulator lifecycle cycles passed with same-process return and stable simulation/assets; physical M6b lifecycle/persistence/interruption gate remains open. No physical iOS Anchor multiplayer or reconnect result is recorded.
- Anchor receive path uses a network worker, enqueues JSON under a mutex, and applies packets through OnGameFrameUpdate. New connection triggers handshake plus team-state request. A foreground return with an existing TCP connection has no explicit resync. Client queues have no connection generation/sequence barrier and are not reset on disconnect; send return is ignored. OnConnected builds client state from live game state on the network worker, requiring thread-safety review.
- Relay main branch: idle HEARTBEAT every 30 seconds; five-minute inactive-room cleanup; same-client-ID/same-room reconnect can reattach to the existing in-memory client/team record; team event queue caps at 512 and drops oldest entries on overflow. Relay state is not durable across process restart.
- Recommended direction: no background game clock or wall-clock catch-up. On foreground, resync from a fresh area/world snapshot even if the socket survived; add session/connection generation plus sequence/revision watermarks so stale events can be discarded and gaps detected. Keep clock observation/interpretation in common Shipwright gameplay code.
- Added the complete source-backed Step 2 report to RFC-002_SCENE_AREA_CATALOG.md and updated CURRENT_TASK, OPEN_QUESTIONS, BUILD_MATRIX, and FEATURE_RFCS. No code, Anchor protocol, builds, or runtime behavior changed.
- Owner policy still needed: whether a suspended app/temporarily disconnected client counts as occupying its last known logical area under D-063. No wall-clock catch-up is permitted.


## 2026-12-14 — RFC-002 owner decision: suspended/disconnected area occupancy

- The owner accepted D-068: backgrounding or suspending the app does not release the participant's occupancy in their last known logical area while they remain in the session.
- Unexpected transport loss preserves the last known area occupancy during a reconnect grace period. Reconnection within the period resumes existing occupancy; expiry without reconnection releases it. If it was the last occupant, remove the active area clock under D-063.
- Explicitly leaving the area or session releases occupancy immediately.
- On return/reconnect, reconcile to the current shared state for the area. Do not add elapsed wall-clock time while suspended or disconnected; other active participants advance the area's clock through ordinary gameplay updates.
- The grace-period duration and exact expiry/reconnect race handling remain technical details. This resolves the owner policy, not the foreground snapshot/sequence barrier, which remains to be designed using D-039's all-participant reconciliation model.
- Updated DECISIONS, CURRENT_TASK, OPEN_QUESTIONS, RFC-002_SCENE_AREA_CATALOG, SESSION_STATE_MODEL, BUILD_MATRIX, and FEATURE_RFCS. Documentation only: no Shipwright source, Anchor protocol, HarkinianPad integration, builds, or runtime behavior changed; no implementation authorized.


## 2026-12-14 — RFC-002 Step 3: foreground resynchronization barrier proposal

- Reviewed D-034/D-039 and the existing session-state model. Clarified two distinct paths: (1) if the same live session remains, resync from its canonical live WorldState formed from all eligible D-039 contributions plus current occupied-area clocks; (2) if live session state is gone, create/recover through a new D-039 all-participant saved-WorldState merge and fresh conflict/acceptance flow. Neither path selects one participant's personal save or Anchor's cached team snapshot as authority.
- Drafted a protocol proposal in RFC-002_SCENE_AREA_CATALOG.md: session epoch, connection generation and resync ID; a session-wide sequence for accepted shared-state changes; atomic snapshot watermark/fence; ordered post-snapshot catch-up and completion marker; digest/compatibility checks; idempotent resolution of pending critical event IDs; stale transient packet discard; and fail-closed handling for gaps, buffer overflow, invalid snapshots, or missing live canonical state.
- Snapshot scope is canonical shared WorldState + current occupied D-063 area clocks + D-059 contribution/merge provenance. It excludes PlayerState and local U/T. Scene/room clock application occurs after the active room's TIME_SETTINGS command stream completes.
- The proposal distinguishes the session coordinator's serialization/publishing role from authority to choose any participant's complete save. Critical writes must still comply with D-034; Anchor remains a transport/cache layer and cannot reconstruct canonical state after its in-memory session is lost.
- Owner review remains required for the single sequence approach and snapshot publisher/fence. Open technical items include coordinator handoff, event-ID outcome durability, clock update cadence, snapshot limits, and D-068 grace-period details. No source, protocol, build, or runtime behavior changed or was authorized.


## 2026-12-14 — RFC-002 Step 3 owner acceptance: one session-wide sequence; project change-control rule

- The owner accepted one monotonically increasing session-wide sequence (`sessionSequence`) for ordering all accepted canonical shared-state changes within one live session epoch (D-069). It covers accepted WorldState mutations and approved active-area clock state updates; high-frequency transient presence/player-position telemetry is excluded.
- The sequence is ordering metadata, not authority. It does not alter D-039's all-participant merge rules or D-034's durable-write-before-broadcast requirement. It does not authorize implementation or Anchor protocol changes.
- The owner also directed that prior accepted decisions and design directions be treated as concrete constraints. If a decision proves infeasible, disproportionately difficult/risky, or an alternative offers materially lower complexity with essentially the same in-game result, stop and ask before switching. The request must explain the issue, evidence, alternative, player-visible differences, and trade-offs. Do not silently alter accepted decisions or repeatedly ask for approval to keep following them.
- Added this change-control rule to AI_HANDOFF.md and README.md, and updated DECISIONS, CURRENT_TASK, RFC-002_SCENE_AREA_CATALOG, OPEN_QUESTIONS, SESSION_STATE_MODEL, and this log. No source code, protocol, builds, or runtime behavior changed.


## 2026-12-14 — RFC-002 Step 3 refinement: canonical publisher, snapshot fence, coordinator handoff

- Rechecked the exact active source heads: Shipwright anchor-ios-networking ad4168a4e46be941e51965c6b9ad7ad891310030, owner-tested desktop task-004-split-save 477696e33992be6fd1ae50c1c72e47cd55c8d488, and Anchor relay main 55971905898c5716d9e14896034b02d676eeda36.
- Source finding: current Anchor client sends/receives on a network worker and applies incoming packets on the game thread. Its current REQUEST_TEAM_STATE path asks a live teammate or falls back to the relay's in-memory Team.state + queue; UPDATE_TEAM_STATE replaces that cache. The sender is not restricted to a canonical coordinator. Legacy UpdateTeamState serializes whole gSaveContext. The relay's 512-entry team queue drops oldest events on overflow; room/client/team data is in-memory and rooms expire after five minutes inactive.
- Refined the RFC with a role boundary: D-034's current event coordinator becomes the canonical snapshot publisher/sequencer, but it is distinct from Anchor room admin and does not make its local SaveContext authoritative. The canonical state is the accepted D-039 merged WorldState plus sequenced events.
- Snapshot creation is serialized through one game-thread writer. The relay first arms a per-recipient resync buffer before forwarding RESYNC_REQUEST; then it queues snapshot W, contiguous buffered events through K, RESYNC_COMPLETE(K), and later live events >K under one per-team lock. This removes the subscribe-after-snapshot race.
- Handoff uses a separate coordinatorTerm. A successor must match the relay's last accepted sequence/digest, catch up without gaps, and durably flush its canonical WorldState mirror before promotion. The relay enforces role/term/sequence/order but stores no durable campaign data or gameplay semantics.
- If no safe replica exists, the design fails closed rather than permitting split-brain or substituting a stale participant/relay snapshot. Recommended temporary behavior is to pause shared-state commits (including area clock changes) while allowing local movement/personal-only play; this player-facing behavior is explicitly left for owner review. Initial coordinator designation also remains open only if the D-034 startup role is not already explicit.
- Updated RFC-002_SCENE_AREA_CATALOG, CURRENT_TASK, OPEN_QUESTIONS, SESSION_STATE_MODEL, FEATURE_RFCS, and this log. No source, Anchor protocol, build, or runtime behavior changed; implementation remains unauthorized.


## 2026-12-14 — RFC-002 Step 3 owner approval: replicated backup and checkpoint fallback (D-070)

- The owner selected the primary + designated durable backup coordinator design as the main live-session protection, with verified-checkpoint recovery plus D-039 reconciliation as the fallback. The separate admin whole-save selection popup option was not selected.
- D-034 is amended for critical shared events: both the primary and designated backup must durably save the matching shared-state change/event identity before it is officially committed and broadcast. This is one backup acknowledgement, not a quorum of every participant; other participant mirrors remain asynchronous. D-034's other atomic-write, critical durability, and noncritical batching/flush requirements remain in force.
- If the backup becomes unavailable, try appointing another fully caught-up participant. If none qualifies, continue in clearly indicated degraded-durability mode using D-034's original primary-only durability rule. Absence of a backup alone does not freeze gameplay.
- If the primary fails, fence its old coordinator term and promote only a replica that proves the relay's last accepted sequence/digest, has no gap, and durably flushes before promotion.
- If no safe replica exists, recover from the best verifiable durable checkpoint, roll mutable state back where later changes cannot be verified, and merge additional valid monotonic progress through D-039 across eligible compatible participant saves. If no common checkpoint can be established, perform the full D-039 field-specific merge; use D-060 for remaining mutable conflicts. Never select one whole save or the newest/highest revision. Preserve PlayerState and local U/T and start a new session epoch.
- Updated D-034/D-070, RFC-002_SCENE_AREA_CATALOG, SESSION_STATE_MODEL, OPEN_QUESTIONS, CURRENT_TASK, FEATURE_RFCS, and this log. Design/documentation only; no Shipwright source, Anchor protocol, HarkinianPad integration, build, or runtime behavior changed. No implementation was authorized.


## 2026-12-14 — RFC-004 technical design started

- Began the technical design step after owner approval of D-070. Created [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md) as a focused Draft, separate from RFC-002's scene/area catalogue.
- Rechecked source identities: Shipwright anchor-ios-networking at ad4168a4e46be941e51965c6b9ad7ad891310030 and Anchor relay main at 55971905898c5716d9e14896034b02d676eeda36. Current relay state/queues are volatile and bounded; legacy Team.state is a whole-save cache. No current term/sequence/durable-replica acknowledgement protocol exists.
- Draft mechanics cover backup selection/eligibility, critical-event durable acknowledgement and idempotency, noncritical catch-up, replacement/degraded mode, coordinator failover, common checkpoint verification, and D-039/D-060 fallback. It preserves WorldState/PlayerState separation and D-034 full-snapshot plus .prev storage.
- Updated the RFC index, README task index, session model, open questions, current task checkpoint, and project context. Design/documentation only; no source, wire protocol, build, or runtime behavior changed and no implementation was authorized.


## 2026-12-14 — RFC-004 mixed WorldState/PlayerState transaction solved

- Resolved the open case where a critical event changes an initiating participant's PlayerState while another participant is primary coordinator. The technical design uses a durable, private local PREPARED transaction on the PlayerState owner, followed by a primary/backup shared-state commit certificate and idempotent local finalization.
- The origin never sends PlayerState data to the primary or backup. The origin's prepare receipt is required only for its own mixed transaction, not as a general mirror quorum; the origin's finalization acknowledgement is for retention/compaction only.
- Defined behavior for origin=primary, origin=backup, or a third participant; offline origins; crash before/after prepare; backup commit with lost acknowledgement; startup recovery; and unproven pending transactions. Pending PlayerState data is never merged as committed progress.
- This preserves D-034/D-070 without changing either decision. Updated RFC-004, SESSION_STATE_MODEL, OPEN_QUESTIONS and CURRENT_TASK. Design/documentation only; no source, Anchor protocol, build, or runtime behavior changed.


## 2026-12-14 — RFC-004 initial primary coordinator proposal

- Checked D-034, D-039, the session-start model, and RFC-004. D-034 names a current runtime coordinator but does not define who initially holds that role. D-039 defines the point at which the canonical live session exists: after the final all-participant merge, conflict handling, and acceptance.
- Added a technical proposal: the participant who initiates and successfully completes that final D-039 merge becomes initial primary for the resulting live epoch (coordinatorTerm 1, baseline sessionSequence 0). If they leave before establishment, abort startup and restart D-039 with a remaining participant. The Anchor admin remains a separate role with only D-060 conflict tie-break authority.
- Updated RFC-004, SESSION_STATE_MODEL, OPEN_QUESTIONS, CURRENT_TASK. No owner decisions were changed; the role assignment proposal awaits review. No source/protocol/build/runtime changes.


## 2026-12-14 — RFC-004 stable participant identity and backup selection

- Rechecked Shipwright anchor-ios-networking and Anchor relay source heads. RFC-001/D-036 already defines player.playerId as a random 128-bit identity, stable per save file and regenerated on supported save-copy. Current Anchor clientId is a console-variable-persisted 32-bit transport/reconnect ID; Handshake/PrepClientState does not send playerId, and relay state is in-memory.
- Reused A4's existing playerId as the opaque network participantId; no new persistent identity or roster join-order field is required. Scoped roster identity to campaignId + participantId + sessionEpoch. Duplicate simultaneous identity bindings are rejected; reconnect fences the old connection and advances connectionGeneration.
- Deterministic backup choice: sort eligible non-primary accepted roster participants by ascending raw 128-bit participantId. Retain a healthy active backup without preemption. On loss, revoke and advance backupAssignmentGeneration, continue degraded mode while the next candidate catches up, and install only after an exact watermark/digest match and durable readiness acknowledgement. Returning former backups resynchronize and cannot preempt.
- Updated RFC-004 §2/§4.2/§4.3, OPEN_QUESTIONS, SESSION_STATE_MODEL, CURRENT_TASK, and CONVERSATION_LOG. No owner decisions, save schema, source code, Anchor protocol, builds, or runtime behavior changed.


## 2026-12-14 — RFC-004 digest proposal and mandatory Claude review gate

- Proposed RFC 8785 JCS canonicalization of an explicit semantic WorldState projection followed by SHA-256 with a domain/version prefix. Documented exclusions for publication/transport metadata and all PlayerState/U/T, normalization of Skulltula lock status, integer/Unicode/duplicate-key constraints, and primitive conformance vectors.
- Full WorldState projection vectors remain open pending finalized RFC-001/RFC-002 area-clock and milestone schemas; SHA-256 provider selection awaits a shared-dependency audit. No implementation or crypto dependency selected.
- Added confirmed owner requirement D-071: run an independent Claude feasibility/realism assessment at a sensible design stopping point and present findings before any co-op implementation/protocol/build work. Claude cannot override owner decisions; owner explicitly authorizes any implementation after considering the review.
- Updated RFC-004, OPEN_QUESTIONS, SESSION_STATE_MODEL, CURRENT_TASK, CONVERSATION_LOG, FEATURE_RFCS, DECISIONS, and AI_HANDOFF.


## 2026-12-14 — RFC-004 event criticality classification

- Added proposed §5.4 transaction classes: P-critical local claims; W-critical shared claims/milestones; mixed-critical W+P events; W-batchable shared state; local/transient/unsynchronized events.
- Mapped D-031 A/B/C categories and D-018/D-028 Skulltula mode behavior; distinguished D-019/D-064 shared completion milestones from personal reward claims; retained D-034's key-spend/shared-door atomicity; proposed D-061 campaign age change as W-critical.
- Area-clock updates remain D-069 sequenced but are proposed W-batchable with the D-034 30-second/earlier-trigger durability bound. Pending batch state must be included through the prior sequence when a later critical event is committed.
- D-020 boss health/phase versus defeat durability remains an RFC-006 review boundary; raw U/T flags are never synchronized.
- Added corresponding failure tests and marked the high-level classification as a proposal; no owner decisions, schema, source code, protocol, build, or runtime behavior changed.


## 2026-12-14 — RFC-004 acknowledgement and role-liveness timeouts

- Re-audited pinned Shipwright/Anchor source. Current 30-second HEARTBEAT is outbound-only and has no application/game-thread PONG. Shipwright's SDLNet_TCP_Send return is ignored; the relay has a 10-second write deadline, 256-entry send queue, and separate five-minute room inactivity cleanup.
- Proposed RFC-004 §5.5 defaults: critical remote durability acknowledgement soft/retry/hard deadlines 5/10/15 seconds, replay/query same event identity; relay game-thread PING every 10 seconds and role unavailable after three missed PONGs/30 seconds; TCP failure immediate. D-034's 30-second noncritical durability bound and D-068 occupancy grace are separate.
- Initial origin-prepare timeout wording was corrected in the following checkpoint: lost delivery/receipt is unknown and retains the origin's local PREPARED record; it does not auto-abort. Backup ACK timeout => revoke assignment generation and use D-034 primary-only degraded mode only when origin prepare + primary durable write exist; late old-generation acknowledgements rejected. PONG proves game-thread liveness only, never durable storage.
- Added timeout/failure tests and platform tuning caveats. No owner decisions, source code, protocol, builds, or runtime behavior changed.

- Clarified timeout semantics: a lost receipt for an origin PREPARED notice does not prove the primary failed to receive it. The origin retains its private pending record and resolves by eventId; no automatic abort/clear occurs from a lost reply. Reordered §5.4/§5.5 for correct numbering.


## 2026-12-14 — RFC-004 bounded tail and outcome retention

- Proposed per-team volatile tail bounds: 512 events, 4 MiB encoded bytes, 120 seconds; contiguous floor/last sequence+digest metadata; whole-prefix eviction only; explicit gap and fresh-snapshot restart; no same-epoch promotion if the candidate's missing range is below the tail floor.
- Resync overflow/age/aggregate memory exhaustion aborts the affected transfer, never permits partial catch-up or silent event skipping. Relay restart clears the volatile tail and forces the existing D-039 recovery path when no safe replica can prove state.
- Proposed exact outcome retention while in-flight and until origin receipt/finalization, max one unresolved critical shared outcome per participant, W-only EVENT_OUTCOME_RECEIVED, mixed finalization ACK, and a recent 256 outcome/120-second cache. Stale accepted sequences cannot reapply after compaction.
- Added failure tests for count/byte/age limits, oversized events, resync overflow, tail floor/promotion gaps, relay restart, per-origin outcome pinning, and stale replay.
- Max session roster and hard global memory cap remain linked; four-player test requirement is not assumed to be the maximum. No owner decisions, source code, protocol, builds, or runtime behavior changed.

- Updated OPEN_QUESTIONS/SESSION_STATE_MODEL to reflect that tail and outcome retention now have provisional caps; remaining open work is empirical tuning, snapshot transfer bounds, and a roster-aware aggregate memory budget.


## 2026-12-14 — RFC-004 snapshot transfer and concurrent resync bounds

- Added §8.5 proposal: 4 MiB canonical WorldState snapshot cap, 64 KiB raw chunks, four-chunk sliding window, two concurrent transfers/team, one inbound transfer/participant, 30-second no-progress/120-second absolute deadline, no v1 compression.
- Added transfer envelope/transferId and exact payload digest, chunk offset/index/length/hash validation, idempotent chunk ACK/retry, and separate SNAPSHOT_RECEIVED / RESYNC_APPLIED / durable BACKUP_READY semantics.
- Snapshot and contiguous post-W tail are staged; recipient atomically applies only after complete digest/sequence/completion verification, preserving PlayerState/U/T. Overflow or term/generation/disconnect/deadline aborts and cleans staging; retry starts a fresh transfer.
- Relay uses only a four-chunk in-flight window and shared tail references, 512 KiB max chunk payload in flight/team. Two slots/team; third request receives bounded RESYNC_BUSY/backoff; backup replacement prioritized.
- Source audit found Shipwright Network::SendDataToRemote() calls SDLNet_TCP_Send once and ignores returned count. Reliable chunking requires a send-all/partial-write-safe transport prerequisite, to be implemented/tested later under explicit authorization.
- Added 8 transfer failure/overload tests. No source changes, protocol implementation, builds, or runtime behavior changed.


## 2026-12-14 — RFC-004 degraded-durability and recovery UX

- Added RFC-004 §7.4 as a draft player-facing model with separate durability, session-recovery, and per-action save-outcome states. Defined copy for Protected, Reduced protection, Restoring protection, Switching coordinator, Recovering shared world, Review recovered progress, and unresolved/failed critical actions.
- Clarified the key transition: backup loss alone does not pause ordinary gameplay; D-034 primary-only durable-before-broadcast operation continues visibly degraded if no replacement is ready. Replacement restores Protected only after exact-current BACKUP_READY durable write/read-back verification.
- Primary loss fences the old term and gates shared progression during promotion. Safe promotion alone is insufficient to restore Protected without another durable backup. No-safe-replica recovery gates gameplay and follows verified checkpoint/D-039/D-060, then the existing D-023 per-participant review; no whole-save selector or admin authority is added.
- Added required UX/failure tests 45–53 and updated OPEN_QUESTIONS, SESSION_STATE_MODEL, FEATURE_RFCS, and CURRENT_TASK. No D-decision, source, protocol, build, or runtime changes.
- **Next checkpoint:** prepare the independent Claude feasibility/realism review packet required by D-071 and stop for that assessment before implementation.


## D-071 source-pin correction — 2026-12-14

The malformed 41-character Shipwright reference in earlier planning notes was a transcription error. HarkinianPad's actual `sources.lock.json` at `e0d0b63e59340627034c7ae11ae8e840a30bed34` pins the valid commit `ad4168a4e46be941e51965c6b9ad7ad891310030`, which resolves on GitHub. The Torch pin is also valid. Current references were corrected in RFC-002 and RFC-004; the Claude packet carries a labelled post-review erratum.

## 2026-12-15 — Claude R2 review considered; D-072 applied

- Added D-072 to record the owner's dispositions of Claude's second independent feasibility review. The review remains advisory and does not override the established owner requirements.
- Reconciled RFC-004 with duplicate-claim set union, A9 primary-candidate and generic critical-outcome metadata, cross-session D-039 evidence carry-over, explicit `ABANDONED_UNPROVEN` tombstones, primary roll-forward after in-flight backup loss, exact H+1 backup promotion, epoch-local sequence ordering, semantic checkpoint identity, `world.claims` digest coverage, and strict relay-cache-loss recovery.
- Updated A9's owner-approved schema direction, RFC-002 cache-loss alignment, the session model, current-task handoff, open questions, and RFC index.
- Scope remains planning-only. The host-only simulator is the next candidate task but is not authorized or implemented. No game, relay, save-writer, platform, wire-protocol, build, or runtime work was performed.


## 2026-12-15 — Claude D-071 Round 3 considered; D-073 paper reconciliation

- Received [Claude feasibility review Round 3](CLAUDE_FEASIBILITY_REVIEW_REPORT_R3.md), added at commit 9b7d42043c75bc595b70259b24cd5b78d7974072. It reviewed the D-072 planning branch and rechecked source branch heads without rereading source code.
- Owner dispositions are recorded in D-073: allow exact-event promotion evidence from a role-revoked backup; retain fence-before-primary-finalize ordering; treat a restarted former-primary candidate as evidence only; bound tombstones through per-origin monotonic event sequences, contiguous terminal watermarks, a provisional 256-record out-of-order cap, and backpressure rather than deletion; use fixed prepared-time capped rupee credits; and retain D-060 mutable-field tie-breaking across epochs.
- Updated RFC-004 §10/§13 and A9 §2.3/§2.4/§6 with the new invariants, schema direction, and simulator scenarios. Updated the current task, handoff, roadmap, project context, README, and RFC index.
- The owner approved the RFC-004 host-only simulator plan as the next task. This commit is documentation-only: no simulator was built or run and no Shipwright, Anchor, HarkinianPad, save writer, gameplay hook, wire protocol, build, or runtime work occurred.


## 2026-12-20 — D-076: C5 accepted with limitations; C6 deferred; pivot to Enemy AI

- The owner chose to stop expanding the TASK-004 test campaign and close C5 at Shipwright task-004-split-save SHA ba543490519985e9929ac0e6e6f8bb104ea96de8.
- The closeout packet records current-tip 5/5 host tests, 29/29 targeted syntax compilation, full Linux build/link, M2/M3b runtime checks, independent legacy-slot loads, partial-save/sibling isolation, new-slot persistence, and legacy copy/source/destination-sidecar verification.
- Explicit limitations: iOS/iPadOS target/device validation and in-game legacy-to-split migration are deferred; the in-game legacy erase action was not run; no hardware/power-loss durability certification is claimed.
- C6 is deferred—not canceled—until after core multiplayer and Enemy AI feature milestones are built. Normal split-format runtime writes remain disabled and migration stays default-OFF.
- Created TASK-005_SHARED_ENEMY_AI.md as the next task handoff. Its first step is a source audit and a focused two-client ordinary-enemy vertical-slice design. No Enemy AI source implementation was started by this planning update.

## 2026-12-20 — D-077: TASK-005 Enemy AI development workflow approved

- The owner approved beginning TASK-005 planning and the read-only source audit.
- The agreed workflow is: ChatGPT implements in small increments; Claude independently reviews a frozen exact revision; ChatGPT verifies Claude's findings against source and evidence, classifies them, and implements justified in-scope fixes; formal builds and bounded runtime tests follow on an exact SHA.
- Added TASK-005_EXECUTION_PLAN.md with source baseline observations, implementation/review loop, build and runtime stages, first-slice acceptance matrix, and major approval gates.
- Current source refs were rechecked: accepted C5 Shipwright branch ba543490519985e9929ac0e6e6f8bb104ea96de8; Shipwright anchor-ios-networking ad4168a4e46be941e51965c6b9ad7ad891310030; HarkinianPad active build branch e0d0b63e59340627034c7ae11ae8e840a30bed34 (its lock pins Shipwright ad4168a..., libultraship 3aef..., Torch 2ab12...); Anchor main 55971905898c5716d9e14896034b02d676eeda36.
- No Enemy AI source edits, branch creation, build, protocol change, or runtime test occurred. The current authorization is planning and read-only source audit; implementation requires review of the audit/design and an exact bounded scope.