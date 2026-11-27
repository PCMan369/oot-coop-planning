# Build History

Record each meaningful local or CI build attempt. This is an evidence log, not a list of planned builds. Never mark a build successful based only on a workflow definition or a compile-symbol scan.

## Required fields for each entry

- Date and time (include timezone where known)
- Repository and branch
- Commit SHA
- Pinned Shipwright, libultraship, Anchor, and relevant dependency revisions
- Target OS, architecture, and device/simulator
- Toolchain / SDK / Xcode / compiler versions
- Workflow or exact local command
- Result: passed / failed / cancelled / incomplete
- What was actually verified (compile, link, package, launch, network join, gameplay test)
- Logs/artifacts and troubleshooting entry links

## Initial baseline — 2026-11-27

### BH-000 — iOS Anchor build workflows inspected; active IPA path clarified

| Field | Evidence |
|---|---|
| Repository | PCMan369/harkinianpad |
| Diagnostic branch inspected | codemagic/anchor-ios-symbol-check |
| Active owner-confirmed branch | codemagic/anchor-ios-unsigned-ipa |
| Diagnostic-branch commit at audit | 7b1f5f4abf72d060adb5d137692ab57b497fd4da |
| Active unsigned-IPA branch commit at audit | e0d0b63e59340627034c7ae11ae8e840a30bed34 |
| Shipwright pin | PCMan369/Shipwright@ad4168a4e46be941e51965c6b9ad7ad891310030 |
| libultraship pin | chrissotraidis/libultraship@3aef4880ed40ad6f5a080c78b41da2c957cd3cfd |
| Build target | iOS arm64 device .app |
| Build environment in workflow | Codemagic Mac mini M2, Xcode 26.3 |
| Diagnostic workflow purpose | Unsigned compile plus Anchor / SDL2_net symbol and local-network-permission checks |
| Active IPA workflow | harkinianpad-anchor-ios-unsigned-ipa in codemagic/anchor-ios-unsigned-ipa; compiles, packages and audits an unsigned IPA |
| IPA packaging | Not performed by the symbol-check workflow; performed by the separate owner-used unsigned-IPA workflow |
| Result status | Workflow definition inspected; do not record as a passing build until the actual build log/result is attached |
| Evidence | codemagic.yaml on the branch; see REPO_MAP.md |

This entry records inspected workflow configuration and the owner's clarification of the active workflow. It does not identify or validate a specific Codemagic run; attach a run ID/log before recording a particular build result.

## Build entries

Add one entry per relevant build attempt. A suggested compact format:

    ### BH-NNN — Short description

    - Date:
    - Repository / branch / commit:
    - Source pins:
    - Platform / architecture / device:
    - Toolchain:
    - Command / workflow:
    - Result:
    - Verified:
    - Not verified:
    - Logs / artifacts:
    - Related troubleshooting:

## Release matrix

| Multiplayer build ID | Windows x64 | Linux x64 | macOS Intel | macOS Apple Silicon | iOS | iPadOS | Cross-platform session |
|---|---|---|---|---|---|---|---|
| No co-op release validated yet | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded | Not recorded |

Update this matrix only when evidence exists for the exact compatible source/protocol/save-schema identity.
