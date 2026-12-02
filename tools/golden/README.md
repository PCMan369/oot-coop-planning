# Golden vectors (TASK-004 checkpoint 2)

Language-neutral test data the future C++ codec must reproduce. **Generated** by `python3 tools/make_golden.py`
(`--check` fails when stale); never edit by hand. `manifest.json` lists every vector with SHA-256 hashes, the mask
table hash and, per accepted vector, the exact `Split` parameters and the expected startup metadata.

- **Encoding (canonical JSON):** sorted keys, separators `,` and `:`, UTF-8, non-ASCII not escaped, no trailing newline. All vectors are float-free, so no number-formatting rule is needed. Section keys are always sorted (RFC-001 A1).
- **Accepted vectors:** `<id>.legacy.json` (a legacy container) and `<id>.split.json` (the RFC-001 s2 layout produced by `Split` + `rfc_layout.to_rfc` with the manifest `params`). Both directions must match byte-for-byte: legacy -> split, and split -> legacy.
- **Refusal vectors:** `<id>.input.json` with `operation` `split` or `recombine` and an `expect` code: `unsupported_file_type` (speedrun, rando, preset, spoiler, bad `fileType`, ambiguous legacy), `version`, `inconsistent` (A5: `base` beside `world`/`player`), `damaged` (including A1 `baseSection` violations and fail-closed mapper errors), `ownership`, `split_error`. The input must be refused with that code and never modified.
- **Origins:** `synthetic` (generated from `tools/ootsplit/fixtures.py`) and `sanitized-real` (`real-a`, `real-b`: real saves passed through `ootsplit/sanitize.py`, owner-reviewed and approved 2026-12-01; the real saves themselves are never committed). The sanitized-real legacy files are fixed inputs whose SHA-256 is pinned in `golden.REAL_FIXTURES`; the generator never rewrites them and refuses if they change, and `verify_dir()` enforces the same pins independently of `manifest.json` (a legacy file edited together with its split, manifest hashes and expectedMeta is still rejected).
