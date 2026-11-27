# Current Task — Cross-Account Work Checkpoint

This file is the live status board for whichever AI-assisted task is currently active. It is the durable handoff point between Claude accounts. Update it as work progresses; do not rely on chat history.

## Active task

- **Task ID:** TASK-001
- **Title:** Audit Shipwright persistent save architecture for WorldState / PlayerState separation
- **Status:** READY — NOT STARTED
- **Assigned AI:** Claude account A or B (either may start)
- **Task type:** Source investigation and report only
- **Last checkpoint:** 2026-11-27 — task prepared; no Claude investigation has started
- **Task report:** [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md)

## Fixed source references

- **Shipwright repository:** https://github.com/PCMan369/Shipwright
- **Branch:** `anchor-ios-networking`
- **Required commit:** `ad4168a4e46be941e51965c6b9ad7ad891310030`
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning (main)
- **Related repository audit:** [REPO_MAP.md](REPO_MAP.md)
- Re-check the pinned commit before starting; do not silently substitute another branch or commit.

## Task objective

Trace the persistent save/load pipeline and classify every relevant persisted field as:

1. Shared campaign WorldState.
2. Individual PlayerState.
3. Transient/runtime or device-specific state.
4. Mixed/uncertain state needing bit-level or special handling.

Trace the existing Anchor serialization and synchronization paths, then recommend a safe boundary for independent WorldState and PlayerState serialization. Include save migration, atomic persistence, backup, and recovery implications.

## Allowed changes

- The Shipwright, libultraship, HarkinianPad, and Anchor source repositories are **read-only** for this task.
- Claude may create/update only these planning-repository files for this task:
  - `CURRENT_TASK.md`
  - `SAVE_SYSTEM_AUDIT.md`
- Do not implement code, modify source files, change branches, change source pins, build binaries, or change any game saves.
- The report and checkpoint may include source paths, symbols, commit refs, and line references.

## Progress checklist

- [ ] Confirm required Shipwright branch and commit.
- [ ] Trace SaveContext / Inventory / ShipSaveContextData definitions.
- [ ] Trace local save creation, load, and persistence calls.
- [ ] Trace SaveManager and platform storage abstractions.
- [ ] Trace Anchor JSON serialization/deserialization.
- [ ] Trace Anchor team-state request/update and item/dungeon/flag packets.
- [ ] Build the field-by-field ownership table.
- [ ] Identify mixed fields, bit-level state, and migration hazards.
- [ ] Recommend the smallest safe independent serialization boundary.
- [ ] Document atomic-write, checkpoint, backup, and recovery considerations.
- [ ] Review report for unsupported assumptions and missing references.

## Checkpoint log

No investigation has started. Add dated entries below at meaningful milestones. For each entry, say which source areas were inspected, what was established, what remains uncertain, and the next exact step.

### Checkpoint template

```text
### YYYY-MM-DD HH:MM UTC — checkpoint N
- Claude account/session label:
- Source commit:
- Areas inspected:
- Verified findings:
- Open questions / blockers:
- Progress checklist updated:
- Report sections updated:
- Exact next action:
- Any source files changed: NO (must remain NO)
```

## Handoff instructions

When usage is running low or work must stop:

1. Update the checklist and checkpoint log.
2. Update [SAVE_SYSTEM_AUDIT.md](SAVE_SYSTEM_AUDIT.md) with all findings that are sufficiently verified.
3. Set status to **PAUSED — HANDOFF READY**.
4. Write the exact next action and any unresolved blockers.
5. Tell the owner what was saved and provide a short handoff summary.

The next Claude account must read this file and the report first, compare the latest checkpoint to the source commit, then continue from the first unchecked item. It should not redo completed work unless it finds a specific reason the earlier work is unreliable.

If GitHub write access is unavailable, output the complete proposed checkpoint and report additions in the chat so the owner can save them. Never claim that a checkpoint was saved when it was only written in a private chat.

## Completion

When every checklist item is complete and the report has been reviewed:
- Set status to **COMPLETE**.
- Record the final source commit and completion date.
- Link the final report.
- List any recommended follow-up tasks separately; do not begin them automatically.
