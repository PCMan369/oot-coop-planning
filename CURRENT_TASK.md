# Current Task — Cross-Account Work Checkpoint

This is the live task and handoff source. Follow its sequence; do not rely on chat history.

## Active task

- **Task ID:** TASK-002R
- **Title:** RFC-001 review corrections and focused source audits
- **Status:** AWAITING OWNER REVIEW — corrections and AUD-SW/BIT/CL done (2026-11-29 04:15 UTC); no further work until the owner responds
- **Task type:** RFC correction + read-only source investigation; no game-code implementation
- **Prior task:** TASK-002 — COMPLETE at `404ec8959d5791445027a47478143655e6f2e424`. Do not reopen it.
- **Current RFC:** [RFC-001_SAVE_SCHEMA.md](RFC-001_SAVE_SCHEMA.md), status **Needs review**; not owner-approved.

## Fixed source references

- **Shipwright:** https://github.com/PCMan369/Shipwright · branch `anchor-ios-networking` · commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only). Verify this exact pin before source reads; do not substitute another branch or revision.
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning · `main`
- Other source repositories (libultraship, HarkinianPad, Anchor): read-only and only consult if directly needed.

## Required sequence

### 1. Make five targeted corrections to RFC-001

1. **Unresolved claim-list locations:** Remove the blanket rule that unresolved entries stay on the W-consumed side. Any location whose reward/ownership is not verified remains U/unsynchronized and is excluded from the active W/P claim table until classified. Do not silently convert an unknown reward into a globally consumed pickup.
2. **Small-key spending:** A key spend changes personal PlayerState (key count) and shared WorldState (door state). Persist both changes in the same atomic save write. A door/switch-only event may be world-only only when it has no personal-state effect.
3. **Legacy Skulltula seeding:** For a legacy save founding a **shared-mode** campaign, initialize `world.gsConsumed` from the founder's existing `gsFlags`, while retaining the founder's personal token count/claims in PlayerState. For **individual** mode, leave `world.gsConsumed` empty. Follow D-029.
4. **Unsupported versions vs recovery:** An unknown/mismatched schema or mask version must not trigger automatic fallback to `.prev`; preserve the unsupported file and require a compatible build or explicit recovery choice. Use `.prev` fallback only when the current file is demonstrably corrupt/truncated, not merely newer or unsupported.
5. **Stats/section duplication:** Clarify the logical ownership and physical SaveManager layout without representing the same section twice. Keep `ship.stats` and local file metadata player-local. Keep separate SaveManager sections (including `sohStats`, trackers and `speedrun`, plus `randomizer` where applicable) as sibling sections, unchanged and not nested again under `player.stats`. Preserve the existing no-randomizer-splitting rule.

Keep the edits targeted; do not redesign the RFC or weaken the W allow-list/U-by-default rule.

### 2. Finish the three focused audits, in this order

- **AUD-SW (R4):** Trace `sceneFlags[].swch` and `.clear` consumers bit-by-bit. Separate stable shared mechanism/progression state from transient state. Keep any unverified bit U; cite exact source paths and line/function evidence. Recheck the listed Water Temple, Forest Temple and collapse-timer cases.
- **AUD-BIT (R1, R3, R9):** Trace relevant unnamed `eventChkInf`, `itemGetInf`, `infTable`, `sceneFlags.unk` and `cutsceneIndex` consumers as practical; distinguish blue-warp/dungeon completion from personal reward claims; locate the fourth-heart-piece rollover path and classify planted-bean scene state. Do not force a classification when evidence is insufficient.
- **AUD-CL (R2, R6, R7):** Verify `Location` constructor argument meanings in `location_list.cpp`; classify Frog-song/minigame rewards by actual reward; inspect whether personal chest-claim flags affect actor/display logic. Produce a source-backed proposed claim table with unresolved entries clearly marked U. Runtime testing can remain a later test requirement.

Record findings in the relevant RFC sections/tables; do not create a separate report unless genuinely necessary. Do not modify Shipwright or any other source repository.

### 3. Stop for owner review

