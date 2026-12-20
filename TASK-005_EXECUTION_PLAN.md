# TASK-005 — Enemy AI Development and Verification Process

**Status: PROCESS PLAN — owner-approved workflow under D-077 (2026-12-20). The read-only source audit is authorized to begin. No Enemy AI implementation, protocol change, build, or runtime test has started or is authorized by this plan alone.**

## 1. Working agreement

The owner selected this division of work for TASK-005:

1. **ChatGPT implements.** ChatGPT is the primary builder: source changes, focused tests, implementation notes, and local build/test commands.
2. **Claude independently reviews.** Claude receives a frozen exact commit and reviews the design, source diff, and evidence. Claude does not become the implementation owner and does not silently edit the source.
3. **ChatGPT verifies Claude's conclusions.** Each finding is checked against the exact source revision, task requirements, and available test evidence. ChatGPT identifies valid findings, false positives, duplicate findings, and out-of-scope suggestions.
4. **ChatGPT makes justified fixes.** Confirmed in-scope defects are fixed in small changes. The exact revised source is then rechecked and the relevant tests are rerun.
5. **Build and runtime testing follow review/fix stabilization.** Compile/build and two-client runtime tests use a pinned exact revision, not an evolving working tree.

ChatGPT may use local static checks and host-side tools where available. The configured Shipwright build, legally held game data, two-client runtime, and any device-specific checks live in the owner's environment; for those, ChatGPT will provide exact commands and interpret the returned output. Do not claim a local build or runtime pass without the owner's actual result.

## 2. Source baseline and preliminary facts

Live GitHub refs were checked on 2026-12-20. They must be re-verified immediately before selecting the implementation branch:

| Component | Ref inspected | Exact revision | Role / note |
|---|---|---|---|
| Shipwright accepted C5 branch | `task-004-split-save` | `ba543490519985e9929ac0e6e6f8bb104ea96de8` | Accepted C5 code to preserve; current branch head at check time. |
| Shipwright Anchor/iOS source line | `anchor-ios-networking` | `ad4168a4e46be941e51965c6b9ad7ad891310030` | HarkinianPad's current Shipwright source pin; do not assume this branch includes C5. |
| Shipwright development branch | `develop` | `a353b6e7ceaf7e48e2b06ffda58a871ddffbb2ef` | Alternate moving branch; not selected as the task base. |
| HarkinianPad active unsigned-IPA branch | `codemagic/anchor-ios-unsigned-ipa` | `e0d0b63e59340627034c7ae11ae8e840a30bed34` | Its `sources.lock.json` pins Shipwright `ad4168a4...`, libultraship `3aef4880...`, and Torch `2ab12fe...`. |
| libultraship HarkinianPad pin | `codex/sdl2-scene-window-ownership` | `3aef4880ed40ad6f5a080c78b41da2c957cd3cfd` | Exact dependency pin in the HarkinianPad lock file. |
| Anchor relay | `main` | `55971905898c5716d9e14896034b02d676eeda36` | Current generic relay branch at check time. |

The provisional preferred implementation base is a **new task-specific branch from accepted C5 SHA `ba54349`**, so C5 changes are retained. The branch name candidate is `task-005-shared-enemy-ai`. This is not yet created or frozen: the source audit must confirm the base and compare the relevant Anchor/network integration. HarkinianPad currently pins the older `ad4168a` source line; mobile validation is deferred under D-076, so do not claim this first desktop slice is mobile-compatible. Revisit the HarkinianPad pin before later cross-platform validation.

The inspected Shipwright Anchor/iOS tree contains 227 ordinary `ovl_En_*` actor implementation files and a separate Anchor packet/network layer. No enemy type or synchronization design is selected yet. The actor count is an inventory fact, not evidence that those actors are suitable candidates.

