# Current Task — Cross-Account Work Checkpoint

This file is the live status board for the active AI-assisted task and the durable handoff point between Claude accounts. Update it at meaningful checkpoints; do not rely on chat history.

## Active task

- **Task ID:** TASK-002
- **Title:** WorldState / PlayerState schema and ownership-mask RFC (RFC-001)
- **Status:** COMPLETE (2026-11-28; source pin `ad4168a4e46be941e51965c6b9ad7ad891310030`; no source changes)
- **Task type:** Design/RFC only — no implementation
- **Last checkpoint:** 2026-11-28 03:50 UTC — final review; [RFC-001_SAVE_SCHEMA.md](RFC-001_SAVE_SCHEMA.md)
- **Prior task:** TASK-001 (save audit) — COMPLETE, final commit `b7a5291`; report [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) is now read-only evidence. Its checkpoint history is in git.

## Fixed source references

- **Shipwright:** https://github.com/PCMan369/Shipwright · branch `anchor-ios-networking` · commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only). Re-verify the pin before source reads; do not substitute.
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning (main)
- Other source repositories (libultraship, HarkinianPad, Anchor): read-only.

## Goals

1. Finalize the field/bit ownership table; list unresolved source ambiguities instead of guessing.
2. Define concise `WorldState` and `PlayerState` schemas: campaign metadata, Skulltula modes, individual reward claims.
3. Define ownership-mask versioning, legacy-save migration, and safe checkpoint behavior.
4. Specify a read-only round-trip test (split and recombine existing vanilla saves without losing persistent data).
5. Conclude with a concise RFC and a recommended next implementation task.

Owner-accepted inputs: D-001…D-029 in [DECISIONS.md](DECISIONS.md) (D-024 ownership defaults; D-025 unverified bits are preserved, not synchronized).

**Owner clarifications (checkpoint 2):** design-only — do not request save files or create a splitter script; the round-trip test is specified, never claimed as passed. Core personal progression (heart containers, max health, heart pieces, wallet upgrades, rupees, capacity upgrades, individual equipment) must be explicit in the ownership table.

## Allowed changes

- Only these planning-repository files: `CURRENT_TASK.md`, `RFC-001_SAVE_SCHEMA.md`, and the protocol-required bookkeeping already made at checkpoint 1 (`DECISIONS.md` D-024/D-025, `CONVERSATION_LOG.md`, `FEATURE_RFCS.md` RFC-001 status, `OPEN_QUESTIONS.md` resolution notes). Do not add other files without owner approval.
- No code, no source-repository changes, no builds, no changes to game saves, no source-pin changes.
- Do not claim a round-trip test passed unless it was actually run on suitable real vanilla saves.

## Progress checklist

- [x] Read required docs; sync planning repo; verify source pin.
- [x] Record D-024 and D-025.
- [x] Ownership rules and table: classes W/P/T/U, allow-list, core personal progression, bit groups, unresolved register R1–R10 (RFC §1).
- [x] Schemas `world`/`player` (RFC §2); mask versioning (§3); legacy migration (§4); checkpoint behavior (§5).
- [x] Round-trip test specification P1–P10 — **NOT RUN, by owner instruction** (§6).
- [x] Next implementation task recommendation (§7).
- [x] Final review: cited lines re-verified at the pin (`z_parameter.c` L2317/L2320–2323, `macros.h` L74/L77–78, `z_inventory.c` L18–36, `z_player.c` L14039, `z64item.h` L109–115); upstream D-026…D-029 owner edits to the RFC reviewed and kept.

## Blockers and needs from the owner

- Remaining owner review: individual-claim list (§1.4), checkpoint trigger set and acceptable loss window (OPEN_QUESTIONS Durability #1–#4). D-026…D-029 resolve the map/compass and Skulltula questions.

## Checkpoint log

### 2026-11-28 03:50 UTC — final review
- RFC-001 reviewed; status COMPLETE. Follow-ups (not started): TASK-003 offline mask table + split/recombine validator; audit tasks AUD-BIT, AUD-SW, AUD-CL; remaining owner review listed in RFC §7.
- Round-trip test: specified only, NOT RUN.
- Any source files changed: NO.

### 2026-11-28 03:34 UTC — checkpoint 2
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only; no source changes).
- Verified this checkpoint: heart pieces are `questItems & 0xF0000000` (bits 28–31; `z_parameter.c` L2317), correcting bit 0x18; upgrade masks/shifts and wallet capacities (`z_inventory.c` L18–36); wallet/heart container item paths (`z_parameter.c` L2068–2079, L2320–2324); startup scan reads `sections["base"]` (`SaveManager.cpp` L694–723) so a split file needs a new meta feed.
- Not verified: 4th heart-piece rollover site; `Location::Chest` argument meanings; per-bit consumers (kept as unresolved).
- Exact next action: final review of `RFC-001_SAVE_SCHEMA.md` (consistency; confirm cited line numbers), then mark COMPLETE. Do not start TASK-003.
- Any source files changed: NO.

### 2026-11-28 03:26 UTC — checkpoint 1
- Account/session label: Claude Code session (cloud)
- Source commit: `ad4168a4e46be941e51965c6b9ad7ad891310030` (local clone HEAD verified equal to pin)
- Areas inspected: planning docs (`CURRENT_TASK.md`, `DECISIONS.md`, `SESSION_STATE_MODEL.md`, `AI_HANDOFF.md`, `FEATURE_RFCS.md`, `OPEN_QUESTIONS.md`, `CONVERSATION_LOG.md` tail, `TEST_MATRIX.md` save rows); Shipwright `soh/soh/Enhancements/randomizer/location_list.cpp`, `location.h`; filesystem search for saves.
- Verified findings: `locationTable` has 745 entries with check type, scene, actor params, flag and vanilla item — usable as a read-only catalogue for the individual-claim list (field semantics partly unverified); no real SoH saves available in the workspace.
- Open questions: ambiguities A1–A7 in RFC §1.2; real-save availability.
- Progress checklist updated: see above.
- Report sections updated: RFC §1 (deltas, ambiguities), status table, §6 prerequisite.
- Exact next action: (1) trace A2–A6: grep `Flags_GetEventChkInf`/`Flags_GetInfTable`/`Flags_GetItemGetInf` consumers (and `GET_*_FLAG` macros) for the named bit groups in `z64save.h` L496–909, and read `location_list.cpp`'s `Location::` constructors for field meanings (A1); (2) finalize RFC §1 as a compact mask table (per field; per bit group for mixed words); (3) write §2 schemas; (4) checkpoint and push.
- Any source files changed: NO.

## Handoff instructions

When usage is running low or work must stop: update the checklist and log, save verified findings to the RFC, set status **PAUSED — HANDOFF READY**, write the exact next action and blockers, and give the owner a short handoff note. If GitHub writing is unavailable, output the complete checkpoint text for the owner to save. The next account must read this file and the RFC first, compare the latest checkpoint to the source pin, and continue from the first unchecked item without redoing completed work.

## Completion

When every checklist item is complete and the RFC is reviewed: set status **COMPLETE**, record the final source commit and date, and list follow-up tasks separately without starting them.
