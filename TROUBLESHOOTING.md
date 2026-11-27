# Troubleshooting Journal

Keep repeatable setup/build/runtime problems here so future ChatGPT and Claude sessions do not repeat the same investigation. Clearly distinguish user-reported symptoms, inspected configuration, reproduced failures, and verified fixes.

## Entry format

    ### TS-NNN — Short title

    - First seen:
    - Status: Reported / Under investigation / Reproduced / Workaround verified / Fixed
    - Environment:
    - Symptom:
    - Evidence:
    - Likely cause:
    - Workaround or fix:
    - Verification:
    - Related build entry / commits:

## Initial entries — 2026-11-27

### TS-001 — GitHub-hosted ARM64 runners did not start reliably for this project

- **Status:** User-reported constraint; exact failing runner logs are not in this planning repository.
- **Environment:** Previous GitHub Actions ARM64 runner attempts.
- **Symptom:** The owner could not get ARM64 runners to start.
- **Workaround / planning rule:** Do not make GitHub ARM64 runners a required job. Prefer standard x86_64 runners and local/native architecture builds. Revisit only if a concrete, free, reliable path is demonstrated.
- **Verification needed:** If ARM64 CI is reconsidered, first test a minimal no-op workflow and capture its exact runner error before changing project CI.

### TS-002 — Anchor symbol-check workflow is not an IPA packaging workflow

- **Status:** Verified by workflow configuration inspection; not a build failure.
- **Environment:** PCMan369/harkinianpad, branch codemagic/anchor-ios-symbol-check.
- **Symptom / confusion:** A successful run of the symbol-check workflow would produce an unsigned app and diagnostic symbol logs, not an installable IPA artifact.
- **Evidence:** The codemagic.yaml workflow explicitly states that no IPA is packaged or uploaded after symbol verification.
- **Resolution:** Use the separate unsigned-IPA workflow or deliberately add packaging/artifact steps to a future workflow. Do not infer IPA availability from a successful compile/symbol check.
- **Related build record:** BH-000 in BUILD_HISTORY.md.

### TS-003 — Anchor server memory is not durable campaign storage

- **Status:** Verified by source inspection; architectural hazard rather than a user-facing bug report.
- **Environment:** garrettjoecox/anchor server.
- **Evidence:** Current room/team state lives in memory; inactive rooms are cleaned up after the configured inactivity timeout (five minutes in the inspected source). Team packet queue is bounded.
- **Resolution / planning rule:** Never treat the current Anchor relay's RAM state as the only copy of campaign progress. Design persistent WorldState saves/checkpoints and restart/reconnect recovery. See SESSION_STATE_MODEL.md.
