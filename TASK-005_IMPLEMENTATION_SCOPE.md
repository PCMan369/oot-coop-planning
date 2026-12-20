# TASK-005 — Phase B bounded implementation scope

**Status:** Initial implementation committed; frozen for independent Claude review. No build or runtime test has been run.  
**Date:** 2026-12-20  
**Design authority:** G1 approved by the owner on 2026-12-20.  
**Source base:** `ba543490519985e9929ac0e6e6f8bb104ea96de8`  
**Implementation branch:** `task-005-shared-enemy-ai`

## 1. In-game result

The first slice is one shared **red Tektite** in Death Mountain Trail (scene 96).

- Both players see one enemy moving and reacting as the same encounter.
- Either player can hit it. An accepted hit changes its health once, and both players see the same reaction/state.
- When it is defeated, both clients agree it is gone. The encounter cannot be undone by a late or returning client.
- A player who joins after the encounter starts receives the current enemy state rather than a fresh duplicate.
- If Player B leaves and returns while Player A remains in the area, B sees the same live or defeated enemy state.
- Single-player behavior remains unchanged when Anchor co-op is inactive.

The exact test room and static actor-list index will be recorded from the in-game debug actor listing before runtime testing. They will not be guessed from the scene number.

## 2. Approved architecture boundary

- One generic enemy-sync manager and one shared packet/state path.
- One common identity/lifecycle registry using ObjectExtension metadata; do not change the raw `Actor` structure layout.
- One narrow red-Tektite adapter for the actor-specific state needed to mirror its movement, action, hit reaction, and death.
- The area authority is the only client that advances authoritative Tektite AI and accepts damage outcomes. Other clients mirror its state.
- The initial two-client proof keeps the selected authority connected while the other player joins, leaves, and re-enters. Seamless authority handoff is not part of this slice; if the authority leaves, continuity is not guaranteed.
- Actor/game state changes and packet handlers run on the game thread. Do not read or mutate live Actor state from the network thread.

## 3. Message contract

Use the four approved message types:

1. `ENEMY_STATE_REQUEST` — a joining client asks for the current state of the area.
2. `ENEMY_STATE_SNAPSHOT` — the current area authority replies directly with live enemy records, defeated-instance tombstones, the area/session identity, and the sequence high-water mark.
3. `ENEMY_DAMAGE_REQUEST` — a client reports a locally detected hit for validation/application by the area authority. Each request has a unique request ID.
4. `ENEMY_STATE_UPDATE` — the authority publishes sequenced changes, including accepted damage, Tektite state/transform updates, spawn/removal, and defeat.

Every message is bound to the exact team, session/area, and enemy identity. The authority rejects duplicate request IDs, stale sequence numbers, wrong-area requests, and requests for an already-defeated instance. Transform updates are throttled; do not add unconditional full per-frame replication. A snapshot is sent by the live area authority; do not reuse `UPDATE_TEAM_STATE` or rely on durable relay storage.

## 4. Enemy identity and limits

- First support is for statically placed red Tektites in the selected scene/room.
- Static identity includes the session/area key, actor-list index, actor ID, and actor params.
- Dynamic/child-spawned enemies and blue Tektites are excluded from the first slice.
- Keep defeated instances as session-only tombstones while the shared area encounter remains active. No SaveContext writes or persistent enemy world state.

## 5. Expected implementation files

Keep the diff to the smallest practical set, expected to be:

- `soh/soh/Network/Anchor/Anchor.h`
- `soh/soh/Network/Anchor/Anchor.cpp`
- `soh/soh/Network/Anchor/HookHandlers.cpp`
- A single `EnemySyncManager` header/source pair under `soh/soh/Network/Anchor/`
- One focused packet implementation under `soh/soh/Network/Anchor/Packets/` (or split only if it materially improves clarity)
- `soh/src/overlays/actors/ovl_En_Tite/z_en_tite.c` and `.h` for the narrow adapter
- Focused tests for pure identity, sequence, duplicate-request, tombstone, and stale-area logic, using the existing test setup where practical.

Avoid changing `z64actor.h`, creating a new test framework, or adding a broad generic actor framework. The existing client-version check should be moved off the network-thread map-read path only if needed to safely process the new messages; do not turn this slice into a broad Anchor thread-safety rewrite.

## 6. Acceptance evidence for this slice

Use EAI-01 through EAI-08 from the Phase A audit:

- EAI-01: ordinary single-player Tektite behavior is unchanged.
- EAI-02: two clients in the same exact area see one logical instance.
- EAI-03: one hit produces one consistent health/reaction update.
- EAI-04: duplicate/retried/near-simultaneous hit requests do not double-apply.
- EAI-05: defeat and despawn are shared; local effects/drops remain local and do not merge player inventory.
- EAI-06: a late entrant receives current live/defeated state without a duplicate.
- EAI-07: B leaves/re-enters while authority A stays; no duplicate or resurrection.
- EAI-08: transition/unload does not apply old state to a later actor or leave stale actor references.

Host-test the state/identity logic where possible. Formal full build and two-client runtime tests remain behind G4/G5 and are not authorized by G2 alone.

## 7. Explicit exclusions and stop conditions

Out of scope: other enemy types, blue Tektites, bosses/minibosses, seamless authority failover, shared loot/inventory/rewards, persistent enemy saves, SaveContext/split-save changes, C6, mobile qualification, four-player testing, broad Anchor/relay redesign, and PR/merge.

Stop and return to the owner if correct Tektite mirroring requires a broad actor-engine rewrite, a change to the approved authority/message contract, durable save writes, or a larger network-thread redesign.

## 8. Phase B implementation status

The owner authorized Phase B under D-079. The initial source slice is committed on `task-005-shared-enemy-ai` and frozen at `92b234e3f279222ffb01139818a9676795af7402` for independent review. See [TASK-005_CLAUDE_REVIEW.md](TASK-005_CLAUDE_REVIEW.md). The follower-side enemy attack collision and authority target-selection behavior are explicit review questions. No build, host test, game launch, or two-client runtime test has been run. Formal build/runtime testing, PR, and merge remain gated.
