# TASK-004 — SaveManager split-save integration

**Status: PROPOSED PLAN — not approved for source implementation.** RFC-001 approval (D-035) authorized TASK-003 only. The owner must separately approve this task before any Shipwright source edits or builds.

**Planning base:** planning repo main at predecessor commit dd6421118c907a1856d3c1cb75a5e32054524bad.

**Target source:** PCMan369/Shipwright, branch anchor-ios-networking, exact commit ad4168a4e46be941e51965c6b9ad7ad891310030. The branch head was rechecked and matches this pin. Do not substitute another branch or commit. HarkinianPad and libultraship remain untouched.

## 1. TASK-003 review and evidence

The code review at dd64211 found the offline implementation consistent with its approved scope. This was a source inspection; the Python test suite was not independently rerun during this review.

- The isMasterQuest fix is logically correct when Split is called without an explicit quest override. Pinned SaveBase writes this boolean for QUEST_MASTER or QUEST_SPEEDRUN_MASTER, and the legacy loader reads it to select the appropriate quest. The added unit test deliberately removes the explicit quest argument and covers false/true plus recombination. **Review issue:** run_real currently passes F.default_params("A"), whose fixture parameters include quest="vanilla"; that explicit override bypasses the new inference in real-save runs. Have Claude correct the runner to omit quest for real saves before using it to validate an MQ sample. No real MQ save has been tested, so MQ behavior remains unverified on a real save.
- P5 runs world replacement in both directions when two real saves are supplied. The reported two-save run therefore exercised both directions.
- The CLI total PASS 70 / FAIL 0 / NOT RUN 1 combines 52 synthetic PASS rows and 18 real-save PASS rows. It is not 70 real-save passes. P1 is table-only and is covered synthetically; the one real P1 row is NOT RUN.
- Real P8 uses the real save JSON as input to a Python scratch-directory write/recovery model. It does not exercise Shipwright's C++ WriteFileSafely on a device and is not a power-loss durability test.
- P9 is partial: the validator's metadata field list is explicitly an approximation of the actual C++ InitMeta read set. TASK-004 must test the full SaveFileMetaInfo result against the pinned C++ code.
- The two supplied samples are vanilla new-file-like and early-game saves. No MQ, mid/late-game, or Anchor-era save was included. No actual-game .prev or crash artifact was tested.
- The reported run used scratch copies and left the two originals SHA-256-identical. The validator preserves the U-by-default model and deep-copy behavior. TASK-003 made no Shipwright, SaveManager, Anchor, gameplay, or build changes.

## 2. Pinned SaveManager baseline

The source at the pin was inspected read-only:

- SaveManager registers core sections including base, randomizer, sohStats, entrances, scenes, and trackerData. The base section has legacy loaders for versions 1–4.
- A full base save iterates registered save handlers marked saveWithBase and writes the resulting section container. Partial section saves take a separate path; that behavior must not drop sibling or core sections.
- LoadFile iterates serialized sections and dispatches registered handlers. Unknown sections are skipped with a warning. Split-format detection and validation must happen before applying data to live gSaveContext.
- Startup slot metadata currently reads sections.base.data. A split-only file therefore needs a split-aware metadata path or the slot may be hidden/incorrectly displayed.
- WriteFileSafely flushes the temporary file using _commit on Windows or fsync on POSIX before rename. The inspected path does not sync the parent directory. The platform-specific durability fix remains unimplemented.
- Keep gSaveContext as the single runtime state. The approved direction is serializers/views for world and player, not a split of the runtime struct.

Pinned source links:
- SaveManager.cpp: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/SaveManager.cpp
- SaveManager.h: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/soh/SaveManager.h
- z64save.h: https://github.com/PCMan369/Shipwright/blob/ad4168a4e46be941e51965c6b9ad7ad891310030/soh/include/z64save.h

## 3. Goal

Add local SaveManager persistence for versioned world and player sections in one file<N>.sav container while keeping the single gSaveContext runtime model.

This is a local persistence foundation only. It does not complete multiplayer synchronization or the D-034 requirement to persist critical world events before broadcasting them. Those require later Anchor/gameplay tasks.

## 4. Proposed implementation scope

### A. C++ ownership codec

- Implement C++ serializers, deserializers, and validation for the approved mask table v1 and active claim entries.
- Match the Python validator's W/P/T/U behavior. Unlisted fields and bits remain U; do not add classifications or change maskVersion.
- Preserve U/T data and unknown JSON fields without loss. Reject overlapping masks, malformed component trees, inconsistent metadata, and unsupported versions.
- Emit the physical layout specified in RFC-001 §2 (logical clock, flags, scenes, claims/progress groupings). The Python library's trees mirror base.data paths for validator purposes; that internal representation does not redefine the approved physical schema.
- Keep gSaveContext intact and use focused view serializers only.

### B. Format-aware SaveManager read/write

