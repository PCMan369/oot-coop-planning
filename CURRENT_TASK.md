# Current Task — Cross-Account Work Checkpoint

This file is the live task and handoff source. Follow it instead of relying on chat history.

## Active task

- **Task ID:** TASK-002R
- **Title:** Final RFC-001 consistency pass after owner review
- **Status:** **AWAITING OWNER RFC APPROVAL** — final consistency pass applied; do not start TASK-003 or any implementation until the owner explicitly approves RFC-001 and gives a new instruction.
- **Prior work:** TASK-002 complete at `404ec8959d5791445027a47478143655e6f2e424`. TASK-002R's five corrections and AUD-SW/AUD-BIT/AUD-CL completed at `ecfc05afb69f96bb484832f977b9e060a9e10469`.
- **Current RFC:** [RFC-001_SAVE_SCHEMA.md](RFC-001_SAVE_SCHEMA.md), still **Needs review**. It is not yet approved for implementation.

## Fixed source references

- **Shipwright:** https://github.com/PCMan369/Shipwright · branch `anchor-ios-networking` · commit `ad4168a4e46be941e51965c6b9ad7ad891310030` (read-only). The pin was verified before AUD-SW/BIT/CL. Re-verify before any source reads; do not substitute another revision.
- **Planning repository:** https://github.com/PCMan369/oot-coop-planning · `main`.
- All other source repositories are read-only.

## Owner-approved decisions to integrate

Read the latest `DECISIONS.md` entries D-030–D-034. They are confirmed requirements:
- D-030: Water Temple `sceneFlags[5].swch` 0x1C–0x1E = W; Forest Temple Poe marker `swch` 0x1B = T; all other untraced `swch` and all `clear` remain U. No word-level sync.
- D-031: A/B/C/U individual-claim categories approved, including Frog minigame reward split, Great Fairy rewards A, static bottle reward chests A, trade-chain bottles U, and mechanism-coupled/unknown chest locations U.
- D-032: `infTable[26]` dungeon-entrance discovery = W; `sohStats` stats remain personal.
- D-033: Bottle Adventure disabled during co-op; affected payloads remain local U; ordinary single-player use remains available.
- D-034: Critical events commit durably on the current authoritative participant before broadcast; zero acknowledged-loss for claims/critical milestones; noncritical WorldState-only changes batch ≤30 seconds with earlier flush triggers; full snapshots + verified `.prev`; Anchor is relay; verify platform file and directory sync durability.

## Result of the RFC consistency pass (completed; instructions below kept for the record)

All six items were applied to `RFC-001_SAVE_SCHEMA.md` (commit recorded in `CONVERSATION_LOG.md` and `git log`). `randomizerInf` is U in `player.local` (no P field; Great Fairy = `itemGetInf`); §7 no longer has a W-consumed fallback; D-030–D-033 are in §1.3/§1.4/R3–R7; per-dungeon `Door_Warp1` behavior is tabulated after §1.3; D-034 is in §5 rules 7–10. All edited `z_door_warp1.c` citations were re-run with `grep`/`sed` at pin `ad4168a4…` and the pin was re-verified. **Citations not re-run in this pass** (repeated unchanged from earlier verified audit rounds): the non-`Door_Warp1` line numbers in §1.3 (e.g. `z_en_zl1.c`, `z_en_fr.c`, boss-actor `swch` setters, `z_demo.c`), and `hook_handlers.cpp` L1890. **Follow-up correction:** the §1.2 heart-piece row now states the verified 0–4 count and the rollover at `z_message_PAL.c` L4667–4672 (re-checked at the pin). RFC-001 stays **Needs review**; `FEATURE_RFCS.md` is unchanged.

## Exact next action — RFC consistency pass (completed)

Make only these targeted changes to `RFC-001_SAVE_SCHEMA.md`, then verify internal consistency and cited source lines:

1. **Fix `randomizerInf` in §2.3.** Remove the incorrect `player.claims.randomizerInf` P field ("vanilla great-fairy rewards only"). Great Fairy rewards use `itemGetInf`; untraced `randomizerInf` bits stay U in `player.local`. Ensure the local schema preserves that field and §1.3 agrees.
2. **Fix §7's obsolete claim-list fallback.** It still says an empty/unavailable claim list can leave entries W-consumed. Replace this with the approved rule: only owner-approved, classified entries may enter W/P; every unknown or mechanism-coupled entry stays U/unsynchronized. Never use W-consumed as a fallback.
3. **Integrate D-030–D-033 exactly.** Explicitly mark Water Temple 0x1C–0x1E W, Forest Temple 0x1B T, remaining untraced `swch` U and all `clear` U; mark `infTable[26]` W; reflect Bottle Adventure disabled during co-op; reflect the approved A/B/C/U claim categories and caveats. Keep chest flags coupled to world mechanisms U until per-location resolved.
4. **Clarify Door_Warp1 per-dungeon behavior in §1.3/R3.** Do not describe every dungeon as using one identical `USED_*_BLUE_WARP` reward gate. Deku Tree checks `OBTAINED_KOKIRI_EMERALD_DEKU_TREE_DEAD` and then sets that plus the `USED_*` flag; Dodongo/Jabu/Forest/Fire/Water paths use their own `USED_*` checks/sets; Spirit and Shadow use the personal medallion check and set `RAND_INF_DUNGEONS_DONE_*`. Explain why a separate personal reward gate and shared completion milestone are still needed. Preserve the hook-point finding, but don't overstate what it alone solves.
5. **Integrate D-034 in §5** and retain the critical-vs-batched event distinction, including atomic key spend, before-broadcast critical durability, ≤30-second world-only loss window, full snapshot + verified `.prev`, and the file/directory flush/sync requirement.
6. Check every source citation edited or repeated in the final diff, especially the `Door_Warp1` citations that were not fully re-run during the prior edit. Use the exact pinned commit. Preserve all other audit findings and U-by-default behavior.

## Scope and hard limits

- Planning repo only. Allowed files: `RFC-001_SAVE_SCHEMA.md`, `CURRENT_TASK.md`, and a short `CONVERSATION_LOG.md` checkpoint if the RFC pass changes. `DECISIONS.md` and `OPEN_QUESTIONS.md` already contain the owner-approved decisions; do not rewrite them unless a factual correction is necessary.
- Shipwright and every other source repository are strictly read-only. No source-code changes, builds, protocol edits, save-file edits, or tooling.
- Do **not** approve RFC-001, change `FEATURE_RFCS.md` from Needs review, start TASK-003, create `tools/`, or choose the tooling repository location. These require a separate explicit owner instruction after final RFC review.
- Preserve files and history. Keep the diff small.

## Completion and handoff

After the consistency pass, re-fetch and verify the final RFC, update this file to **AWAITING OWNER RFC APPROVAL**, record the commit and any citations that could not be rechecked, and stop. Do not begin TASK-003.
