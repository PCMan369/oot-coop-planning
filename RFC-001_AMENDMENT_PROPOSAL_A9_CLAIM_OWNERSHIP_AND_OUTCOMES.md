# RFC-001 Amendment Proposal A9 — Claim Ownership and Mixed-Event Recovery Metadata

**Status:** Proposed only — not owner-approved, not applied to RFC-001  
**Date:** 2026-12-14  
**Related:** D-004, D-010, D-025, D-031, D-034, D-039, D-059, D-069, D-070, D-071; RFC-004 §§3.2, 5.1, 8.3, 10

## 1. Purpose

Claude's D-071 review identified a recovery gap: a shared location can be durably recorded as consumed while the participant's personal reward is still represented only by a local PREPARED transaction. If the origin misses the commit notice and the primary/backup later become unavailable, a bare consumed bit does not prove who owns the personal side or whether the corresponding event committed.

This proposal adds the minimum durable identity needed to recover that relationship without copying PlayerState between participants:

1. A permanent claim record for each new co-op globally consumed location.
2. A private, origin-local PREPARED transaction record for mixed PlayerState + WorldState events.
3. A separate replication outcome ledger, included in full WorldState snapshots, that allows the origin's event to be proven after a missed broadcast/reconnect.

The proposal does **not** change the WorldState/PlayerState ownership boundary, D-039 merge authority, D-034 durability requirements, or D-070 backup policy. It does not authorize implementation.

## 2. Proposed schema additions

The names and exact encoding below are proposals. RFC-001 remains unchanged until owner approval and a separate schema review.

### 2.1 Permanent shared claim registry

Add a `world.claims` collection for new co-op globally consumed one-time locations, including:

- D-031 category-B locations (the location is consumed globally; its award remains personal).
- D-018/D-028 Skulltula locations when the campaign mode makes the location globally consumed (shared mode).
- Any future one-time location explicitly approved as a shared consumed claim.

Proposed record:

```json
{
  "claimId": "stable-location-id",
  "origin": "coop-event",
  "claimantParticipantId": "32-lowercase-hex",
  "eventId": "participant-id:128-bit-random-nonce"
}
```

Rules:

- `claimId` is a stable ID from a reviewed, versioned location catalogue. Its mapping to the legacy source field/scene/flag is explicit; do not derive it from actor runtime addresses, display names, or a non-unique scene ID alone.
- A `coop-event` record requires claimantParticipantId and eventId. The claimant is the participant whose personal reward belongs to that globally consumed location and must match the event origin encoded by the eventId. Keep source epoch/sequence and resulting semanticDigest in the separate operational outcome ledger, not in the permanent semantic claim record.
- `claimId` is unique in one campaign. Exact duplicate records from replicas deduplicate by the full record identity. Same claimId with different co-op event identities, or a co-op event record conflicting with a legacy-import record, is a reconciliation conflict; do not silently choose one, discard either personal reward, or invent an owner. The conflict must block acceptance of a canonical result until resolved under an explicitly reviewed recovery rule. D-060 does not automatically grant the session admin authority over this conflict unless the owner explicitly classifies it as a specific mutable W-field tie.
- The permanent record contains no inventory, reward amount, key count, publication watermark, digest, or private PlayerState delta. Its stable semantic fields are claimId, origin kind, claimantParticipantId, and eventId. This avoids a self-referential semanticDigest and keeps changing session publication metadata out of the permanent claim projection.
- Existing `world.scenes` category-B bits and `world.gsConsumed` may remain as legacy/runtime compatibility projections, but they must agree with the claim registry for all new co-op events. The registry is the authority for claimant/event recovery. The exact projection/migration logic must be specified before implementation.
- In individual Skulltula mode, a later participant's token claim remains personal P-only. The first claim's mode-lock side effect is still a mixed event, but it is not represented as a globally consumed location unless the selected mode is shared.

### 2.2 Legacy imported consumed locations

A pre-co-op save may already have a category-B location bit set. Such a save has no truthful co-op claimant or event ID. Do not fabricate those values or pretend the old reward was a co-op event.

Proposed explicit record variant:

```json
{
  "claimId": "stable-location-id",
  "origin": "legacy-import"
}
```

Rules:

