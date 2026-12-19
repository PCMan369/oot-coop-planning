# Feature RFCs (Request for Comments)

> **Authority:** Authoritative index of RFC titles, lifecycle/status labels, and links—not an independent source of owner policy or implementation authorization. Owner decisions are authoritative in DECISIONS.md; each linked RFC is the technical proposal text. An “Approved” status applies only to the explicitly approved design scope, not automatically to every detail or implementation.

Use this document to track substantial technical/design proposals before implementation. An RFC is a place to investigate trade-offs and request owner approval; writing an RFC does not itself authorize code changes.

## Status vocabulary

- **Idea** — candidate topic, not investigated.
- **Draft** — being researched; no owner approval.
- **Needs review** — proposal is ready for owner feedback.
- **Approved** — owner explicitly approved the design direction.
- **Superseded** — replaced by a later RFC.
- **Implemented** — implementation completed; link commits/PRs and test evidence.

## RFC index

| ID | Topic | Status | Notes |
|---|---|---|---|
| RFC-001 | Persistent WorldState / PlayerState schema and migration | Approved | [RFC-001_SAVE_SCHEMA.md](RFC-001_SAVE_SCHEMA.md) (owner-approved 2026-11-29; D-035); offline validation tooling proceeds as TASK-003. A9's claim-ownership, critical-outcome, bounded-tombstone, and deterministic rupee-redo directions are owner-approved by D-072/D-073 but remain a separate amendment proposal pending exact encoding/version/migration finalization; no save implementation is authorized |
| RFC-002 | Session-start WorldState merge and joining confirmation | Needs review | Owner policies recorded in D-039 and D-053–D-062. Source-backed technical proposal is ready for owner review: active area clocks with five explicit scene-variant groups, conservative source-verified legacy merge classes, and a semantic milestone ledger separating shared completion from personal rewards. No implementation is authorized. See [RFC-002_WORLDSTATE_MERGE.md](RFC-002_WORLDSTATE_MERGE.md). |
| RFC-003 | Shared pickup claim ledger, small keys, and Skulltula modes | Idea | Globally consume unique pickup locations while awarding personal keys/items; support both approved Gold Skulltula campaign modes |
| RFC-004 | Canonical shared-world events, checkpoints, and recovery | Draft — D-072/D-073 reconciled; not implemented | Proposes JCS + SHA-256 semantic digests, primary/backup durability, claim-set union, a primary-local prepared candidate, a generic pending critical-event ledger, cross-session D-039 outcome recovery, bounded tombstone watermarks, fixed prepared-time rupee redo, revoked-backup exact-event promotion, fence-before-finalize crash handling, former-primary evidence-only restart, epoch-local ordering, semantic checkpoint identity, strict relay-cache-loss recovery, and D-039 fallback. One latest complete canonical WorldState snapshot per relay team remains the proposed transport model. §§10 and 13 specify the owner-approved next host-only deterministic simulator; it has not been built or run. Owner directions are recorded in D-072/D-073. Exact schema/protocol mechanics remain draft; game/save/relay implementation, builds, and runtime work are not authorized by simulator-plan approval. See [RFC-004_SHARED_EVENTS_CHECKPOINTS.md](RFC-004_SHARED_EVENTS_CHECKPOINTS.md). |
| RFC-005 | Shared enemy entities and multiplayer-aware AI | Idea | Stable actor identity, authority, combat and target selection |
| RFC-006 | Shared boss encounters and individual rewards | Idea | One boss encounter/state; shared defeat and individually claimable personal rewards |
| RFC-007 | Session-wide SoH / co-op behaviour settings | Idea | Keep player-facing campaign settings small; Skulltula collection mode is an approved campaign-level choice; keep core invariants mandatory |
| RFC-008 | Cross-platform version handshake and self-build workflow | Idea | One compatible release across Apple, Windows, and Linux |
| RFC-009 | Shared clock, age, and time-travel progression | Draft | Step 1 platform-neutral OTR observation contract reviewed; Step 2 source audit covers Anchor reconnect and HarkinianPad lifecycle; Step 3 documents the fenced foreground snapshot/sequence barrier. D-068 settles suspended-player occupancy; D-069 accepts one session-wide sequence; D-070 selects primary + designated durable backup for critical-event redundancy, degraded mode when no backup is eligible, and verified-checkpoint/D-039 recovery if no safe replica can be promoted. Backup selection/ack ordering/checkpoint mechanics are expanded in Draft RFC-004; grace-period length, snapshot limits, area-clock cadence, full area map, and grouped-area rate compatibility remain technical work. Initial coordinator designation remains open only if startup does not already define it (D-012–D-013, D-053–D-055, D-063–D-070). |
| RFC-010 | Shared exploration, personal dungeon items, and Epona instances | Idea | Share room/floor discovery and Epona unlock while retaining personal maps, compasses, boss keys, and separate riding instances |
| RFC-011 | Per-player story reward claims | Idea | Separate shared dungeon/story completion from each participant's personal claim, including Spiritual Stone catch-up after a boss is already defeated |

## Rules

1. Cite code evidence and exact source revisions; separate verified facts from assumptions.
2. Keep one RFC focused on one architectural decision.
3. Record owner approval explicitly before treating a proposal as a requirement. Owner-approved design directions are recorded in DECISIONS.md; technical implementation details still need RFC review.
4. Update DECISIONS.md, OPEN_QUESTIONS.md, and CONVERSATION_LOG.md when a decision is made.
5. Link implementation PRs and test/build evidence when work begins and completes.
