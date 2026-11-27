# Feature RFCs (Request for Comments)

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
| RFC-001 | Persistent WorldState / PlayerState schema and migration | Idea | Define independently serialized save components, field ownership, and compatibility/migration |
| RFC-002 | Session-start world-source selection and propagation | Idea | Select one participant's world snapshot; preserve every recipient's player component |
| RFC-003 | Shared pickup claim ledger and small-key ownership | Idea | Globally consume pickup locations while awarding personal keys/items |
| RFC-004 | Canonical shared-world events, checkpoints, and recovery | Idea | Ordering, idempotency, offline recovery, and no-paid-hosting durability |
| RFC-005 | Shared enemy entities and multiplayer-aware AI | Idea | Stable actor identity, authority, combat and target selection |
| RFC-006 | Shared boss encounters and rewards | Idea | One boss encounter; consistent phases, defeat, and reward distribution |
| RFC-007 | Session-wide SoH / co-op behaviour settings | Idea | Per-feature rule profiles; keep core invariants mandatory |
| RFC-008 | Cross-platform version handshake and self-build workflow | Idea | One compatible release across Apple, Windows, and Linux |

## RFC template

Copy this template for a new proposal.

    # RFC-NNN — Title

    **Status:** Draft
    **Owner approval:** Not requested / Pending / Approved
    **Author/date:**
    **Related decisions:** D-...

    ## Problem
    What user-visible or technical problem does this solve?

    ## Goals
    - ...

    ## Non-goals
    - ...

    ## Current code evidence
    Exact repositories, branches, files, symbols, and source pins inspected.

    ## Proposed design
    Describe data ownership, flow, APIs, authority, persistence, and failure behaviour.

    ## Alternatives considered
    Include simpler options and why they were rejected.

    ## Risks and dependencies
    - ...

    ## Compatibility and migration
    Save schema, protocol version, old saves, platform differences.

    ## Test plan
    List acceptance tests from TEST_MATRIX.md and any new cases.

    ## Open questions
    - ...

    ## Owner decision
    Pending / Approved / Rejected / Needs revision, with date and notes.

    ## Implementation record
    Links to issues, PRs, commits, builds, and test evidence.

## Rules

1. Cite code evidence and exact source revisions; separate verified facts from assumptions.
2. Keep one RFC focused on one architectural decision.
3. Record owner approval explicitly before treating a proposal as a requirement.
4. Update DECISIONS.md, OPEN_QUESTIONS.md, and CONVERSATION_LOG.md when a decision is made.
5. Link implementation PRs and test/build evidence when work begins and completes.