References:
- [Shipwright C5 accepted revision](https://github.com/PCMan369/Shipwright/tree/ba543490519985e9929ac0e6e6f8bb104ea96de8)
- [Shipwright Anchor/iOS source line](https://github.com/PCMan369/Shipwright/tree/ad4168a4e46be941e51965c6b9ad7ad891310030)
- [HarkinianPad active build branch](https://github.com/PCMan369/harkinianpad/tree/codemagic/anchor-ios-unsigned-ipa)
- [HarkinianPad source lock](https://github.com/PCMan369/harkinianpad/blob/codemagic/anchor-ios-unsigned-ipa/sources.lock.json)
- [libultraship pinned revision](https://github.com/chrissotraidis/libultraship/tree/3aef4880ed40ad6f5a080c78b41da2c957cd3cfd)
- [Anchor relay](https://github.com/garrettjoecox/anchor/tree/55971905898c5716d9e14896034b02d676eeda36)

## 3. Phase A — read-only source audit and vertical-slice design

**Owner approval already given:** begin Enemy AI planning and source discovery. This phase is read-only.

ChatGPT will:

- Re-verify branch heads, submodule pins, HarkinianPad lock pins, and working-tree state.
- Trace the current player update path, Anchor message framing/dispatch, packet handlers, queue/ownership model, and game-thread handoff.
- Trace one or more candidate ordinary-enemy actor lifecycles: spawn, actor identity, update/AI, collision, damage, health, death/drop, scene unload, and respawn.
- Determine what local AI simulation already does and which state must be authoritative/shared. Do not assume clients should run independent authoritative AI or that every animation/position update should be networked.
- Check whether an existing hook can identify a damage event reliably and how duplicate, delayed, stale-area, and out-of-order messages could be rejected.
- Identify whether enemy state can be session-only for the first vertical slice. Do not add save persistence or depend on normal split-save runtime writes while C6 is deferred.
- Propose the simplest repeatable two-client setup using existing debug/warp features. Check how two instances can use separate config/save directories and non-conflicting network endpoints.

**Audit deliverable:** a short source map with exact file paths and line/function references, candidate enemy comparison, selected first enemy/scene recommendation, authority/event flow, thread-safety notes, minimal message/state contract, and explicit out-of-scope list.

**Design exit gate:** the owner reviews the exact first vertical-slice scope and source base before implementation begins.

## 4. Phase B — ChatGPT implementation

After the design is approved:

- Create the task-specific branch from the approved exact base; never work directly on `develop`, `anchor-ios-networking`, or the accepted C5 branch.
- Implement one thin end-to-end slice. Keep changes limited to the selected actor(s), shared event/packet path, the smallest required state store, and focused tests.
- Make each commit small and buildable where practical. Separate identity/lifecycle plumbing from damage/death behavior if that makes review clearer.
- Prefer event-driven state changes over per-frame actor replication unless source evidence proves continuous replication is necessary.
- Keep authoritative shared state separate from local visuals, local prediction, player inventory, and personal rewards.
- Avoid adding a broad actor framework, debug dashboard, general relay redesign, or new test framework for the first slice.
- Add focused tests for identity, duplicate event rejection, stale session/area rejection, state transitions, and actor removal/re-entry wherever logic can be tested without the game.
- Record what cannot be host-tested and why.

Implementation is not considered complete merely because it compiles. The feature must have an observable two-client proof.

## 5. Phase C — Claude independent review

Once the first implementation slice is stable, ChatGPT freezes an exact commit and prepares a review packet containing:

- Owner-approved task scope and acceptance criteria.
- Exact source base and implementation SHA.
- Full diff and changed-file list.
- A concise architecture/authority/event-flow explanation.
- Relevant source references and assumptions.
- Tests/builds run, exact commands, outputs, and anything not run.
- Specific questions about correctness, race conditions, thread safety, actor lifecycle, and compatibility.

Claude reviews the frozen revision independently. Claude's role is review only: no branch changes, commits, or implementation edits.

Review checklist:

- One logical enemy identity per intended spawn.
- Spawn/despawn, death, and area unload/re-entry behavior is coherent.
- One attack/event is applied at most once; duplicate/retry handling is explicit.
- Stale or out-of-area events cannot damage a different/new enemy instance.
- Game state is mutated on the correct thread; network callbacks do not touch live actor state unsafely.
- Late entrants receive the current state without spawning duplicates.
- Player-owned inventory/rewards are not copied or duplicated.
- Existing single-player enemy behavior remains intact.
- No hidden dependency on C6, migration, or normal split-save runtime writes.
- Scope, source pins, and platform claims are accurate.

## 6. Phase D — ChatGPT review of Claude's findings and fixes

ChatGPT will not accept Claude's review as automatically correct. For every finding:

1. Locate the claimed code and verify it exists in the reviewed SHA.
2. Trace the relevant caller/callee and state transition.
3. Compare the finding against the approved design and existing source behavior.
4. Reproduce with a focused test where practical, or explain the direct source-level proof when it is deterministic.
5. Classify it as **confirmed blocker**, **confirmed non-blocking issue**, **false positive**, **duplicate**, or **out of scope / deferred**.
6. Fix confirmed in-scope issues. Do not silently adopt a scope expansion or change an owner decision.
7. Add/adjust regression coverage for every confirmed fix.

After fixes, run the focused checks again and produce a response table mapping each Claude finding to the evidence and disposition. Request a second Claude pass only when a fix materially changes architecture, concurrency, message semantics, or another reviewed safety property; avoid endless review loops for trivial mechanical edits.

**Review exit gate:** no unresolved critical/high-severity in-scope findings. Lower-severity and out-of-scope items may be accepted/deferred with explicit owner-visible rationale.

## 7. Phase E — build and compile verification

Builds happen only after the reviewed/fixed source is frozen at an exact SHA:

1. **Fast checks during implementation:** format/static checks and targeted compilation of changed translation units; run focused host tests after each logical change.
2. **Formal targeted compile:** compile all changed C/C++ units plus directly affected headers/callers using the actual CMake compile database. Preserve exact output and compiler versions.
3. **Formal full build/link:** run the existing Linux CMake/Ninja build at the final reviewed SHA. Reuse the chosen full checkout/build directory. Do not create duplicate trees unless technically required.
4. **Regression gate:** rerun focused tests and the relevant existing test suite at the final SHA. Check the source working tree and submodules remain at the recorded pins.

Build pass criteria: every required command exits successfully, the expected executable is produced/linked, and there are no unexplained compile/link failures. Warnings are recorded and assessed rather than hidden.

The configured local build and legally held game assets are in the owner's environment. ChatGPT supplies commands and evaluates the logs; the owner runs the actual local build and returns its output. No build result is claimed before that output is available.

## 8. Phase F — runtime and two-client testing

Runtime tests begin only after the reviewed build succeeds. Start with a single-player sanity check, then two isolated clients using separate profiles/saves and the same exact build revision.

Minimum first-slice test matrix:

| ID | Scenario | Required observation |
|---|---|---|
| EAI-01 | Baseline single-player encounter | Selected enemy behaves normally with co-op inactive. |
| EAI-02 | Two clients enter the same area | Both represent the same logical enemy instance; no duplicate spawn. |
| EAI-03 | Client A hits the enemy once | Both clients show one consistent health change. |
| EAI-04 | Repeated/near-simultaneous hit events | The authoritative result is applied once per accepted event; retry/duplicate traffic does not double-apply. |
| EAI-05 | Enemy death | Both clients agree on death and despawn; no local respawn while the shared encounter remains active. |
| EAI-06 | Client B enters after the encounter starts | B receives current enemy state without creating a second enemy. |
| EAI-07 | Leave and re-enter the area | The enemy follows the approved respawn/defeat lifecycle; no duplicate or unintended resurrection. |
| EAI-08 | Scene unload/transition during an active encounter | No stale actor reference, crash, or event applied to a later actor reusing the slot. |

Keep the initial runtime set to two clients and one enemy/area. Four-player, broad enemy catalogues, long soak tests, mobile lifecycle, relay restart/recovery, and exhaustive packet-loss/failure campaigns are later milestones unless a concrete blocker requires one.

Runtime setup must use separate save/config directories and avoid any risk to normal saves. The test plan should use a repeatable spawn/warp route and an enemy that does not force unresolved reward ownership into the first slice; if drops are unavoidable, explicitly verify no duplicated personal reward.

## 9. Phase G — acceptance and handoff

ChatGPT prepares a final TASK-005 evidence packet with:

- Exact source SHA and branch.
- Changed-file summary and architecture flow.
- Claude review findings and ChatGPT's verified dispositions.
- Final targeted compile and full build results.
- EAI-01 through EAI-08 results, with skipped cases clearly marked.
- Known limitations, deferred issues, and any follow-on task proposals.

The owner makes the acceptance decision. Acceptance of the first vertical slice does not automatically authorize broad enemy coverage, bosses, persistent enemy state, relay redesign, or C6.

## 10. Major approval gates and stop conditions

| Gate | Required decision | What remains blocked until then |
|---|---|---|
| G0 — process plan | This execution workflow is approved under D-077. | Does not authorize source edits. |
| G1 — audit/design | Owner approves the selected enemy, area, authority model, message/state contract, source base, and first-slice acceptance criteria. | Implementation/source edits. |
| G2 — implementation | Owner approves the bounded implementation scope on the named branch/SHA. | Broader source changes or scope expansion. |
| G3 — review/fix | Claude review is complete; ChatGPT has verified findings and applied justified fixes. | Formal full build/runtime test. |
| G4 — build | Owner approves the exact frozen SHA and build scope. | Runtime launch/two-client test. |
| G5 — runtime | Owner approves exact binary, isolated profiles, and runtime scenarios after build success. | Broader testing or acceptance. |
| G6 — feature acceptance | Owner reviews final evidence and accepts the first slice. | Expanding to more enemy types/bosses. |

Routine commands inside an approved stage do not require repeated confirmation. Ask again only when the source SHA, scope, risk, platform, or major stage changes.

Stop and return to the owner when:

- A correct implementation appears to require changing an approved owner decision or entering C6.
- Enemy progress needs durable split-format runtime writes or migration.
- The current network/thread model cannot safely support the proposed event path without broader architecture work.
- A test could endanger real saves or normal user data.
- A Claude finding points outside the approved task scope.
- A platform claim would exceed the tested target.

## 11. Explicit exclusions

- C6 recovery, durability certification, atomic split-copy, erase/concurrency, and failure-injection campaign.
- Normal split-format runtime writes and legacy-to-split migration.
- iOS/iPadOS build/runtime qualification during this task's first slice.
- Bosses, minibosses, shared dungeon mechanics, shared clock, broad D-039 merge implementation, and production failover.
- Full-network protocol redesign or Anchor relay rewrite.
- Four-player and exhaustive chaos testing before the first two-client vertical slice works.

These exclusions reflect D-076 and are not permanently canceled work.