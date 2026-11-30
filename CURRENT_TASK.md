# Current Task — Cross-Account Work Checkpoint

This is the live task and handoff source. Follow it instead of relying on chat history.

## Active task

- **Task ID:** TASK-003
- **Title:** Offline ownership-mask and save validation tooling
- **Status:** **READY — WAITING FOR TOOLING LOCATION**
- **Approved design:** RFC-001 approved by the owner on 2026-11-29; D-035. RFC approval commit: `b6cd081df964c4a7c861038907a4d98fb6809577`.
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning · `main`.
- **Shipwright source pin:** `PCMan369/Shipwright` · branch `anchor-ios-networking` · commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (strictly read-only).

## Goal

Build a small, offline toolset that validates RFC-001's ownership masks and split-save model **before any game-code integration**. The tool must operate on the audited JSON save representation. Keep the task small, deterministic, testable and easy for Claude to maintain.

## Deliverables

1. **Ownership-mask table v1**
   - Encode only RFC-001's currently approved W/P/T allow-list.
   - Everything not explicitly classified is U by construction.
   - Preserve the status/evidence metadata for each classification.
   - Apply D-030–D-032 exactly; preserve all other approved RFC-001 classifications.
2. **Claim list**
   - Include only owner-approved, individually classified entries from RFC-001 §1.4 and D-031.
   - Keep unknown, trade-chain, shop, merchant, scrub, chest-game, carpenter-key, randomizer-only, and mechanism-coupled unresolved locations U.
   - A missing or incomplete claim list must never cause a location to default to W-consumed.
   - Keep Gold Skulltulas separate and governed by D-018/D-027–D-029.
3. **Pure save transformation library**
   - Implement `Split`, `Recombine`, and `ReplaceWorld` over the JSON save format.
   - No SoH/Shipwright dependencies and no game runtime integration.
   - Preserve U/T data verbatim, preserve untouched sibling sections, and ensure WorldState replacement cannot mutate PlayerState/local data.
4. **Test runner for P1–P10**
   - Implement RFC-001 §6 acceptance properties.
   - Start with clearly labeled synthetic fixtures.
   - Run against real vanilla saves only when the owner supplies suitable copies; never modify originals.
   - Clearly report tests not run; synthetic fixtures do not count as real-save P2/P8 evidence.
5. **Short usage/readme**
   - Explain how to run the validator and interpret results.
   - No polished UI, large test framework, or unrelated infrastructure.

## Scope and hard limits

- This is offline tooling only. **No Shipwright/SoH source changes, SaveManager integration, Anchor protocol/event changes, gameplay changes, builds, or runtime feature implementation.**
- The pinned Shipwright repository and all other source repositories remain read-only.
- Do not request or require the owner to write code. Claude implements and debugs.
- Never write to or overwrite user save files. Use temporary copies/fixtures only.
- Preserve U-class fields and all non-target SaveManager sections exactly.
- Do not silently classify uncertain flags or locations. When evidence is missing, leave them U and report the gap.
- Keep the toolset minimal; avoid introducing dependencies unless clearly needed.

## Repository location — owner choice required

Choose one before creating files:
- **Option A:** add a `tools/` directory to `PCMan369/oot-coop-planning`. This keeps the validator and its RFC/acceptance spec together; recommended for the first offline prototype.
- **Option B:** create a separate dedicated repository for the validator.

Until the owner chooses, do not create code, directories, or a new repository. After location is chosen, record it here and begin TASK-003. If Option A is chosen, preserve every existing planning file and avoid unrelated doc edits.

## Acceptance / completion

- P1–P10 are implemented and run on synthetic fixtures; every result is reported honestly.
- Real-save P2/P8 are run only when owner-provided vanilla save copies are available; otherwise remain explicitly **NOT RUN**.
- Test fixtures cover mask disjointness/totality, split/recombine identity and idempotence, player/world isolation, U/T preservation, section preservation, crash/recovery behavior and version refusal.
- No game/source repository changed.
- Finish with a concise report, test results, commit SHA, and exact next integration task recommendation. Do not begin SaveManager integration.

## Handoff

Claude should read `CURRENT_TASK.md`, `AI_HANDOFF.md`, `PROJECT_CONTEXT.md`, `DECISIONS.md`, and `RFC-001_SAVE_SCHEMA.md` first. Verify main HEAD and source pin. Do not re-audit completed TASK-001/TASK-002/AUD work unless TASK-003 exposes a concrete inconsistency.