After the five corrections and all three audits:
- Update this file with a concise checkpoint and exact remaining owner decisions.
- Keep RFC-001 and `FEATURE_RFCS.md` at **Needs review**.
- Hand back the proposed individual-claim categories for owner review and the checkpoint policy questions in `OPEN_QUESTIONS.md` → Durability #1–#4.
- Do **not** approve RFC-001, start TASK-003, create `tools/`, or change source code. Wait for explicit owner review/approval.

## Checkpoint — 2026-11-29 04:15 UTC (TASK-002R complete, awaiting owner)

- **Done:** five RFC corrections (commit `820b3e5`); AUD-SW, AUD-BIT, AUD-CL recorded in RFC §1.3–§1.5 with source paths and lines. Shipwright untouched, pin verified `ad4168a4e46be941e51965c6b9ad7ad891310030`. RFC-001 and `FEATURE_RFCS.md` stay **Needs review**; not approved; TASK-003 not started; no `tools/`.
- **Headline results:** (1) per-bit `swch`/`clear` tracing is impossible from the pinned source (flag ids are ROM-side actor params), so both stay U; persisted vs temp split and exceptions verified. (2) The `USED_*_BLUE_WARP` bit is both reward gate and completion flag; hooks exist to separate them. (3) `randomizerInf` is written by vanilla play (Audit §2.1 was incomplete). (4) Catalogue flags are real `(scene, flag)` pairs for ~380 entries; 140 entries carry randomizer-only flags; songs are not in it. (5) Heart-piece rollover is at text-box close.
- **Owner decisions needed (concise):**
  1. R4: keep `swch`/`clear` U until a runtime flag-logging observation task (recommended), or accept word-level W with an exception register.
  2. Approve, edit or reject the RFC §1.4 individual-claim categories (A/B/C/U), including frog rupee vs heart-piece split, Great Fairy rewards in A, and trade/shop/scrub/chest-game items left U.
  3. Confirm that `infTable[26]` dungeon-entrance discovery counts as shared (R5).
  4. Bottle Adventure restoration: disable in co-op or treat affected scenes as U.
  5. Checkpoint policy (OPEN_QUESTIONS Durability #1–#4). Proposal: a *committed* event is one whose two-section atomic write was re-parsed and renamed on the authoritative device (#1); claim events (key, pickup, reward, song, heart piece, equipment) write durably **before** broadcast, door/switch-only events may batch (#2); loss window 0 for claims and about 30 s or the next scene exit/explicit save for world-only events, a number the owner must choose (#3); full snapshot plus `.prev` per write, no journal in v1 (#4). Note: vanilla saves only on explicit player saves (Audit §6), so event-triggered writes are new behaviour.
- **Next action for a new session:** wait for the owner's answers; then apply them to RFC §1.3/§1.4/§5 and, only on explicit instruction, mark RFC-001 approved or start TASK-003.

## Allowed changes and hard limits

- Planning repo only: `CURRENT_TASK.md`, `RFC-001_SAVE_SCHEMA.md`, and a short dated `CONVERSATION_LOG.md` checkpoint if needed. Do not edit other planning files unless required to keep task status accurate.
- Shipwright source is strictly read-only at the pinned commit above. Other source repositories are read-only.
- No code implementation, builds, save-file edits, real-save requests, protocol changes, source pin changes, or custom test tooling.
- No re-auditing completed TASK-001/TASK-002 work except where directly needed to answer one of the named audit items.
- Preserve all files and existing history. Keep diffs small and checkpoint before usage limits.

## Completion checklist

- [ ] Five RFC corrections made and checked for internal consistency.
- [ ] AUD-SW complete or each unresolved bit explicitly retained as U with reason.
- [ ] AUD-BIT complete or each unresolved item explicitly retained as U with reason.
- [ ] AUD-CL complete or each unresolved item explicitly retained as U with reason.
- [ ] Evidence paths/line references recorded; no source files changed.
- [ ] Owner-review handoff prepared; RFC remains **Needs review**; TASK-003 not started.

## Handoff rule

Before stopping, record what changed, evidence/source pin, completed and incomplete audit items, exact next action, and whether any source files changed. If the work cannot be finished, mark **PAUSED — HANDOFF READY** and leave the next exact action.