# Current Task — Cross-Account Work Checkpoint

This is the live task and handoff source. Follow it instead of relying on chat history.

## Active task

- **Task ID:** TASK-003
- **Title:** Offline ownership-mask and save validation tooling
- **Status:** **COMPLETE — offline validator delivered (synthetic P1–P10 PASS); real-save P2/P8 NOT RUN pending owner-supplied copies. No integration started.**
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

## Approved repository location

**Option A approved by the owner:** create the tooling under `PCMan369/oot-coop-planning/tools/` on `main`. Keep the validator, mask data, claim list, fixtures, tests and minimal usage documentation together in this repository. Do not create a separate repository. Preserve every existing planning file and avoid unrelated documentation edits.

## Acceptance / completion

- P1–P10 are implemented and run on synthetic fixtures; every result is reported honestly.
- Real-save P2/P8 are run only when owner-provided vanilla save copies are available; otherwise remain explicitly **NOT RUN**.
- Test fixtures cover mask disjointness/totality, split/recombine identity and idempotence, player/world isolation, U/T preservation, section preservation, crash/recovery behavior and version refusal.
- No game/source repository changed.
- Finish with a concise report, test results, commit SHA, and exact next integration task recommendation. Do not begin SaveManager integration.

## Handoff

Claude should read `CURRENT_TASK.md`, `AI_HANDOFF.md`, `PROJECT_CONTEXT.md`, `DECISIONS.md`, and `RFC-001_SAVE_SCHEMA.md` first. Verify main HEAD and source pin. Do not re-audit completed TASK-001/TASK-002/AUD work unless TASK-003 exposes a concrete inconsistency.

## Progress and results (2026-11-29)

Implementation commits on `main`: `61989ba` (mask table, claim list, library, fixtures), `d75f39a` (P1–P10 validator, crash model, CLI, tests); usage README + this record in `f31bede`. Tooling is `tools/` (Python stdlib only); see `tools/README.md`. No Shipwright/source, SaveManager, Anchor, gameplay or build changes; no original save touched.

| Deliverable | State |
|---|---|
| 1 Mask table v1 | Done — `tools/ootsplit/data/mask_table_v1.json` (W/P/T allow-list with status + evidence; D-030–D-032 applied; Provisional W rejected at load) |
| 2 Claim list | Done — `claim_list_v1.json`: only songs (A), frog B/A entries active; **no chest/collect location is active**; forced-U groups and Skulltula note recorded; missing list ⇒ chest/collect stay U (tested) |
| 3 Library | Done — pure `Split`/`Recombine`/`ReplaceWorld` (`splitlib.py`) |
| 4 P1–P10 tests | Done on synthetic fixtures; `python3 tools/run_validator.py` → **PASS 52, FAIL 0, NOT RUN 10**; `python3 -m unittest discover -s tools/tests` → 23 tests OK (includes negative and broken-splitter mutation tests) |
| 5 Usage doc | Done — `tools/README.md` |

**Test status.** P1–P10 PASS on 7 synthetic fixtures (new, early, mid, late, all-ones, adversarial, minimal) plus a synthetic pair for P5/P8/P10; P8 is a scratch-directory model (35 crash/corruption cases) and proves nothing about power-loss durability. **NOT RUN:** every property on real saves (none supplied); P5 additionally needs two real saves. Synthetic results are not real-save P2/P8 evidence.

**Findings for owner/next-task review (no silent classification was made):**
1. Section payloads are validator-internal *trees mirroring `base.data` addresses* (`world.data`, `player.data`, `player.local.{transient,unresolved}`), not the RFC §2 grouping (clock/flags/scenes/claims/progress). Mapping is a presentation concern for integration.
2. `eventChkInf` 0xAA (W, Named), 0xA9/0xAC (P songs) lie inside RFC §1.3's "entered area 0xA0–0xBA" U range; classified by their specific entries. Audit §2.2 lists trial bits 0xAD/0xBB–0xBF as W; RFC §1.3 (traced) says U; table follows the RFC.
3. Forest Temple scene index 3 (swch bit 0x1B = T) is the vanilla scene order, not stated in the RFC and not verified against `scene_table.h`.
4. Base-data key names (e.g. `magicLevel`, flat `maskMemory`/`backupFW`/`respawn`) and bit numbers were copied from RFC/Audit and **not verified against real JSON saves or source**. A wrong key name fails safe (data lands in U, preserved); the first real-save run should review which keys fell into U.
5. `questItems` bit 23 (skull-token flag) and 24–27 are unlisted in RFC §1.2 and stay U.
6. `Recombine` restores the personal `gsFlags`; the shared-mode runtime union with `world.gsConsumed` is the separate `effective_gs_flags` helper.
7. P9's field list is an approximation of SaveManager's `InitMeta` read set.

**Next exact action (not started; needs owner instruction):** (a) owner supplies copies of vanilla `file<N>.sav` (new/early/mid/late, MQ, Anchor-era) and Claude runs `python3 tools/run_validator.py --saves <dir>` to close real-save P2/P8 and reconcile the key-name findings; then (b) a separate integration task, ideally "TASK-004 — SaveManager `world`/`player` sections behind a developer flag, including the startup-scan/`InitMeta` change (RFC §4 step 6) and the durable-write fsync fix (§5.9)", with its own approved scope and source pin.

## Real-save run (2026-11-30, owner-supplied copies)

Two owner-supplied vanilla `file1.sav` copies (new-file-like save; early save with Deku Tree progress, 2 GS tokens) were run via `python3 tools/run_validator.py --saves <scratch dir>`: **P2–P10 PASS on both, P5 PASS in both directions; originals sha256-identical before/after.** Result line: PASS 70, FAIL 0, NOT RUN 1 (the `P1` real row is table-only, covered by the synthetic table check). This closes the real-save P2/P8 requirement for these two files only; it is a small sample (no MQ, mid/late-game or Anchor-era save, no `.prev`/crash artifacts from the real game). P8 remains a scratch-directory model, not a durability proof. P9's field list is still an approximation of `InitMeta`.

Key-name reconciliation (findings 4 above): real `base.data` keys match the table; the inferred top-level names `defenseHearts`, `healthAccumulator`, `magicCapacity`, `respawn`, `rupeeAccumulator` do not occur in these saves (harmless, absent). Keys that land wholly in U: `cutsceneIndex`, `filenameLanguage`, `isMasterQuest`, `randomizerInf`, `unk_54`. `fileType` is `0` for vanilla. Fix made: `Split` now derives `campaign.quest` from `isMasterQuest` (default `"mq"`/`"vanilla"`) instead of hard-coding `"vanilla"`, so an MQ save cannot join a vanilla world; unit test added (24 tests OK).
