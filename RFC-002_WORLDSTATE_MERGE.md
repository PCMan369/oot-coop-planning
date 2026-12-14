# RFC-002 — Session-Start WorldState Merge and Joining Confirmation

**Status:** Draft — owner-approved policy decisions recorded in D-039 and D-053–D-059; technical design remains open  
**Date:** 2026-12-13  
**Scope:** Session start/resume reconciliation for vanilla co-op campaigns  
**Related:** D-001, D-010–D-013, D-016–D-023, D-030, D-034, D-039, D-053–D-059; RFC-001; SESSION_STATE_MODEL.md

## 1. Goal

When a campaign starts or resumes, combine the compatible saved WorldState from every participant who intends to join. Preserve the greatest valid shared progress across those saves without selecting one participant's complete snapshot as authoritative.

Each participant keeps their own PlayerState and local U/T data. A participant reviews the proposed result before their local WorldState is replaced.

This RFC describes the intended player-facing behavior and the design constraints for a future implementation. It does not authorize code changes.

## 2. Non-negotiable requirements

1. Ordinary session reconciliation accepts only snapshots belonging to the same compatible campaign. A different campaign identity may contribute only through the separate, explicit cross-campaign merge/import flow in §3; it is never silently treated as the same campaign.
2. Every final participant contributes their compatible saved WorldState. No host, coordinator, newest timestamp, or highest revision selects a winning snapshot.
3. Merge rules are field-specific. Numeric maximum and bitwise OR are not blanket merge rules.
4. Preserve all valid, independently shareable progression, including partial dungeon/story milestones.
5. Never copy another participant's PlayerState, personal reward ownership, or local U/T data.
6. A participant who declines is excluded from the final roster and merge inputs. Recalculate, then obtain fresh acceptance from the remaining participants.
7. Required unresolved conflicts block session startup. Do not silently substitute a snapshot or mutate saves while reconciliation is provisional.
8. Once the final group accepts, back up each target save and apply only the merged WorldState.
9. Anchor is transport/coordination infrastructure, not the durable campaign database or an authoritative source of the pre-session world.
10. The existing split-format SaveManager write refusal must remain intact until a separately authorized split-aware write path exists. This RFC does not authorize Checkpoint 5 or any workaround.

## 3. Compatibility and participation

Before ordinary same-campaign reconciliation, validate at minimum:

- Campaign identity.
- Quest identity (vanilla versus Master Quest).
- World/Player schema compatibility.
- Ownership-mask compatibility.
- Campaign-rule compatibility, including locked campaign settings such as Gold Skulltula mode.
- Multiplayer/game protocol compatibility.

A different campaign identity is not an ordinary compatibility match. It may be included only when a player deliberately starts the cross-campaign merge/import flow, selects the named source and destination campaigns, reads a clear warning that shared progress in the other campaign may change, and explicitly confirms. The destination campaign keeps its identity. Preserve an untouched, separately selectable backup of the pre-merge source campaign/save before applying changes. Do not silently combine unrelated campaign identities.

Quest, schema, mask, campaign-rule, or protocol mismatches remain incompatible with automatic merging unless a separately reviewed compatibility path proves them safe. A lower revision or older checkpoint from the same compatible campaign is not, by itself, a reason to reject a snapshot: it may contain unique valid progress and remains a merge input when that participant is joining.

Campaigns need a human-readable display name in addition to their stable identity. Show source/destination names anywhere a cross-campaign merge is offered.

The final roster is the set of participants who confirm joining. Collection and review are provisional until that set is settled.

## 4. Field-level merge policy

The merge engine must operate on the meaning of each field or related field group, not on the shape or numeric value alone.

| State category | Required behavior |
|---|---|
| Verified monotonic story/unlock milestones | Combine only individually approved monotonic bits/fields. A set/union operation is suitable only where each member independently means that progress has been achieved. |
| Dungeon and story progress | Merge at the smallest independently meaningful, source-verified shared milestone. Do not reduce a partially completed dungeon to one completion boolean. Derive an overall completion summary only where its prerequisites are established. |
| Room/floor exploration | Combine verified discoveries while keeping map/compass ownership personal. |
| Water Temple water level | Shared by the campaign. Treat the known three flags as one mutually exclusive level. Identical levels agree automatically; differing levels require group resolution. Never bitwise-union different levels. |
| Area-specific time/day-night | Players in the same gameplay area share its local time. Different areas may have different local times and retain normal SoH time behavior. If included snapshots disagree about the same area's mutable time state, require group resolution rather than selecting the newest save. |
| Sun's Song | Changes day/night for everyone in the current area; participants in other areas are unaffected. Near-simultaneous activations in one area must become one intended group transition, not cancel or duplicate each other. |
| Campaign age/time travel | One current age for the entire campaign. An age change is a group transition; the intended player-facing flow brings participants together at the Temple of Time. |
| Personal progression and claims | Never merge into WorldState: inventory, currency, health, equipment, keys, personal maps/compasses/boss keys, songs, personal Skulltula claims/tokens, and individually claimable rewards remain with their owner. |
| U/unclassified or unsupported data | Preserve locally; do not infer that it is shared. Unknown fields with no approved merge behavior must not be silently merged. |

