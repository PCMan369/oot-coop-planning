# D-039 — Field-Specific WorldState Merge Contract

**Status:** Paper-only technical contract, prepared 2026-12-15. Consolidates existing owner decisions; it creates no new D-### decision and authorizes no implementation.  
**Authority:** D-039 and D-053–D-073 in `DECISIONS.md`; approved ownership rules in `RFC-001_SAVE_SCHEMA.md`; claim/outcome direction in `RFC-001_AMENDMENT_PROPOSAL_A9_CLAIM_OWNERSHIP_AND_OUTCOMES.md`.  
**Related design:** `RFC-002_WORLDSTATE_MERGE.md`, `RFC-004_SHARED_EVENTS_CHECKPOINTS.md`, `SESSION_STATE_MODEL.md`.

## 1. Purpose and boundary

This document consolidates the D-039 rules into an implementation-facing contract for ordinary same-campaign session start/resume and for the D-070 verified-checkpoint fallback. It makes explicit which data can be unioned, which fields need a group decision, which data must remain local, and which inputs must stop reconciliation.

It is design only. It does not authorize a merge engine, SaveManager writes, TASK-004 Checkpoints 5/6, Shipwright or Anchor changes, a wire protocol, builds, runtime tests, merge, or PR. The existing split-format SaveManager write refusal remains in force.

**Core rule:** merge every final participant's compatible WorldState by field meaning. No participant's whole save, timestamp, revision, host role, or coordinator role wins. Never use blanket numeric maximum or bitwise OR.

## 2. Input eligibility and roster

1. Collect a provisional snapshot from every intended participant. The final roster is the set of participants who accept the final proposal.
2. Ordinary reconciliation requires the same stable `campaign.id`, quest identity, compatible WorldState/PlayerState schema versions, ownership-mask versions, locked campaign rules (including Skulltula mode), and multiplayer protocol/compatibility fingerprint. A lower revision alone does not make a compatible snapshot ineligible.
3. A different campaign identity is rejected by ordinary reconciliation. Cross-campaign import is a separate explicit D-062 flow: name source and destination, warn, require confirmation, and retain an untouched, separately selectable source backup.
4. A participant who declines is removed from the roster and all merge inputs. Recompute the result without them and obtain fresh acceptance from every participant still joining, including anyone who accepted the earlier proposal.
5. A valid current save is the participant's semantic WorldState input. A valid `.prev` is used through the approved recovery chain when the current save is invalid/unavailable; it is not automatically treated as a second, independent participant. The append-only claim registry and operational outcome evidence have the additional recovery rules in §5.
6. Do not modify any local save during collection, compatibility checks, provisional merge, conflict resolution, decline, cancellation, or failed verification.

## 3. Field-by-field merge contract

