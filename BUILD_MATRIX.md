# Supported Platforms and Free Build Strategy

## Confirmed target matrix

| Target | Architecture | Primary build path | Notes |
|---|---|---|---|
| Windows | x86_64 | Local self-build; standard GitHub runner for CI where useful | Desktop users build their own copy |
| CachyOS | x86_64 | Local self-build | First Linux validation environment |
| Linux generally | x86_64 initially | Common CMake/Ninja build, with distro-specific dependency instructions | Prefer broad Linux support where it does not add major maintenance burden |
| macOS Intel | x86_64 | Native local build; optional standard macOS CI | Must remain compatible with the same multiplayer revision |
| macOS Apple Silicon | arm64 | Native local build; optional standard macOS CI | Must remain compatible with Intel Mac build |
| iOS | arm64 | Existing HarkinianPad/Xcode path; free local or eligible public-repo CI | Mobile distribution/signing path is separate |
| iPadOS | arm64 | Existing HarkinianPad/Xcode path; free local or eligible public-repo CI | Mobile distribution/signing path is separate |

Consoles are not current targets.

## Rules for version parity

A multiplayer release should have one canonical source tag/commit and an embedded compatibility identity. At minimum, track:

- `game_build_id` — exact shared Shipwright/co-op source revision or release ID.
- `network_protocol_version` — packet and handshake compatibility.
- `campaign_save_schema_version` — serialized shared-world data compatibility.
- `player_save_schema_version` — personal profile compatibility.

All clients in a session must match the required compatibility set. Platform-specific builds are not expected to be byte-identical, but they must be produced from the same compatible multiplayer release. Do not rely solely on a friendly app version string.

## Shared clock detector portability gate

The proposed room-clock observer is common Shipwright gameplay code, not a per-platform service. It must use the live SoH scene/room command path and ordinary game state; it must not depend on OS timers, wall-clock time, UIKit/AppKit/Win32/POSIX APIs, SDL timing, or a background worker. The same event interpretation must be compiled from the same compatible Shipwright revision on desktop and HarkinianPad.

Compile/validation targets are the confirmed matrix above: Windows x86_64, Linux x86_64 (CachyOS first), macOS x86_64 and arm64, and iOS/iPadOS arm64. The owner-tested CachyOS and Intel macOS results are useful prior evidence, but they do not qualify the other targets or prove the new co-op feature works on them. The current project matrix does not establish Linux ARM as a required target.

Anchor transport and iOS app suspension/foreground/reconnect are a separate validation gate; a platform-neutral local detector alone does not establish reliable iOS multiplayer synchronization.

Step 2 source review confirms the maintained HarkinianPad SDL path pauses audio/configures frame readiness during backgrounding, keeps pumping lifecycle events through WindowIsFrameReady(), and resumes controller/audio handling on foreground. HarkinianPad's Simulator lifecycle cycles are recorded, but its physical-device M6b lifecycle/persistence gate remains open. No Anchor multiplayer/reconnect test on a physical iPhone or iPad is recorded. The common Anchor networking files were byte-identical between the HarkinianPad-pinned Shipwright source and the owner-tested desktop revision; that is source parity, not platform runtime certification.

The current Anchor client only requests team state on a fresh connection or save load. A foreground return with a surviving TCP socket does not explicitly resync. RFC-002 Step 3 now proposes an explicit resync request on every foreground return, even when the TCP socket survives, followed by a fenced canonical snapshot and ordered catch-up. Before shared clocks are implemented, the Step 3 proposal requires foreground snapshot resynchronization, session/connection generations, a sequence/watermark fence, stale-queue rejection, and safe resolution of unacknowledged critical events. D-068 also requires app backgrounding to retain logical-area occupancy, unexpected transport loss to retain it only for a reconnect grace period, and explicit area/session leave to release it immediately. A returning client must reconcile to current area state; never add wall-clock catch-up. Do not assume a suspended iOS process continues to run its network thread. Grace-period duration and expiry/reconnect race handling are still open.

## Free-only CI approach

- Do not use the GitHub ARM64 Linux runner as a required job; the owner previously could not get ARM64 runners to start.
- Prefer standard x86_64 `ubuntu-latest` and `windows-latest` jobs for routine compile checks.
- Use normal standard macOS runners only when useful and available, or build on the owner's Intel Mac. Apple Silicon can be validated on a native arm64 Mac when available.
- Use standard runners only. Do not use larger GitHub runners or paid external CI services.
- Keep build artifacts out of the family distribution flow for desktop; CI can compile/test without becoming the way family members receive the app.
- A public GitHub repository is the simplest way to keep standard GitHub-hosted runner usage free. GitHub's current documentation states standard GitHub-hosted runners are free for public repositories; larger runners are billed. See [billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage) and [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing).
- If private repositories are preferred, configure billing safeguards and keep CI minimal; do not assume private hosted CI is unlimited or free after included usage.

## Desktop self-build experience

Preferred end-user flow:

1. Open a simple `START-HERE.html` or GitHub Pages page.
2. Choose Windows, macOS, or Linux.
3. Download/run the appropriate build script from the same tagged release.
4. The script checks prerequisites, fetches the pinned source/submodules, configures the correct platform, compiles locally, and prints where the app was created.
5. The script reports clear errors and links to troubleshooting instead of silently attempting unsupported setup.

An HTML page cannot compile a native program by itself. It should be the launcher/instruction page for signed-off platform scripts (`.ps1` for Windows and `.sh` for macOS/Linux), not a replacement for them.

Do not make a prebuilt desktop executable the required family install method. Build outputs may still be used internally for validation.

## Current build-related repository facts

- `PCMan369/harkinianpad` contains `scripts/build-ios.sh`, which builds an unsigned iOS device `.app` from pinned source inputs.
- The owner-confirmed active HarkinianPad branch is `codemagic/anchor-ios-unsigned-ipa`; use its `harkinianpad-anchor-ios-unsigned-ipa` workflow for the unsigned IPA path. Its configuration also contains a separate symbol-check workflow.
- The `codemagic/anchor-ios-symbol-check` workflow compiles the unsigned app and verifies Anchor/SDL2_net symbols; it explicitly does not package or upload an IPA. Do not confuse it with the active IPA workflow.
- GitHub Actions workflow `.github/workflows/ios-build.yml` exists in HarkinianPad and uses a standard `macos-15` runner.
- The owner is not paying for Codemagic or any other build provider; future plans must have a free local/public-repo path.

## Owner-verified local platform baseline — 2026-12-13

- Shipwright `task-004-split-save` at `477696e33992be6fd1ae50c1c72e47cd55c8d488` was built, linked and launched by the owner on CachyOS x86_64 and Intel macOS x86_64.
- A basic existing-Anchor synchronization smoke test between those two builds was reported successful. This is not exhaustive platform certification and does not verify D-039's shared-world merge.
- On Intel macOS, AppleClang 21.0.0.21000101, CMake 4.4.5 and Ninja 1.13.2 were used. Link warnings showed Homebrew dylibs built for macOS 14.0/26.0 while the executable targeted 10.15; local launch succeeded, but older-OS compatibility remains unverified.
- Windows, Apple Silicon macOS, iOS and iPadOS are still not verified by this test record. The release matrix above remains unchanged because no tagged co-op release / protocol / save-schema compatibility identity has been validated.

See [TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md](TASK-004_CHECKPOINT4_OWNER_VERIFICATION.md) for the evidence and limits.