- A `legacy-import` record is created only by a reviewed migration from a source bit that RFC-001/D-031 already classifies as a globally consumed category-B location.
- It has no claimantParticipantId, eventId, epoch, sequence, or personal redo. No personal reward is reconstructed or transferred.
- During D-039 merge, the consumed state is reconciled using the approved field-specific category-B semantics. If any eligible legacy input establishes that the location was already consumed before co-op, the migration must preserve that fact without assigning a claimant.
- Unclassified/U, mechanism-coupled, or ambiguous flags do not become claims through this migration. They remain local under D-025/D-031.
- New co-op claims may never use `legacy-import` to avoid recording their claimant/event identity.

This distinction allows existing saves to preserve known consumed pickups without misrepresenting historical ownership.

### 2.3 Origin-local pending transaction

Add a local-only `player.pendingTransactions` collection (or equivalent private transaction section) for mixed events whose personal effect has been prepared but not yet finalized.

Proposed record:

```json
{
  "eventId": "participant-id:128-bit-random-nonce",
  "originParticipantId": "32-lowercase-hex",
  "sessionEpoch": "opaque-epoch-id",
  "descriptorDigest": "sha256-hex",
  "originPreparedDigest": "sha256-hex",
  "basePlayerRevision": 17,
  "affectedFields": ["progress.rupees"],
  "privateRedo": {
    "operation": "add",
    "field": "progress.rupees",
    "value": 20
  },
  "status": "PREPARED"
}
```

Rules:

- This record is written durably on the origin's device before the primary may commit the shared side.
- The record is local-only and must never be sent to the primary, backup, relay, or another participant. `privateRedo` is illustrative; exact operation encoding must be bounded, typed, and validated against an allow-list of fields/actions.
- The active PlayerState fields affected by the transaction are reserved/hidden until the outcome is resolved. Unrelated PlayerState fields may continue to change and must be preserved when the redo is finalized.
- The record is not ordinary player progress, not a W claim, and not a D-039 merge input. PREPARED alone never proves that either side committed.
- On a proven COMMITTED outcome, the origin applies the private redo and canonical WorldState mirror in one local atomic save. On a proven ABORTED outcome, it discards the redo. If no outcome can be proven, it preserves the evidence and blocks the affected P fields pending the owner-reviewed recovery UX.
- At most one unresolved mixed critical transaction is allowed per participant, bounding private pending storage.
- The supported save-copy operation must refuse while a local PREPARED transaction is unresolved. After finalization, a normal copy regenerates playerId under A4; permanent campaign claim ownership remains attached to the original claimant and is not rewritten to the copied save.

### 2.4 Replication outcome ledger

Add a top-level operational `replication` section (separate from semantic `world` and private `player`) carried in full canonical snapshot payloads.

Proposed shape:

```json
{
  "replication": {
    "schemaVersion": 1,
    "pendingMixedOutcomes": [
      {
        "eventId": "participant-id:128-bit-random-nonce",
        "originParticipantId": "32-lowercase-hex",
        "sessionEpoch": "opaque-epoch-id",
        "sessionSequence": 123,
        "descriptorDigest": "sha256-hex",
        "originPreparedDigest": "sha256-hex",
        "coordinatorTerm": 4,
        "backupAssignmentGeneration": 2,
        "baseSemanticDigest": "sha256-hex",
        "resultingSemanticDigest": "sha256-hex",
        "outcome": "COMMITTED",
        "durabilityMode": "protected",
        "publication": "accepted"
      }
    ]
  }
}
```

Rules:

- It contains transaction identity, digest, sequencing, durability, and publication metadata only. No PlayerState content, private redo, inventory, reward value, key count, or U/T.
- It is excluded from D-059 semantic WorldState digest because it is operational outcome metadata, not campaign semantics. It is included in the exact full-snapshot payload/checkpoint integrity digest. The permanent `world.claims` owner/event identity is included in the semantic WorldState projection; its epoch, sequence, and resulting digest stay only in this ledger.
- It is persisted with primary and backup snapshots and included in every full snapshot while an origin outcome remains unresolved. Asynchronous mirrors may also persist it; they do not become part of the protected commit quorum.
- It remains pinned until the origin confirms that its local P+W finalization was atomically saved (`ORIGIN_FINALIZED`). After acknowledgement it may be compacted from future snapshots. Permanent `world.claims` owner identity remains.
- D-039 does not merge replication metadata as campaign progress. Recovery may inspect and compare independently verified outcome receipts as evidence for resolving local PREPARED records and claim ownership. Conflicting or missing evidence must fail closed, not be interpreted as commitment.
- The relay may keep volatile copies for sequencing/idempotency, but it remains non-durable and is not the source of campaign recovery.

