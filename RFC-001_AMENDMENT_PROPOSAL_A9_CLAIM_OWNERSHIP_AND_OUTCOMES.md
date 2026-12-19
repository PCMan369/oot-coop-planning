# RFC-001 Amendment Proposal A9 — Claim Ownership and Mixed-Event Recovery Metadata

**Status:** Owner-approved design direction (D-072/D-073); technical amendment proposal, not finalized or applied to RFC-001  
**Date:** 2026-12-14  
**Related:** D-004, D-010, D-025, D-031, D-034, D-039, D-059, D-069, D-070, D-071; RFC-004 §§3.2, 5.1, 8.3, 10

## Approval boundary — read before using this proposal

**Approved intent (D-072/D-073):** the owner approved the A9 design direction for permanent shared claim identities, origin-local prepared transaction evidence, a generic replicated critical-outcome ledger (including W-only events), bounded unresolved-outcome tombstones, explicit schema/compatibility gates, and fixed prepared-time rupee redo, including the specific policy corrections recorded in D-072/D-073.

**Not approved as implementation:** the exact field encoding, serialized shape, schema/version numbers, compatibility negotiation, migration/conversion rules, storage layout, bounds where still open, and concrete save-write/recovery mechanics remain technical finalization work. No save-code, gameplay, protocol, relay, build, or runtime implementation is authorized by this proposal. RFC-001 remains unchanged until a concrete amendment is separately reviewed and approved.

The word “approved” in this document refers only to the design intent listed above—not to this proposal's exact JSON examples or every technical detail below.

## 1. Purpose

Claude's D-071 review identified a recovery gap: a shared location can be durably recorded as consumed while the participant's personal reward is still represented only by a local PREPARED transaction. If the origin misses the commit notice and the primary/backup later become unavailable, a bare consumed bit does not prove who owns the personal side or whether the corresponding event committed.

This proposal adds the minimum durable identity needed to recover that relationship without copying PlayerState between participants:

1. A permanent claim record for each new co-op globally consumed location.
2. A private, origin-local PREPARED transaction record for mixed PlayerState + WorldState events.
3. A separate replication outcome ledger, included in full WorldState snapshots, that allows the origin's event to be proven after a missed broadcast/reconnect.

The proposal does **not** change the WorldState/PlayerState ownership boundary or D-039 merge authority. D-034 and D-070 remain in force with only the narrow D-072 in-flight backup-loss/promotion rules. It does not authorize implementation.

## 2. Proposed schema additions