| Field / data | Classification | D-039 operation | Conflict / safety rule |
|---|---|---|---|
| `sceneFlags[].rooms`, `sceneFlags[].floors` | Approved monotonic W discovery | Set union of the approved discovery bits | No personal map/compass is granted. Do not extend this rule to other scene flags. |
| `worldMapAreaData` | Traced W arrival/discovery | Set union | This is the specifically traced world-map arrival/discovery field. |
| `infTable[26]` dungeon-entrance discovery | Approved W | Set union | The related `sohStats` discovery statistics remain personal. |
| Other individually named/traced monotonic W story/unlock bits | W only when explicitly listed as approved | Union only the named milestones/bits whose meaning is permanently achieved | No blanket union of an entire word or unnamed bits. If a W field lacks a reviewed rule, stop/fail closed rather than infer one. |
| `world.completion.milestones` | Semantic W ledger, D-064 | Set union of stable, approved milestone IDs only | ID catalogue and source-event proof are incomplete. An ID is mergeable only after its event is verified as shared and monotonic. No raw blue-warp, switch, or clear-flag union; no unapproved legacy conversion. |
| Approved category-B globally consumed pickup locations | W | Union explicit location-consumption evidence | Only individually classified, mechanism-independent locations. Other chest/collect flags remain U. Permanent identity rules are in §4. |
| Gold Skulltula locations | Campaign rule + personal token count | Shared mode: union global consumed locations. Individual mode: each participant's claim remains P-only. | `skulltulaMode` must match; it locks after the first claim. Token count remains personal in both modes. Never turn individual-mode claims into global consumption. |
| Water Temple level (F1/F2/F3) | W, one mutually exclusive state | Decode to one semantic level; equal values agree | Different valid levels require group agreement, then D-060 admin tie-break. Never OR the flags. Invalid/contradictory legacy encoding must not be silently normalized; complete its source-backed decoder/migration rule before implementation. |
| Campaign age (`linkAge`) | Campaign-wide mutable W | Equal values agree | Disagreement is a required mutable conflict: group agreement, then D-060 admin tie-break. No latest-save/revision winner. |
| Active area clocks (`world.areaClocks`) | Proposed area-specific mutable W | Keep distinct occupied `areaId` entries independently; same-area equal times agree | Same-area disagreement is a required conflict under D-060. Never compare values from different areas or choose numeric max. Drop clocks for unoccupied areas. The complete `areaId` map and final schema/resume encoding are still open gates (§7). |
| Sun's Song | Area-scoped shared transition | One idempotent transition for the current area; coalesce/ignore duplicate near-simultaneous activation while active | Other areas are unaffected. This is event behavior, not a separate global clock value. |
| `nightFlag` | Derived value | Recompute from each area's accepted `dayTime` | Never independently merge it. |
| `dayTime` legacy scalar | Historical v1 shape superseded by D-053 | Do not use as a campaign-wide progress score or fallback winner for the area-clock model | Convert only through a reviewed schema migration to area clocks; do not merge by maximum. |
| `totalDays` | Existing v1 W representation; meaning unresolved under D-067 | No approved D-039 merge operator in this checkpoint | Do not use for area-clock calculations. Preserve v1 representation until schema/mask placement is reviewed. If compatible inputs disagree, block automatic reconciliation rather than choose a value. |
| All other `swch` bits | U, except the specific Water Temple bits and Forest Temple T bit | Preserve in each participant's local section; do not merge | No word-level sharing or inferred exceptions. |
| All `clear` bits | U | Preserve locally; do not merge | They are not uniformly monotonic. |
| `sceneFlags[].unk`, unclassified chest/collect flags, `randomizerInf`, other unnamed bits/fields | U unless a later versioned review classifies them | Preserve verbatim per participant; never merge | Unknown or newly introduced required W data is a compatibility/fail-closed condition, not an invitation to drop or guess. |
| P data and individually claimable A rewards | P | No merge; retain each recipient's existing value and claims | Includes inventory, health, currency, keys, equipment, songs, maps, compasses, boss keys, personal rewards, personal Skulltula claims/tokens, and personal statistics. |
| T data and device/local metadata | T/local | No merge; retain each recipient's existing value | Never broadcast or replace from another participant. |

### 3.1 Exact ownership boundaries

- **Category A:** individually claimable rewards are personal. Their claim bits stay in each participant's PlayerState, so another participant can claim their own reward. A location whose flag also drives a world mechanism remains U until that coupling is resolved.
- **Category B:** globally consumed ordinary pickups are W only for individually classified locations that are not mechanism-coupled. The location is consumed globally; the award (including rupees, ammunition, refills, or a small key) remains with its actual claimant. Spending a small key is a separate atomic personal debit plus shared door event.
- **Category C:** follow the campaign's locked Skulltula mode as described above. Shared mode consumes the location globally; individual mode leaves location claims personal.
- **Category U:** trade chains, shops, merchants, scrubs, chest games, carpenter keys, RandomizerInf entries, unclassified locations, and mechanism-coupled flags stay local. An unknown location is never defaulted to globally consumed.
- The Forest Temple `swch` bit 0x1B is T, not W. Only the Water Temple F1/F2/F3 switch state is approved as shared among the persisted switch bits.

### 3.2 Water Temple decoder guard

The Water Temple water-level flags encode one state, not three independently monotonic facts. Decode the stored flags into a semantic level before comparing participants. Do not infer a level from whichever participant has a newer revision or from the actor's runtime flag-priority behavior. A valid encoding must resolve to one level using a documented legacy/runtime decoder; absent or contradictory encodings need a reviewed normalization rule. Until that rule and its compatibility behavior are recorded, those cases are not eligible for automatic merge.

## 4. Permanent shared claims

The A9/D-072 registry is for globally consumed shared locations: category-B locations, Skulltula locations in shared mode, and any future location explicitly approved as a shared consumed claim.

- A stable location `claimId` can hold multiple distinct claimant/event records.
- Canonical co-op identity is the exact tuple `(claimId, claimantParticipantId, eventId)`. Union records and deduplicate only exact tuples.
- Two distinct identities for the same location are retained; they do not create a D-060 conflict. The location remains consumed, while each claimant retains only their own reward in their own PlayerState.
- A `legacy-import` record establishes known pre-co-op consumption but has no truthful claimant or event ID. Preserve the marker; never invent those IDs. A later co-op record may coexist with it.
- Do not synthesize personal rewards from a legacy marker, and do not copy them from a different participant.
- The registry's semantic projection is included in the D-059 WorldState semantic digest. Its exact JSON encoding, stable `claimId` catalogue, and consistency projection to legacy category-B bits/`gsConsumed` remain A9 work.
- A category-A personal claim is not inserted into this global consumed registry. Individual-mode Skulltula claims remain personal too.