## 3. Versioning and migration implications

These additions change persisted structure, so they require a new `world.schemaVersion` and the corresponding build/compatibility handling. If the private pending-transaction collection changes the `player` structure, its schema version must also advance. The separate replication section needs its own schema version and explicit compatibility gate.

This is a schema change, not an ownership-bit reclassification by itself; therefore it does not automatically require a `maskVersion` increment. However:

- The exact category-B and shared-Skulltula claim catalogue must be stable and versioned.
- Existing consumed category-B W bits must be converted to explicit `legacy-import` claim records only when their source location is individually approved and mapped.
- Unknown or ambiguous flags stay U; never backfill claims by guessing.
- A build that does not understand the new required schema/outcome metadata must fail closed and leave the save untouched under D-007. Do not silently discard the replication ledger or load an incomplete co-op session.
- The schema converter must preserve `player.local`, sibling sections, and all existing save data. Copy semantics for pending transactions/outcome metadata need explicit definition; a copied save regenerates playerId under A4 and must not inherit another participant's pending transaction as if it owned it.

## 4. Recovery rules this metadata enables

1. A category-B claim is committed only when its W claim record and shared event outcome are covered by the applicable D-034/D-070 durable commit path. The owner-only P reward is applied on the origin device from its matching PREPARED record.
2. If the origin misses the commit broadcast, its local eventId can be matched against the replicated outcome ledger or a verified saved mirror. A matching COMMITTED receipt allows one atomic P+W local finalization.
3. An explicit verified ABORTED result permits discarding PREPARED. A timeout, missing ACK, missing relay cache, or absence of a current broadcast is not an abort.
4. A PREPARED record without a matching commit proof never grants the personal reward and never makes the shared location consumed.
5. A shared consumed claim without claimant/event identity is valid only as an explicitly tagged legacy-import seed. A new co-op claim without identity is invalid.
6. Two different claim records for the same claimId—including a legacy-import/co-op-event mismatch—block D-039 acceptance until a specific recovery rule is approved. Do not assume D-060 applies or modify any participant's PlayerState to force agreement.
7. If two independently committed records conflict for the same unique claimId, do not silently discard one owner or pretend both events were a single event. Preserve both proofs and block canonical session acceptance until an explicitly reviewed recovery resolution is applied. D-060's authority is limited to a specific shared field and does not authorize changing either participant's PlayerState.
8. If no surviving durable record proves the outcome, the system cannot recreate it from the volatile relay. Preserve unresolved local evidence and use D-070/D-039 recovery without inventing a result.

## 5. Owner decisions and unresolved schema questions

No owner decision is requested implicitly by this proposal. The following need explicit review before A9 can be applied:

1. Approve or revise the permanent `world.claims` registry and its relationship to existing category-B W bits and `gsConsumed`.
2. Confirm `legacy-import` handling for consumed locations in pre-co-op saves; it intentionally assigns no claimant and no synthetic event.
3. Approve the exact placement/encoding of the private pending transaction (`player.pendingTransactions` vs a dedicated local section), including save-copy behavior and recovery UX when the outcome can never be proven.
4. Approve the top-level `replication` section, its persistence/compatibility requirements, and its exclusion from D-039 semantic merge while still allowing verified outcome evidence to be inspected during recovery.
5. Define stable claimId generation/catalogue and how conflicting claimIds across independently committed histories are resolved without modifying personal data.
6. Finalize payload bounds, descriptor/redo allow-lists, schema versions, digest representations, and exact atomic-write ordering together with RFC-004.
7. Review the interaction with category-B ordinary rupee/ammo/refill durability and confirm no weakening of D-034 is implied.

**No amendment has been applied.** RFC-001 remains at its currently approved version until the owner approves a concrete A9 revision. This proposal does not authorize SaveManager changes, Shipwright/Anchor/HarkinianPad source changes, builds, or protocol implementation.
