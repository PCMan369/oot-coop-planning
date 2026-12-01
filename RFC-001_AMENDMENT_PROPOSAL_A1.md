# RFC-001 amendment proposal A1 — `player.baseSection`

**Status: PROPOSAL ONLY. Not applied.** RFC-001 (approved, D-035) and DECISIONS.md are unchanged. Applying this needs the owner's explicit approval, after which the owner (or a task the owner authorizes) edits RFC-001 and records the decision in DECISIONS.md. Nothing in TASK-004 source work may start on the basis of this file alone.

Proposed 2026-11-30. Origin: TASK-004 plan review, A1 (blocking). The owner agreed the structure below on 2026-11-30.

## Problem

RFC-001 §2.3 defines the `player` section but has nowhere to record what is needed to rebuild the **original legacy file** from `world` + `player`:
- the **position** of the `base` section among the container's `sections` (JSON object key order), and
- every metadata key the original base section carried **other than `data`** (today `version`; any future key too).

Without these, `Recombine(Split(x)) == x` (P2) cannot hold byte-for-byte on the container, and the base loader version (1–4) is lost, so a split file could not be fed to the existing `LoadBaseVersionN` handlers.

## Proposed text

Add to RFC-001 §2.3 (`player` section), as a new field group:

> `baseSection` — object, required. Records what is needed to reconstruct the legacy `base` section:
> - `index`: integer ≥ 0. The zero-based position of `base` among the container's `sections` keys when the slot was split (counted over the keys present at that time).
> - `meta`: object. Every key of the original `sections.base` object **except `data`**, copied verbatim (for example `{"version": 4}`). Values are preserved exactly, including unknown keys.
>
> On recombine, the reader rebuilds `sections.base` as `meta` plus `data` (reconstructed from `world`, `player`, and `player.local`), and inserts it at `index` among the other sections. If `index` exceeds the number of other sections, the section goes last. A missing `baseSection`, a non-integer `index`, a negative `index`, a non-object `meta`, or a `meta` containing `data` is a **damaged** file (§5.4 damaged-file handling). A `meta.version` that has no registered base loader is an **incompatible** file (refuse, leave untouched, §5.4).
>
> `schemaVersion` stays 1: no split file has shipped. `baseSection` is part of `player` and is excluded from the world/player ownership masks (it is container metadata, never W).

## Why `meta` rather than a bare `version`

The agreed structure preserves "all metadata other than `data`". A `version`-only field would drop any additional key an older or future base section carries, which breaks exact preservation (the rule "preserve unknown data" in TASK-003). `meta.version` carries the loader version.

## Relation to the implementation

- The Python library (`tools/ootsplit/splitlib.py`, L332/L372) already stores `player.baseSection = {index, meta}` this way and treats a missing or malformed value (not an object, `meta` not an object, `index` not an integer) as `DamagedError`. The stricter rules in the proposed text (negative `index`, `data` inside `meta`, a `meta.version` without a registered loader) are **not yet enforced** in Python; they will be added with tests in checkpoint 2 if A1 is approved.
- The planned RFC-layout mapper (checkpoint 2) maps this field 1:1.
- The C++ codec will read the same field. The Python and C++ implementations share the golden vectors.

## Compatibility and risks

- No shipped data exists, so there is no migration.
- `index` is advisory for rebuilding the legacy container, not a security boundary; a wrong `index` changes section order only, and P2 catches it in tests.
- Interaction with the downgrade hazard (checkpoint 1 finding F1): `baseSection` does not help old builds; see `TASK-004_CHECKPOINT1_AUDIT.md`.

## Related proposals (not part of A1; see the TASK-004 plan §4.3)

A2 fork semantics (deferred), A3 `createdAt` milliseconds, A4 `playerId` per save file, and a new clarification **A5** from the audit: the RFC should state what a reader does when a `base` section is present beside `world`/`player` (recommended: **refuse as inconsistent** rather than ignore, so a downgrade-then-upgrade never silently discards progress). A5 is a recommendation only and needs its own approval.

## Approval record (to be filled by the owner)

- [ ] A1 approved as written
- [ ] A1 approved with changes: ______
- [ ] Declined