Legacy-import markers may be created only by a reviewed mapping from source bits already classified as category B. U, mechanism-coupled, and ambiguous legacy bits never seed claims.

## 5. Operational event evidence is merged separately from semantic progress

Ordinary D-039 must also carry unresolved critical-event evidence from every eligible compatible participant's valid current and `.prev` saves, as required by D-072. This is a recovery overlay, not a WorldState merge rule.

1. Union/deduplicate ledger records by stable `eventId`. Preserve original origin participant, campaign-scoped origin event sequence, source session epoch/sequence, descriptor/base/result digests, term/assignment identity, durability status, and terminal/pending outcome. Never relabel an old event as belonging to the new epoch.
2. Exact duplicate evidence may deduplicate. If the same event identity has contradictory descriptors, base/result identities, source epoch/sequence, or terminal outcomes, stop and inspect the evidence; do not choose the most advanced-looking status.
3. Include valid current and `.prev` records in the evidence pass. A pending record found in one copy cannot be hidden by a higher terminal watermark found in another. A pending event at/below a reported watermark, a duplicate origin sequence assigned to different events, or contradictory commit/abandonment evidence is a fail-closed recovery condition.
4. `originEventSequence` is monotonic for `(campaignId, originParticipantId)` across session epochs. `terminalThroughOriginEventSequence` advances only through a contiguous prefix of terminal events. Preserve out-of-order terminal/tombstone records above the watermark, with the original event identity.
5. The provisional out-of-order cap is 256 records per origin/campaign. Never delete or expire tombstones to fit the cap. When a hole prevents safe compaction at the cap, backpressure that origin's new critical prepares; unrelated participants/local-only play need not stop. If recovered evidence already exceeds the bound or cannot be reconciled, preserve it and block new critical work pending safe resolution.
6. `replication.pendingPrimaryCandidate` is a primary-local durable candidate, not a replicated authority token. A PREPARED candidate alone is not commitment. After the old term is fenced/restarted, the former primary may present the record as evidence only; it cannot resume, finalize, publish, or replay under the old term.
7. `replication.pendingCriticalEvents` is the generic ledger for W-only and mixed critical events. It contains identity/status/digest/durability metadata only. Private PlayerState redo remains on the origin and is never copied into WorldState or the replicated ledger.
8. An unprovable pending outcome remains IN_DOUBT. The affected participant may explicitly abandon only after the old term is fenced, available origin/primary/backup/mirror/current/.prev evidence has been inspected, the consequence is presented, and the participant confirms. Persist and carry an `ABANDONED_UNPROVEN` tombstone. Reserve only the exact affected local resource. Do not invent a generic key debit/refund or reverse a shared effect.
9. A revoked backup's old assignment cannot ACK as a live role. Its exact durable COMMITTED record can remain evidence and may support promotion only with D-073's exact identity/chain proof after the former primary is fenced. Fence the old backup assignment before primary-only degraded finalization. A restarted former primary's candidate is evidence only.
10. Operational replication records are included in full-payload integrity/checkpoint verification but excluded from D-059's semantic WorldState digest. The permanent `world.claims` set is semantic and is included.

The precise A9 record serialization, schema versions, compatibility fingerprint, and save/copy/migration layout remain technical work. Missing, conflicting, or unverified evidence never becomes a synthetic commit or abort.

## 6. Reconciliation order and consent

1. Freeze the intended participant roster and collect/validate compatible snapshots without modifying saves.
2. Build the semantic WorldState result using §§3–4; collect the separate operational evidence set using §5.
3. Calculate the deterministic semantic result and provenance. Present contributors, combined progression, personal/WorldState boundary, and each required mutable conflict.
4. Resolve mutable conflicts by agreement among remaining participants. If they cannot agree, the current Anchor session admin chooses the value for that specific declared mutable field under D-060. This does not give the admin whole-save authority or permit discarding valid monotonic progress.
5. If any participant declines, remove them and their inputs, recalculate everything (including conflicts, provenance, and revision), and obtain fresh acceptance from all remaining participants.
6. Do not start the session while a required conflict, evidence contradiction, or compatibility issue remains unresolved.
7. Only after final acceptance, back up each accepting participant's save, apply only the accepted WorldState/operational recovery metadata allowed by the final schema, verify, then commit. Preserve each participant's entire PlayerState and local U/T. A declined participant's save is untouched.

### 6.1 D-059 revision and provenance

- If all input WorldStates have identical semantic content, retain the highest input revision.
- If semantic inputs differ and the merge is accepted, use highest input revision plus one; refuse integer overflow.
- Revision is a generation, never a progress score. Never select a winning save by revision or timestamp.
- `sourcePlayerId` identifies the participant who coordinated/published the accepted revision, not an authoritative input.
- Contributor provenance records every included participant, their input revision/content identity, merge-policy version, and resulting semantic digest.
- The semantic digest uses a documented canonical representation, includes permanent `world.claims` identities, and excludes publication metadata (`sourcePlayerId`, `updatedAt`) and the operational replication ledger. Each payload's integrity digest remains a local check for that exact payload; cross-device payload hashes need not match.