### 4.1 Partial dungeon progress

A dungeon may contain several independently meaningful shared milestones. For example, a player may have opened one route or completed one stable mechanism while another player has completed a different route or mechanism. The merge should retain both valid contributions when the underlying fields are confirmed as shared.

The exact milestone map is not yet complete. It must be built from source-verified field behavior. Do not infer that every switch, chest, clear flag, room flag, or actor state is safe to union. D-030 and RFC-001's U/T classifications remain in force.

The v1 schema's optional world completion map and the unresolved R3 completion-versus-reward mapping must be reviewed before treating them as a general dungeon milestone ledger.

### 4.2 Clock and age behavior

D-012 is amended by D-053 and D-054:

- Participants in the same gameplay area share one local time/day-night state.
- Different areas may have different local time states and normal SoH time behavior, including frozen-time areas and areas with different time rates.
- Sun's Song changes day/night in the current area only.
- Do not add a custom background clock, empty-area pause/tick simulation, or special per-area persistence solely for empty areas or between sessions. Retain normal SoH behavior in those cases.
- The definition of a gameplay area (which rooms belong together) and the saved representation of area time are unresolved technical design questions.

D-013 and D-055 keep age campaign-wide. When one participant initiates the age-change flow at the Temple of Time, currently connected participants elsewhere receive a prompt offering a magical teleport to the Temple without normal travel or entrance requirements. Accepting teleports them; declining or not responding leaves them where they are and does not block the campaign-wide transition. Exact prompt presentation and transition timing are technical details.

### 4.3 Mutable conflicts

The following must not be settled by latest save, highest revision, coordinator preference, or whole-snapshot selection:

- Different saved times for the same gameplay area.
- Different campaign ages or time-travel states.
- Different Water Temple levels.
- Other mutable switch/mechanism state once its shared semantics are established.
- Any future active boss/encounter state, which also needs the relevant boss feature design.

Show the competing valid states in the join review. The remaining participants should first try to agree on the resolution. If they cannot agree, the current Anchor session admin makes the final choice for that specific field. Startup remains blocked until the admin resolves it. This limited tie-break role does not make the admin's saved snapshot authoritative or allow them to override the field-specific merge of other valid progress. Any participant may still decline the resulting proposal; apply D-058's exclusion and recalculation flow.

## 5. Reconciliation and consent flow

1. Identify the intended participants and the campaign each intends to join.
2. Collect provisional WorldState snapshots from those participants. Do not collect or apply PlayerState.
3. Validate campaign and protocol compatibility. Mark incompatible snapshots clearly; do not blend them.
4. Calculate a provisional field-specific merge and identify conflicts and the contributors to each progress change.
5. Present each participant with a practical summary of the combined shared progress and required choices.
6. If a participant declines, remove them from the final roster and from the input set. Recalculate from the remaining participants' snapshots and present the revised result again.
7. Every participant still joining must accept the final recalculated result. A participant who already accepted an earlier proposal must review the revised proposal again.
8. Resolve required mutable-state conflicts by group agreement where possible. If the remaining participants cannot agree, the current Anchor session admin makes the final choice for each unresolved field. A conflict awaiting the admin's choice still blocks startup.
9. Every remaining participant reviews and accepts the resulting final proposal. Only after the roster, result, and conflicts are final may the game proceed to backup and application.
10. Before any application, back up each affected participant save. For an explicit cross-campaign merge, also preserve an untouched, separately selectable copy of the original source campaign/save. If reconciliation is cancelled or fails, leave original saves unchanged.

The review should make clear which participant snapshots contributed, which progress was combined, which conflicts were resolved, and what each participant will receive. It should not imply that a contributor or coordinator owns the resulting campaign state.

## 6. Revision and provenance

D-059 defines the required semantics:

- Revision identifies an accepted campaign-state generation, not a progress score.
- If all input WorldStates have identical semantic content, retain the highest input revision.
- If the inputs differ semantically and reconciliation is accepted, assign highest input revision plus one. Reject integer overflow.
- sourcePlayerId identifies the participant who coordinated or published the accepted revision. It does not identify an authoritative input.
- Keep contributor provenance separate: each included participant, their input revision and content identity, the merge-policy version, and the resulting semantic content digest.
- Each participant should independently calculate or verify the same deterministic merged result digest before accepting it.

The exact persisted provenance structure and digest canonicalization remain to be specified. Semantic comparison must exclude publication-only metadata such as sourcePlayerId and updatedAt; otherwise the same WorldState could appear different solely because it was published by another client.

## 7. PlayerState and local-data protection

For every accepting participant:

- Preserve their entire PlayerState.
- Preserve their local U/T data.
- Apply only the merged WorldState.
- Preserve a recoverable backup before changing their save.
- For a cross-campaign merge/import, retain a separate untouched campaign backup that remains available after the normal rollback window.
- Verify the result before committing it.

A participant who declines or is excluded must have no save changes. A cancelled or failed reconciliation must leave all original saves intact.

## 8. Relationship to Anchor and SaveManager

Anchor can carry participant snapshots, compatibility information, proposals, acceptance messages, and result digests. It must not select a winning pre-session WorldState. The coordinator organizes the exchange but has no special authority over a participant's stored progression.

The existing Anchor team-state path sends and applies a whole SaveContext and is not suitable as the D-039 WorldState-only reconciliation path. A dedicated protocol is required before this feature can be implemented.

Anchor remains a temporary relay. Persisted participant saves remain the durable campaign data.

The current SaveManager recognizes split-format files but deliberately refuses legacy writes to those slots. Actual application of a merged WorldState therefore depends on a separately authorized split-aware persistence path. Do not bypass that guard, write legacy data beside split sections, or claim D-039 persistence is implemented before the write path is approved and tested.

## 9. Suggested implementation sequence (not authorized)

1. Complete the field-level merge table, area-clock design, partial dungeon milestone mapping, and unresolved compatibility/UX decisions.
2. Implement and test a pure host-only merge engine over validated WorldState snapshots.
3. Design a dedicated Anchor exchange protocol for the snapshot and result exchange.
4. Integrate the join preview, conflict resolution, participant exclusion, and individual acceptance flow.
5. Separately authorize and implement safe persistent WorldState application, coordinated with the split-save writer work.

Each stage requires its own owner authorization. This RFC is design-only and does not authorize any Shipwright source edits, merge engine, Anchor protocol changes, SaveManager writes, full-game builds, Checkpoint 5, merge, or pull request.

## 10. Acceptance test requirements

Before the pure merge engine can be accepted, test at minimum:

- Order independence: participant input order does not change the semantic result or digest.
- Partial progress: different participants' separately completed shared dungeon milestones are retained.
- Monotonic fields: only approved monotonic fields are combined.
- Mutable conflict: same-area clock, Water Temple level, and age disagreements are surfaced.
- Different areas: separate area clocks are not incorrectly combined into one global clock.
- Sun's Song: one area's activation does not affect another area.
- Campaign compatibility: campaign, quest, schema, mask, campaign-rule, and protocol mismatches are rejected from automatic merging.
- Consent: a decline removes the contributor, causes recalculation, and requires fresh acceptance from all remaining participants.
- Startup gate: unresolved required conflicts prevent startup and leave all saves untouched.
- Preservation: every target's PlayerState and local U/T data remain byte-identical.
- Revision: identical semantic inputs retain the highest revision; differing inputs create a new generation; overflow is refused.
- Provenance: contributors and their input identities are recorded; sourcePlayerId does not imply authority.
- Determinism: every client obtains the same canonical semantic result digest.
- Failure safety: cancellation, invalid input, or failed verification leaves all local saves untouched.

## 11. Open design work

The following technical work remains before runtime implementation:

1. Define gameplay-area boundaries and map rooms/scenes to stable area identities.
2. Decide how area-local time is represented and reconciled without adding an empty-area background clock or special off-session clock persistence.
3. Define near-simultaneous Sun's Song arbitration.
4. Complete the source-verified partial dungeon/story milestone map, including the relationship between dungeon completion and individual reward claims.
5. Complete merge rules for other mutable shared mechanisms and defer active boss state to the relevant boss design.
6. Specify contributor provenance storage, semantic comparison, and canonical result digest.
7. Specify the technical representation of campaign display names and the retained cross-campaign backup, including collision handling and restore tests.
8. Define exact compatibility checks for quest/schema/mask/rules/protocol versions. A lower revision from the same compatible campaign must remain eligible; offline participants contribute only when they return and join a later reconciliation.
