# RFC-004 host-only deterministic simulator

This package is a pure-Python (standard library only) executable model for RFC-004 §§10/13. It models abstract Origin, Primary, Backup, Relay, and mirror stores; in-memory durable current/`.prev` slots; PREPARED/candidate/COMMITTED/finalization transitions; an explicitly scheduled message bus; crash/restart; exact promotion; D-039 new-epoch recovery; claim/ledger union; per-origin tombstone watermarks; private resource reservations; and prepared-time rupee reservations.

The implementation modules (`simulator.py` and `scenarios.py`) are stored in a ZIP source bundle represented by four small base64 text parts. The package initializer joins the parts, verifies the bundle's SHA-256 digest and ZIP integrity, and caches the reconstructed archive in the system temporary directory. This avoids depending on a large binary-file upload being transferred intact. No third-party packages are required and no files are written into the repository checkout during normal execution.

To inspect the individual source files manually:

```sh
cat source_bundle.part*.b64 | base64 -d > /tmp/crashsim-source.zip
unzip -l /tmp/crashsim-source.zip
unzip /tmp/crashsim-source.zip -d /tmp/crashsim-source
```

It is deliberately isolated from Shipwright, Anchor, HarkinianPad, production save code, filesystem writers, and network/relay implementations. Durable slots are in-memory abstractions only. A passing run does **not** prove filesystem flush semantics, power-loss durability, gameplay hooks, platform lifecycle, or real networking.

Run from the repository root:

```sh
python3 tools/run_crash_simulator.py
python3 tools/run_crash_simulator.py --json /tmp/crash-simulator-results.json
python3 -m unittest tools.tests.test_crash_simulator -v
```

The scenario matrix includes all 56 named RFC-004 §10.3 case IDs, with D-072/D-073 additions. Each case records actor/store state, outcome/status, conditional-liveness assessment, and deterministic trace. A failing case prints its actor state and trace; `--json` emits the complete per-case reports.

The model keeps liveness conditional: unresolved PREPARED outcomes remain IN_DOUBT until proof is available or the affected participant explicitly abandons after fencing and evidence review. It never invents a commit, abort, reward, key owner, or newer cross-epoch mutable value to make a case pass. D-039 merge behavior not explicitly modeled fails closed rather than guessing.

See [`SIMULATOR_REPORT.md`](../../SIMULATOR_REPORT.md) for measured results and limitations.
