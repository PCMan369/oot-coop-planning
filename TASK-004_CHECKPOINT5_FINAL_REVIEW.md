# TASK-004 Checkpoint 5 — Final Owner Review and Acceptance

**Status: ACCEPTED WITH DOCUMENTED LIMITATIONS — D-076, 2026-12-20**

## 1. Acceptance scope

The owner accepts TASK-004 Checkpoint 5 (C5) at the exact Shipwright source revision below. This closes the C5 implementation/review milestone for the tested Linux desktop path. It does not claim cross-platform validation, production durability certification, migration readiness, or completion of Checkpoint 6.

- **Source repository:** PCMan369/Shipwright
- **Source branch:** task-004-split-save
- **Accepted source SHA:** ba543490519985e9929ac0e6e6f8bb104ea96de8
- **Branch state at closeout:** the source branch head was verified to match this SHA on 2026-12-20.
- **Baseline:** accepted Checkpoint 4 source SHA 477696e33992be6fd1ae50c1c72e47cd55c8d488.
- **Platform tested:** CachyOS Linux x86_64.
- **Executable:** reused build-c5/soh/soh.elf; no source changes or rebuild were performed for the later runtime test group.
- **Planning decision:** D-076 in DECISIONS.md.

C5 is accepted on its working feature branch. This decision does not create a pull request, merge the branch, or authorize either action.

## 2. Verification evidence

| Verification | Result | Evidence / boundary |
|---|---|---|
| Expanded standalone host suite at exact source tip | **PASS — 5/5** | Codec golden, slot golden, SaveFileStorage, SaveWriteGate, AtomicSaveFile. BH-008. |
| Targeted syntax-only compile at exact source tip | **PASS — 29/29** | AtomicSaveFile.cpp, SaveFileStorage.cpp, SaveManager.cpp, and 26 selected SaveManager consumers using the real compile database. BH-009. |
| Full Linux game build and link | **PASS** | Full default build at 7a730c5; after the final two-line modal viewport change, the changed translation unit passed syntax-only compilation and the existing executable was incrementally rebuilt/relinked at ba54349. BH-005. |
| M3b startup warning UI | **PASS** | Startup split-save warning appeared in the main game window, OK dismissed it, and gameplay remained responsive. |
| M2 INDETERMINATE warning and same-session fail-closed | **PASS** | One-shot sandbox-only directory-fsync EIO produced the warning; same-session save was refused and file hash stayed unchanged. BH-006. |
| M2 fresh-session reclassification | **PASS** | After normal shutdown/relaunch, the disposable legacy slot loaded and accepted a new save. BH-007. |
| Independent legacy slot load | **PASS** | Slot 1 loaded with 17 rupees; Slot 2 independently loaded with 29 rupees. |
| Partial-save preservation and slot isolation | **PASS** | Entrance-discovery partial save changed only Slot 1 sohStats; Slot 2 stayed byte-identical. |
| New-slot creation and persistence | **PASS** | New Slot 2 was created, saved, closed, reloaded, and retained the collected rupee; Slot 1 stayed unchanged. |
| Legacy copy and destination sidecar cleanup | **PASS** | Slot 1 source remained unchanged; Slot 2 matched the original fixture hash; destination .temp/.prev/.pre-split.bak sentinels were removed and source sentinels remained. BH-011. |

Detailed terminal outputs and hashes are preserved in the implementation report and BUILD_HISTORY.md. Runtime saves were disposable copies under isolated SHIP_HOME sandboxes. The original downloaded iPad-originated fixture remained unchanged.

## 3. Accepted limitations

These are explicit acceptance limits, not implied passes:

1. **iOS/iPadOS validation is deferred.** Neither target compilation nor device-level runtime/save behavior was verified in C5. The intended platform scope remains desktop plus iOS/iPadOS; mobile validation must happen when the relevant platform build/device work is resumed.
2. **Legacy-to-split migration was not executed.** The developer control and read-only warnings were inspected, but migration remained OFF. Runtime migration behavior is not verified and must not be treated as ready for normal use.
3. **Legacy erase UI behavior was not runtime-tested.** The disposable legacy copy path passed, but the owner did not run the prepared erase action. The remaining erase/concurrency/recovery concerns are recorded for later review rather than represented as passed.
4. **No power-loss or hardware durability certification is claimed.** The injected directory-fsync error verifies the Linux INDETERMINATE/fail-closed response; it is not a real power-loss test or proof of storage hardware behavior.
5. **Normal split-format runtime writes remain disabled.** The split-aware candidate builder remains a host-test path and is not called by normal runtime paths; existing split-format slots remain read-only in ordinary gameplay. Migration stays developer-only and default OFF.

## 4. Checkpoint 6 disposition

Checkpoint 6 (C6) is **deferred, not canceled**. Under D-076, C6 will be revisited only after the core multiplayer and Enemy AI feature milestones have been built.

Deferred C6 scope includes verified recovery chains, platform-specific file/directory durability verification, crash/failure injection beyond the narrow M2 test, atomic split-copy guarantees, copy/erase concurrency and queued-save race testing, and orphan-sidecar/recovery behavior. No C6 implementation or certification is included in this C5 acceptance.

Because C6 is deferred, the normal split-format runtime-write gate remains in force. Gameplay work must not silently enable split-save writes, invoke migration on normal saves, or assume C6 recovery guarantees.

## 5. Final disposition

- **C5:** ACCEPTED by the owner on 2026-12-20 with the limitations above.
- **C6:** DEFERRED until after core multiplayer and Enemy AI features are built; not canceled.
- **Migration:** remains OFF by default and untested at runtime.
- **Normal split-save writes:** remain disabled pending separately authorized and accepted C6 work.
- **PR / merge:** not authorized by this decision; requires separate owner approval.
- **Next task:** TASK-005 — Shared Ordinary Enemy Behavior (Enemy AI).

See D-076, CURRENT_TASK.md, TASK-005_SHARED_ENEMY_AI.md, BUILD_HISTORY.md, and the TASK-004 implementation report for the authoritative handoff.