D-072 (2026-12-15) approves the A9 schema direction, with the additional requirements in §6 below. Exact encoding, schema versions, migration, and compatibility behavior still require technical finalization before implementation; RFC-001 is not silently changed by this proposal.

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
- A `claimId` identifies one location, not one exclusive claimant record. It may contain several distinct claimant/event identities when separate histories durably claimed the same location before reconciliation. D-039 unions these records and deduplicates exact full identities only; distinct records coexist and do not block merge. A `legacy-import` seed may coexist with one or more co-op records and its provenance must be preserved. The location remains consumed; each personal reward remains with its actual claimant. This is not a D-060 conflict and must not be resolved by choosing or erasing a claimant.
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
  "originEventSequence": 128,
  "sessionEpoch": "opaque-epoch-id",
  "descriptorDigest": "sha256-hex",
  "originPreparedDigest": "sha256-hex",
  "basePlayerRevision": 17,
  "affectedFields": ["progress.rupees"],
  "privateRedo": {
    "operation": "credit-fixed",
    "field": "progress.rupees",
    "requestedAmount": 20,
    "appliedAmount": 9,
    "walletValueAtPrepare": 90,
    "walletCapacityAtPrepare": 99
  },
  "status": "PREPARED"
}
```

Rules:

- This record is written durably on the origin's device before the primary may commit the shared side. Allocate originEventSequence atomically with this PREPARED record; it is monotonic within (campaignId, originParticipantId) and does not reset when sessionEpoch changes.
- The record is local-only and must never be sent to the primary, backup, relay, or another participant. `privateRedo` is illustrative; exact operation encoding must be bounded, typed, and validated against an allow-list of fields/actions.
- Reserve only the exact amount/item/resource implicated by the pending transaction. Do not lock an entire numeric field such as all rupees or all keys. Unrelated PlayerState fields and unaffected quantities remain available where the event semantics permit; event-specific handling for an unresolved key debit/refund is not inferred by this generic record.
- The record is not ordinary player progress, not a W claim, and not a D-039 merge input. PREPARED alone never proves that either side committed.
- For a rupee credit, PREPARED stores a fixed appliedAmount = min(requestedAmount, max(0, walletCapacityAtPrepare - walletValueAtPrepare)). Replay applies this exact amount once and never recalculates it from the later wallet balance. Reserve headroom for the fixed amount; other credits must respect that reservation, and capacity changes that could invalidate it wait until the event resolves. Overflow beyond the prepared amount is discarded, not queued.
- On a proven COMMITTED outcome, the origin applies the private redo and canonical WorldState mirror in one local atomic save. On a proven ABORTED outcome, it discards the redo. If no outcome can be proven, it preserves the evidence and reserves only the exact implicated amount/item/resource pending evidence recovery or the D-072 explicit abandonment UX; unrelated amounts and fields remain available.
- At most one unresolved mixed critical transaction is allowed per participant, bounding private pending storage.
- The supported save-copy operation must refuse while a local PREPARED transaction is unresolved. After finalization, a normal copy regenerates playerId under A4; permanent campaign claim ownership remains attached to the original claimant and is not rewritten to the copied save.

### 2.4 Replication outcome ledger

Add a top-level operational `replication` section (separate from semantic `world` and private `player`) carried in full canonical snapshot payloads. D-072 requires a generic `pendingCriticalEvents` ledger for all unresolved critical shared events, including W-only and mixed events. The primary-only candidate slot `pendingPrimaryCandidate` is durable only on the primary; it is not copied as a primary-role record to mirrors.

The following is the updated conceptual shape (exact final encoding remains technical work):

```json
{
  "replication": {
    "schemaVersion": 1,
    "pendingCriticalEvents": [
      {
        "eventId": "participant-id:128-bit-random-nonce",
        "originParticipantId": "32-lowercase-hex",
        "originEventSequence": 128,
        "sourceSessionEpoch": "opaque-source-epoch-id",
        "sessionSequence": 123,
        "coordinatorTerm": 4,
        "backupAssignmentGeneration": 2,
        "descriptorDigest": "sha256-hex",
        "baseSemanticDigest": "sha256-hex",
        "resultingSemanticDigest": "sha256-hex",
        "primaryStatus": "COMMITTED",
        "backupStatus": "COMMITTED",
        "outcome": "COMMITTED",
        "durabilityMode": "protected",
        "publication": "accepted"
      }
    ],
    "originTerminalStates": [
      {
        "originParticipantId": "32-lowercase-hex",
        "terminalThroughOriginEventSequence": 127,
        "outOfOrderTerminalRecords": [
          {
            "originEventSequence": 128,
            "eventId": "participant-id:128-bit-random-nonce",
            "sourceSessionEpoch": "opaque-epoch-id",
            "sourceSessionSequence": 123,
            "outcome": "ABANDONED_UNPROVEN"
          }
        ]
      }
    ],
    "pendingMixedOutcomes": [
      "optional mixed-event subset/view of pendingCriticalEvents"
    ]
  }
}
```

The primary's separate durable `pendingPrimaryCandidate` contains the exact immutable candidate snapshot/staging data and its event/base/result/term identity. It must be recoverable after a primary crash. It is not a volatile pointer and is not replicated as if another participant held the primary role.

Rules:

- It contains transaction identity, digest, sequencing, durability, and publication metadata only. No PlayerState content, private redo, inventory, reward value, key count, or U/T.
- It is excluded from D-059 semantic WorldState digest because it is operational outcome metadata, not campaign semantics. It is included in the exact full-snapshot payload/checkpoint integrity digest. The permanent `world.claims` owner/event identity is included in the semantic WorldState projection; its epoch, sequence, and resulting digest stay only in this ledger.
- The generic ledger and per-origin terminal watermarks/out-of-order terminal records are persisted with primary and backup snapshots and carried through ordinary D-039 recovery. Asynchronous mirrors may also persist them; they do not become part of the protected commit quorum. Terminal summaries contain event identity/status only, never PlayerState values or private redo.
- Mixed P+W records remain pinned until the origin confirms that its local P+W finalization was atomically saved (`ORIGIN_FINALIZED`). W-only records remain until their terminal outcome and applicable recovery/retention condition is definite. After safe compaction, permanent `world.claims` owner identity remains.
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
6. Multiple distinct claim records for the same claimId—including a legacy-import seed plus co-op-event record—are retained as a set. D-039 unions the set and deduplicates exact identities only; this does not block acceptance. Do not assume D-060 applies or modify any participant's PlayerState to force a single claimant.
7. If no surviving durable record proves the outcome, the system cannot recreate it from the volatile relay. Preserve unresolved local evidence and use D-070/D-039 recovery without inventing a result. If it remains unprovable after fencing and inspection of all available evidence, apply only the D-072 participant-selected `ABANDONED_UNPROVEN` tombstone procedure; do not silently discard or automatically resolve it.

## 5. Owner decisions and unresolved schema questions

The owner choices in this historical list were resolved by D-072. Remaining technical work is summarized in §6.5; this list is retained as review history, not as a statement that the decisions are still pending:

1. Approve or revise the permanent `world.claims` registry and its relationship to existing category-B W bits and `gsConsumed`.
2. Confirm `legacy-import` handling for consumed locations in pre-co-op saves; it intentionally assigns no claimant and no synthetic event.
3. Approve the exact placement/encoding of the private pending transaction (`player.pendingTransactions` vs a dedicated local section), including save-copy behavior and recovery UX when the outcome can never be proven.
4. Approve the top-level `replication` section, its persistence/compatibility requirements, and its exclusion from D-039 semantic merge while still allowing verified outcome evidence to be inspected during recovery.
5. Define stable claimId generation/catalogue and how conflicting claimIds across independently committed histories are resolved without modifying personal data.
6. Finalize payload bounds, descriptor/redo allow-lists, schema versions, digest representations, and exact atomic-write ordering together with RFC-004.
7. Review the interaction with category-B ordinary rupee/ammo/refill durability and confirm no weakening of D-034 is implied.

**No amendment has been applied.** RFC-001 remains at its currently approved version until the owner approves a concrete A9 revision. This proposal does not authorize SaveManager changes, Shipwright/Anchor/HarkinianPad source changes, builds, or protocol implementation.

## 6. D-072 owner-approved schema direction and R2 corrections — 2026-12-15

D-072 approves A9's schema direction, subject to the exact field encoding, versioning, migrations, compatibility rules, and save-write semantics being finalized before implementation. This section supersedes conflicting statements in §§2.1–2.4, §4, and §5. RFC-001's implemented/approved schema is not silently rewritten by this proposal; this remains the versioned A9 amendment path.

### 6.1 Permanent claims are a set, not a unique record per location

The collection may contain multiple claimant/event records for one stable `claimId`. Exact identity is `(claimId, claimantParticipantId, eventId)`; D-039 set-unions records and deduplicates exact identities only. Distinct records for one location are retained and do not block merge. Any valid co-op record or explicit legacy-import seed establishes that the location is globally consumed.

A legacy-import record remains tagged provenance with no fabricated claimantParticipantId or eventId. A co-op claim may coexist with it; do not erase the seed when adding claimant/event identity. Each participant retains only their own earned personal reward in their local PlayerState. This replaces §4.6's former rule that conflicting claims for one claimId block D-039.

Conceptually, the collection is grouped by location but stores a set of claim records, for example:

```json
{
  "claimId": "stable-location-id",
  "claims": [
    {
      "origin": "legacy-import",
      "claimantParticipantId": null,
      "eventId": null
    },
    {
      "origin": "coop-event",
      "claimantParticipantId": "32-lowercase-hex",
      "eventId": "participant-id:128-bit-random-nonce"
    }
  ]
}
```

This is illustrative shape only; canonical JSON layout and stable claim catalogue are still technical decisions.

### 6.2 Primary candidate and generic critical-event ledger

Add the following schema concepts:

- `replication.pendingPrimaryCandidate`: primary-local durable record for its one in-flight canonical candidate. It includes immutable eventId/origin, source sessionEpoch/sessionSequence, coordinator term and backup-assignment generation, descriptor digest, base semantic digest, resulting semantic digest, and the complete candidate WorldState or exact bounded durable staging representation. The primary must be able to recover and verify the exact candidate after a crash; a volatile pointer is insufficient.
- `replication.pendingCriticalEvents`: durable operational ledger for all unresolved critical shared events, including W-only and mixed P+W outcomes. Each record contains stable event/source identity, event descriptor digest, base/result digests, coordinator/assignment identity, primary/backup durable status, and terminal/pending outcome state.
- `pendingMixedOutcomes` may remain as a subset/view for mixed outcomes, but it cannot be the only replicated ledger.
- The origin-private PREPARED record remains the only place for private PlayerState redo. The candidate and replicated ledger must never contain the private P value/delta.

Operational outcome records are excluded from the D-059 semantic WorldState digest. Permanent `world.claims` identities are included in the semantic projection.

### 6.3 Ordinary D-039 recovery carries unresolved operational evidence

Every ordinary D-039 start/recovery unions eligible unresolved critical-event evidence from compatible current and valid `.prev` saves, not only a special D-070 recovery path. Deduplicate by stable event identity and preserve the original source epoch, sequence, event ID, descriptor/base/result digests, and status when carrying records into a new epoch. The ledger is operational recovery evidence, not campaign progress; it remains until origin finalization or explicit abandonment.

The private PlayerState redo stays on the originating participant. D-039 may merge the shared WorldState and operational evidence, but it never copies that private delta to another player or treats the coordinator's save as authoritative.

### 6.4 Explicit abandonment, origin watermarks, and bounded tombstones

After fencing the old epoch and examining all available origin, primary, backup, mirror, current, .prev, and eligible D-039 evidence, the affected participant may explicitly abandon an event that remains unprovable. Show the consequence and require an explicit choice. Persist an ABANDONED_UNPROVEN tombstone keyed by original event identity, source epoch/sequence, and the origin's monotonic originEventSequence; carry replay-protection state across later sessions.

Each origin sequence is allocated atomically with its durable PREPARED record and scoped to (campaignId, originParticipantId), remaining monotonic across all session epochs for that campaign/participant. Maintain terminalThroughOriginEventSequence, advancing only across a contiguous prefix where every allocated event is terminal (committed, explicitly aborted, or explicitly abandoned). Keep out-of-order terminal/abandonment records above the watermark, with a provisional cap of 256 per origin/campaign.

If an unresolved sequence prevents the prefix from advancing and the out-of-order set reaches the cap, do not discard or expire a tombstone. Backpressure that origin's new critical-event preparation until the gap resolves or the watermark advances. Unrelated participants and local-only play need not stop. D-039 must detect pending evidence that conflicts with a reported watermark rather than letting a larger watermark hide it. A late event at or below a verified watermark is stale and must never auto-replay; contradictory newly discovered evidence requires explicit reconciliation.

While an event is unresolved, reserve only its exact affected amount/item/resource rather than locking the full PlayerState field. Do not invent a generic small-key debit/refund or shared-world rollback rule. Those consequences need event-specific policy; absent such a policy, only the implicated resource remains reserved.

### 6.5 Versioning and remaining A9 work

The owner-approved direction still requires explicit finalization of:
- `world.schemaVersion`, private-player schema version as needed, and replication-ledger schema version;
- exact serialized record shapes and bounded sizes;
- stable claimId catalogue and conversion of only individually mapped legacy consumed flags into explicit legacy-import seeds;
- compatibility fingerprint and fail-closed behavior for readers that do not understand mandatory outcome metadata;
- deterministic D-039 union/recovery semantics, origin-sequence/watermark validation, bounded tombstone compaction, and the event-specific consequences of explicit abandonment;
- fixed prepared-time rupee-credit calculation and reservation behavior, including wallet-capacity changes;
- migration/copy behavior that preserves local sections and never transfers another participant's pending private transaction.

D-072 and D-073 resolve the policy questions that previously blocked A9: multiple claimants are retained; legacy provenance remains; the primary candidate slot and generic outcome ledger are required; unresolved records survive ordinary D-039; unprovable records may be explicitly abandoned with bounded tombstone compaction; and rupee redo uses a fixed prepared-time capped amount. These are approved design directions, not implemented save fields.

No SaveManager changes, Shipwright/Anchor/HarkinianPad changes, builds, or protocol implementation are authorized by this amendment proposal.


### 6.6 D-073 Round 3 owner-approved corrections

- A revoked backup's previously durable, verified COMMITTED event record remains usable as exact-event recovery/promotion evidence, even though its old assignment cannot ACK or act as a live role. Promotion requires the full captured event/epoch/sequence/descriptor/base/result/term/assignment identity and exact chain proof after the former primary is fenced.
- The primary must fence/revoke the old backup assignment before primary-only degraded finalization. A crash after fencing but before finalization leaves an unresolved event unless a matching durable backup COMMITTED record or other valid proof exists.
- A fenced former primary's pendingPrimaryCandidate is evidence only after restart; it cannot resume, finalize, publish, or replay under the old term.
- The origin-private PREPARED record carries a monotonic per-campaign/per-origin originEventSequence. Replication metadata carries the corresponding terminal-through watermark and bounded out-of-order terminal/tombstone records. The provisional out-of-order cap is 256 per origin/campaign; reaching it without safe compaction blocks new critical prepares from that origin rather than deleting evidence.
- Rupee-credit private redo persists the fixed capped amount computed at PREPARED time, reserves wallet headroom, and never recomputes the amount on replay.
- These are owner-approved design directions; exact schema serialization, compatibility/versioning, migration, bounds, and cross-platform tests remain technical work. No save code is authorized by A9.