- Detect legacy base format versus split world+player format before applying anything to gSaveContext.
- Never load legacy base and split world/player together. Reject incomplete or mixed layouts explicitly rather than silently choosing or merging conflicting sources.
- Validate both split sections, their structure, schemaVersion, and matching maskVersion before mutating live game state. A valid but unsupported version is an incompatibility, not corruption.
- Save world and player together in the same file<N>.sav atomic snapshot. Preserve existing sibling sections such as sohStats, trackers, speedrun metadata, and other registered sections.
- Preserve unrelated partial-section saves: a partial save to stats or trackers must not accidentally erase or rewrite the core world/player components.
- Keep Randomizer saves unsplit and unchanged under D-021.

### C. Conservative legacy migration

- Put legacy-to-split migration behind a developer-only setting, default OFF. Normal legacy loading and saving remain unchanged while it is OFF.
- When enabled, migrate only supported legacy vanilla saves at a successful full-save boundary: create and verify file<N>.pre-split.bak; split the in-memory legacy base; recombine and compare against the original persistent image; then commit the new split container atomically.
- If backup, validation, or commit fails, preserve the original usable legacy save and continue in legacy mode. Never silently overwrite the one-time pre-split backup.
- Once a slot is split, the current build must continue to recognize and save that split slot even if the migration setting is later turned OFF. The setting controls migration of legacy slots, not compatibility with already-split files.
- Before implementation, resolve new/empty-slot creation and speedrun handling. The RFC campaign quest currently covers vanilla and MQ; SaveBase also serializes isMasterQuest for QUEST_SPEEDRUN_MASTER. Do not silently convert speedrun files into vanilla/MQ campaigns or alter their existing behavior.

### D. Startup slot metadata

- Make the startup scan and InitMeta path read split files and derive the complete existing SaveFileMetaInfo used by slot display and selection.
- Compare every actual field read by the pinned C++ InitMeta path, including quest/MQ indicators, health, inventory, names, and other metadata. The Python P9 subset is not sufficient.
- A valid split save must remain visible and selectable. An unsupported version must be reported as incompatible and left untouched, not hidden or renamed as suspected corruption.

### E. Backup, recovery, and durability

- Implement the RFC-001 recovery chain current file → .prev → .pre-split.bak only for demonstrably corrupt or truncated files.
- A valid but unsupported/mismatched schema or mask version must remain untouched: no automatic .prev fallback, rename, or overwrite.
- Verify backup contents before relying on them; verify serialized output before rename.
- Implement platform-appropriate file and parent-directory flush/sync behavior for the supported targets: iOS/iPadOS, macOS, Windows, and Linux. Document per-platform behavior and limitations accurately. Do not claim an absolute power-loss guarantee beyond what the OS/filesystem provides.
- P8's Python scratch-directory model is not evidence for the C++ implementation or real device durability.

### F. Tests and builds

- Add focused C++ tests using the lightest existing test mechanism; do not introduce a large framework.
- Test parity with the Python mask/claim data, split/recombine identity, U/T preservation, world/player isolation, sibling-section preservation, partial-save behavior, migration backup handling, full metadata equivalence, version refusal, corruption-only recovery, and failure points.
- Add controlled write-failure injection for temp write, flush, backup creation, rename, and directory sync where practical.
- Run the two supplied vanilla saves through the C++ path using copies only. Add MQ and mid/late-game samples when available; report missing coverage honestly.
- Build only targets explicitly approved for this task. Record exact source SHA, target, toolchain, result, and what the build does and does not verify.

## 5. Checkpoint order

1. **Preflight and design checkpoint:** re-verify the exact source pin; inspect all save creation, load, save, startup metadata, and partial-save paths. Settle supported file types, empty-slot behavior, schema adapters, and the developer migration gate. No source edits before the owner approves the implementation scope.
2. **Pure C++ codec:** implement ownership serializers and focused host tests. Do not wire SaveManager yet.
3. **Read path and metadata:** add format detection, validation, staged application, legacy compatibility, and split-aware slot metadata. Test before enabling writes.
4. **Write path and migration:** add paired world/player snapshots, safe opt-in migration, backup verification, and sibling/partial-save preservation.
5. **Durability and failure tests:** add .prev, corruption-only recovery, platform flush/sync, and injected-failure testing.
6. **Owner review gate:** report the exact diff, tests, supported platform results, and remaining limitations. Do not enable migration by default or start Anchor/gameplay work.

## 6. Explicit non-goals

- No Anchor packet, protocol, relay, server, HookHandlers, or network synchronization changes.
- No gameplay hooks, pickup/claim behavior, small-key logic, songs, boss/enemy sync, age/time-travel runtime, or shared clock runtime.
- No world replacement/session-join flow or campaign authority/handoff logic.
- No Randomizer co-op, new ownership classifications, or maskVersion changes.
- No HarkinianPad or libultraship changes.
- No release-default enablement.

## 7. Owner approval required before implementation

The owner must separately approve:
1. The exact implementation scope and checkpoint sequence above.
2. A developer-only migration setting with default OFF.
3. Supported save types: vanilla, MQ, speedrun, and handling of empty/new slots.
4. Target platforms and which builds/tests Claude may run.

Until that approval is recorded, Shipwright remains read-only.