## 7. D-070 recovery relationship

For coordinator-outage recovery, first use the best verifiable durable checkpoint available. Compare checkpoint identities only within the same `sessionEpoch`; the identity is `(campaignId, sessionEpoch, compatibilityFingerprint, sessionSequence, semanticDigest)`. Sequence values from different epochs are incomparable. Do not require different devices' serialized payload hashes to match.

Roll mutable shared fields back to the last checkpoint whose semantic identity is proven. Then merge additional valid monotonic shared progress from every eligible compatible participant using this contract. If no common checkpoint can be established, use all-participant field-specific D-039 reconciliation. Resolve remaining declared mutable conflicts through D-060 and start a new epoch. Never refill a lost active relay cache from a participant's local snapshot.

## 8. Hard blockers before a production merge engine

The field semantics above are settled where an owner decision and source-backed field rule exist. The following are still technical gates; this document does not pretend they are complete:

1. **Stable claim catalogue and A9 encoding:** finish stable `claimId` IDs, legacy-import source mapping, `world.claims`/legacy projection consistency, exact JSON encoding, schema versions, compatibility fingerprint, and copy/migration behavior.
2. **Semantic completion catalogue:** finish the source-backed per-dungeon/per-puzzle milestone list, proving event identity, permanence, reset behavior, and reward coupling. Until then, only approved existing W fields and already-approved semantic IDs merge. D-066 keeps ambiguous legacy flags local; any later converter must be reviewed/versioned per dungeon.
3. **Area map and area-clock schema:** finish every scene/room-instance `areaId`, reachable alternate-header TIME_SETTINGS audit, grouped-area rate compatibility, occupied-area resume/cleanup, and the `world.areaClocks` schema/version bump. Do not use historical scalar `dayTime` to bypass this work.
4. **Day-counter schema:** decide the long-term `totalDays` placement while preserving v1 until reviewed. `bgsDayCount` remains personal; neither counter substitutes for per-area clocks.
5. **Other mutable fields:** only Water Temple level, campaign age, and same-area clock values currently have explicit mutable conflict policy. Other switch/clear and mechanism-coupled fields remain U/local until individually audited and approved. D-060 cannot make an unknown field shareable.
6. **Evidence integrity and bounds:** finalize A9 serialization, outcome-state transition validation, watermark/tombstone reconciliation, maximum payload sizing, and canonical digest implementation before protocol work.
7. **Cross-platform and persistence prerequisites:** reverify moving source pins; complete TASK-004 Checkpoints 5/6 and real platform flush/recovery evidence before D-039 is allowed to apply merged state through SaveManager. Current code deliberately refuses split-format legacy writes.

## 9. Acceptance tests for a later pure merge engine

At minimum:
- input-order independence for semantic result, revision, provenance ordering, and digest;
- exact union of approved rooms/floors, world-map discoveries, dungeon entrance discoveries, and explicit B claims only;
- duplicate claim exact-identity dedup, distinct-claimant coexistence for one location, and legacy-import marker preservation;
- shared versus individual Skulltula mode behavior, with mode mismatch rejected;
- approved semantic milestone union and refusal to infer from ambiguous legacy blue-warp/switch/clear flags;
- Water Temple exclusive-state conflict, age conflict, same-area clock conflict, and independent clocks in different areas;
- no numeric/time/revision whole-snapshot winner;
- current/.prev operational-evidence union, pending-vs-watermark contradiction, exact event identity conflict, cross-epoch sequence incomparability, tombstone cap/backpressure, and primary-candidate evidence-only handling;
- participant-selected abandonment and exact resource reservation, without automatic key refund or synthetic event outcome;
- decline/recalculate/re-consent behavior and unresolved-conflict startup gate;
- campaign/quest/schema/mask/rule/protocol compatibility rejection;
- PlayerState, personal claims, U/T, and sibling/local metadata unchanged for every participant;
- D-059 revision/provenance/digest behavior including claim identity;
- cancellation, invalid input, or failed verification leaves all participant saves unchanged.

## 10. Next sequence

This paper checkpoint consolidates D-039's known field semantics. It does not make the merge engine implementation-ready; the gates in §8 remain. The existing roadmap sequence remains: first complete TASK-004 Checkpoints 5/6 (durable split-save writer and recovery), then the smallest gameplay-hook spike, then the dedicated network/relay and fixed-primary prototype, with D-039 merge-engine work following the required schema/source prerequisites. Each is a separate task and needs its own explicit owner authorization.
