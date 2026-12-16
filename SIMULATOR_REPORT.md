# RFC-004 Host-Only Deterministic Simulator Report

**Date:** 2026-12-15  
**Scope:** RFC-004 §§10 and 13, including D-072/D-073 additions  
**Status:** Complete for the approved host-only simulator task

## Result

The standalone Python simulator is implemented under `tools/crashsim/`.

- **56/56** named RFC-004 §10.3 crash/fault cases pass, including the D-072/D-073 additions.
- **18/18** simulator-specific `unittest` tests pass.
- `py_compile` passes for all simulator, runner, and test modules.
- The simulator uses only the Python standard library.

Run from the repository root:

```sh
python3 tools/run_crash_simulator.py
python3 tools/run_crash_simulator.py --json /tmp/crash-simulator-results.json
python3 -m unittest tools.tests.test_crash_simulator -v
```

The runner reports each RFC case and prints actor state plus a deterministic trace on failure. JSON output includes actor/store state, event outcome, player-facing status, conditional-liveness assessment, trace, and invariant results.

## Owner-run verification — 2026-12-15

After the packaging correction, the owner fast-forwarded the CachyOS checkout to planning-repository main commit `912d093f4a80be6dee3123dd3f7aa78374341a1f` and ran both documented commands. The terminal output confirmed **56/56 RFC scenario cases passed** and **18/18 simulator-specific unit tests passed**. This independently verifies the source-bundle reconstruction and simulator execution on the owner's CachyOS PC.

This does not extend the model's scope or limitations below, and does not constitute a game build, real-save test, filesystem durability test, or authorization for later stages.

## Modeled behavior

The model represents Origin, Primary, Backup, Relay, and mirrors separately. It covers durable current/`.prev` records and torn writes, candidate and COMMITTED records, atomic origin finalization, protected versus degraded commit, ACK loss, delayed/duplicated/reordered messages, relay cache loss, safe H/H+1 promotion, former-primary fencing, D-039 new-epoch recovery, permanent claim-set union, per-origin replay watermarks, bounded tombstone backpressure, private resource reservations, and fixed prepared-time rupee credits.

The test suite also checks refusal paths: PREPARED without commit proof, second unresolved origin event, stale/revoked role actions, mismatched candidate digests, conflicting commit/abandonment evidence, pending evidence hidden by a watermark, unmodeled D-039 field conflicts, invalid duplicate snapshots, and save-copy transfer of private reservations.

## Safety and liveness interpretation

The model checks that a mixed event does not grant its personal PlayerState delta without an exact durable COMMITTED proof; a PREPARED candidate alone never establishes commitment. It checks that shared records contain only the modeled WorldState projection and operational event identity, not private PlayerState redo. It also checks idempotent event retries, no sequence/event substitution during degraded roll-forward, exact backup promotion, no replay below verified origin watermarks, and no silent deletion at the tombstone cap.

Liveness is **conditional**, not unconditional. Progress requires eventual recovery of the evidence/device/network path or explicit abandonment by the affected participant after fencing and evidence review. Until then the safe result may remain `IN_DOUBT` with only the implicated local resource reserved. The simulator reports this condition rather than manufacturing a commit, abort, reward, or owner.

## Explicit limits

This is an **in-memory design model**, not production persistence or protocol code.

- `DurableSlot` models record checksums, current/`.prev` selection, and torn-write fallback. It does not prove file or directory `fsync`, atomic rename, hardware cache behavior, or power-loss durability on any OS.
- The message bus is a deterministic scheduler for injected loss, delay, duplication, and reordering. The 56 named scenarios are targeted cases, not a full combinatorial exploration of every possible interleaving or a real network test.
- D-039 covers claim-set union, unresolved ledger/tombstone carry-over, replay-watermark reconciliation, and explicit D-060 water/age tie-breaking. Other conflicting WorldState fields without a modeled merge rule fail closed; this is not a completed production D-039 merge implementation.
- Canonical JSON + SHA-256 is used by the model. This does not select or audit the production JCS/canonicalization implementation or common SHA-256 provider.
- The provisional 1 MiB ceiling is exercised with synthetic oversize input; finalized worst-case campaign/roster fixtures have not been benchmarked.
- No source repositories were changed, and no Shipwright, Anchor, HarkinianPad, SaveManager, gameplay hooks, wire protocol, live relay, build, platform lifecycle, or real-save testing was performed.
- The pre-existing save-validator test suite was not run as part of this simulator-only task. The 18 tests reported above are specifically `tools.tests.test_crash_simulator`.
- Claude Round 3 did not repeat the original source audit. Source references and moving branch heads must still be reverified before later source-level work.

## Later work remains separately gated

This simulator checkpoint does not authorize TASK-004 Checkpoints 5/6, the gameplay-hook spike, protocol/relay work, common desktop/iOS source selection, platform tests, or production implementation. Those require their own task scope and authorization. A passing simulator is a design-model result, not a substitute for those tests.
