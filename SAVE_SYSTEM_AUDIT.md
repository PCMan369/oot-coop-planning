# Shipwright Save Architecture Audit

**Task:** TASK-001  
**Status:** Not started  
**Source:** `PCMan369/Shipwright` — `anchor-ios-networking` — `ad4168a4e46be941e51965c6b9ad7ad891310030`

> Investigation only. No game source changes are authorized. Treat this report as the evidence-backed deliverable for the first save-system investigation.

## Executive summary

_To be completed after inspecting the pinned source._

## 1. Save/load call flow

_To be completed. Include exact functions, source paths, and line references._

## 2. Persisted data structures

_To be completed. Cover SaveContext, Inventory, ShipSaveContextData, and nested structures._

## 3. Field ownership matrix

| Structure / field | Source location | Proposed ownership | Confidence | Reason / notes |
|---|---|---|---|---|
| _Pending source audit_ | | | | |

Ownership labels:
- **WorldState** — shared campaign progress.
- **PlayerState** — personal player progression.
- **Runtime/device** — not part of durable campaign/player save data.
- **Mixed / special** — needs field-bit separation, ownership rules, or more investigation.

## 4. Existing Anchor save and packet behavior

_To be completed. Cite exact serializers, handlers, hooks, and source locations._

## 5. Conflicts with the confirmed co-op model

_To be completed. Compare verified existing behavior with DECISIONS.md and SESSION_STATE_MODEL.md._

## 6. Recommended minimal serialization boundary

_To be completed. Explain what can be independently serialized safely and what must remain outside until clarified._

## 7. Save migration and compatibility

_To be completed. Cover existing vanilla saves, old Anchor snapshots, versioned schemas, and rollback._

## 8. Durability, atomic writes, backups, and recovery

_To be completed. Respect D-011: Anchor room/server lifetime is not campaign lifetime; already checkpointed participant-local saves must survive relay restarts._

## 9. Unresolved questions

_To be completed. Keep recommendations separate from owner-confirmed decisions._

## 10. Evidence index

| Finding | Repository commit | Source file | Symbol / lines | Verification |
|---|---|---|---|---|
| _Pending source audit_ | | | | |
