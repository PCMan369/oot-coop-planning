# Project Context — Read First

## Goal

Plan and build shared-world, individual-progression co-op for Ocarina of Time using Ship of Harkinian (SoH), Anchor, and the existing iOS/iPadOS port (HarkinianPad).

## Confirmed design rules

- Each participant's persistent save data keeps two independently serializable components: shared WorldState and personal PlayerState. Their physical storage as separate files versus separate sections/records is still open.
- At the beginning of each multiplayer session, an authorized session admin/host selects one participant's saved WorldState as the starting world.
- The selected world component seeds the shared session and is synchronized to participants' saved WorldState components. Each participant's own PlayerState is preserved and never replaced by the selected source's player state.
- A joining participant should see a short summary of meaningful campaign-world changes and confirm before their WorldState is replaced. If a reliable summary is too difficult initially, a simple confirmation prompt is acceptable. Declining leaves local data untouched; accepting imports only WorldState after preserving a recoverable backup.
- If a player misses a session, they receive the latest shared WorldState when they return, but their own personal inventory/progression remains theirs.
- The campaign has one shared day/night clock and one shared current age/time-travel progression. Players do not independently remain child/adult in the same campaign.
- Scarecrow songs are personal. Epona's availability/unlock is shared, but each participant has their own riding instance/state.
- Dungeon room/floor exploration discoveries are shared. Map and compass ownership is personal.
- Dungeon maps, compasses, and boss keys are personal. Small-key pickup locations are globally one-time: the first player to claim a key receives it personally; the location is empty for everyone else. Small keys remain with their owner, while the corresponding unlocked door becomes shared.
- Gold Skulltula collection is a campaign-level group choice, defaulting to individual mode. The mode can change only before the first claim, then locks; shared mode seeds consumed locations from the founding save's existing `gsFlags` (D-027–D-029). Token counts remain personal.
- Shared story/dungeon milestones are recorded once in WorldState, while individually claimable rewards are stored per player. For example, one player can complete a dungeon and defeat its boss; other players can later visit the completed dungeon and claim their own Spiritual Stone copy without replaying the boss.
- Bosses are one shared encounter with shared health, phases, and defeat state; eligible participants receive individual personal rewards.
- The first complete target is reliable vanilla OoT co-op. Randomizer support is deferred until vanilla co-op works reliably.
- Keep campaign settings small and understandable. The Skulltula collection mode is an explicitly approved campaign-level option. Core requirements such as WorldState/PlayerState separation, unique small-key claims, compatible versions, and durability are not optional settings.
- All players must run the same multiplayer/gameplay version. A client with a mismatched version should be prevented from joining or loading the campaign.
- Supported targets: iOS/iPadOS, macOS Intel and Apple Silicon, Windows, and Linux generally (CachyOS is a priority local test). Consoles are out of scope for now.
- No paid services, subscriptions, paid runners, or required paid hosting. Do not require GitHub ARM64 runners; previous attempts to start those jobs failed for the owner.
- Desktop family members should be able to build their own copy from source using a guided, preferably one-click workflow. Do not assume the owner will distribute prebuilt desktop executables. Mobile may be handled differently.

## Working architecture idea

Persist WorldState and PlayerState as separate components for every participant. At session start, the authorized person chooses one participant's compatible world snapshot. Only that selected WorldState is propagated to the group; every recipient's PlayerState remains unchanged. During play, one canonical session world is updated by accepted shared events and checkpointed to participant world copies. On reconnect, restore the latest canonical world layer alongside the returning player's own personal layer.

WorldState includes shared clock/day-night, shared age/time-travel progression, exploration discoveries, story/dungeon milestones, door/mechanism state, globally consumed pickup locations, shared boss state, Epona unlock, and campaign rules. PlayerState includes personal inventory/progression, maps/compasses/boss keys/small keys, scarecrow songs, individual Skulltula counts/claims, personal Epona riding state, and individual reward claims. These are working ownership categories, not a substitute for the remaining field-by-field source audit.

Before applying a selected snapshot, show the joining participant a short difference summary and ask for confirmation; a basic confirmation prompt is an acceptable fallback. Preserve a rollback copy before replacing any participant's WorldState. Accepting imports only WorldState. Declining leaves local data untouched.

The campaign's Gold Skulltula mode defaults to individual and is chosen by the group before the first claim; the first claim locks it (D-027–D-028). In shared pickup mode, the first claim consumes the location globally; when a legacy save founds a shared-mode campaign, its `gsFlags` seed the consumed set (D-029). In individual mode, each participant may claim a location once. Token counts are personal.

## Existing code reality

- Anchor already has room/team concepts, player-position packets, team save snapshots, event queues, item/flag packets, and room settings.
- The current Anchor save-sync path serializes a SaveContext and selectively merges fields. It does not yet provide the clean persisted WorldState / PlayerState split described above.
- Anchor room/server state is temporary session infrastructure, not the campaign's permanent home. Per D-011, already checkpointed WorldState and each participant's PlayerState must survive room closure and server restarts; no permanent server-side database is required. Uncheckpointed events still need a defined crash-safe checkpoint/acknowledgment policy. The server removes inactive rooms after five minutes and its 512-entry team event queue can discard older events.
- Current dungeon-item synchronization sends dungeon item and key counts. It does not yet implement the agreed unique pickup-location ledger with personal key ownership.
- Current actor hooks synchronize selected mechanisms/doors and remote player avatars. Do not assume generic ordinary-enemy or boss state synchronization already exists.
- Current room settings include a broad syncItemsAndFlags option. The desired settings model should remain small and include the approved campaign-level Skulltula mode.

## Repository map at the time of the initial audit (2026-11-27)

- PCMan369/Shipwright: user's Shipwright fork. Default develop was at a353b6e7. Its anchor-ios-networking branch was at ad4168a4 (113 commits ahead, 0 behind develop); this is the source pin used by the current Anchor-enabled HarkinianPad branch and is the preferred common baseline pending desktop validation.
- PCMan369/harkinianpad: iOS/iPadOS app wrapper and build scripts. Default main still pins the older chrissotraidis/Shipwright@2c8d4fb source line. Branch codemagic/anchor-ios-symbol-check pins PCMan369/Shipwright@ad4168a4 and chrissotraidis/libultraship@3aef4880; it builds an unsigned .app and checks symbols but does not package an IPA. The owner confirms that codemagic/anchor-ios-unsigned-ipa is the active branch used for iOS app builds. Its codemagic.yaml contains the unsigned-IPA packaging workflow as well as the separate symbol-check workflow; choose the workflow named harkinianpad-anchor-ios-unsigned-ipa for an IPA. Do not treat the symbol-check workflow as the user's active IPA build path.
- garrettjoecox/anchor: existing Go relay at 55971905898c5716d9e14896034b02d676eeda36. Room/team state and the bounded event queue are in RAM; inactive rooms are deleted after five minutes. Keep this as temporary relay infrastructure—do not add a permanent database just to preserve campaign progress.
- PCMan369/Shipwright is a fork of chrissotraidis/Shipwright, which is itself a fork of HarbourMasters/Shipwright. Track the actual locked source pins; do not assume the default branch and the iOS work branch are interchangeable.
- chrissotraidis/libultraship is a maintained fork of Kenix3/libultraship; pinned commit 3aef4880 carries UIKit/SDL2 scene, window ownership, and orientation patches needed by the iOS app.
- PCMan369/oot-coop-planning is the durable source of truth for decisions, technical proposals, RFCs, build history, troubleshooting, tests, and AI handoffs.

Always re-check branch heads and sources.lock.json before basing a code change on these snapshots. Branches and commits will move.

## Project continuity workflow

- Start every AI work session by reading CURRENT_TASK.md, then follow AI_HANDOFF.md. The task tracker is the cross-account source of truth; private chat history is not shared.
- Read this file, DECISIONS.md, SESSION_STATE_MODEL.md, and OPEN_QUESTIONS.md before proposing architecture or changing code.
- Treat only entries marked Confirmed in DECISIONS.md as owner requirements. Keep proposals separate in OPEN_QUESTIONS.md or FEATURE_RFCS.md until the owner approves them.
- When the owner clarifies or decides something, update DECISIONS.md, append to CONVERSATION_LOG.md, and update affected design/test/build docs in the same work session.
- For an active task, keep CURRENT_TASK.md and its linked report updated at meaningful checkpoints. Before an AI account stops, mark the task PAUSED — HANDOFF READY and record the exact next action. A new account must read the checkpoint and continue rather than restart.
- For a proposed substantial feature, create/update an RFC before implementation.
- For every build, record source identity, target, toolchain, result, and test status in BUILD_HISTORY.md.
- Record repeatable build/setup failures and verified workarounds in TROUBLESHOOTING.md; distinguish user-reported symptoms from reproduced findings.
- Keep repository pins, branch names, and build claims evidence-based; re-check live GitHub state.
- Do not silently change or overwrite source pins, local work, saves, or generated artifacts.
- Keep all clients version-compatible at playtime. Record protocol and save-schema versions explicitly once implementation begins.
- No paid infrastructure. Do not introduce a paid CI runner, cloud database, relay, or build service as a hidden dependency.
