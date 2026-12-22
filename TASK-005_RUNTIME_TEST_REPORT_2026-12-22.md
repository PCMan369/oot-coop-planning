# TASK-005 — Tektite corrective candidate runtime test report

**Date:** 2026-12-22  
**Shipwright repository:** `PCMan369/Shipwright`  
**Branch:** `task-005-tektite-corrections`  
**Exact tested commit:** `b68a18c8e6a0c74c68015afdd70e62429480912a`

## Build verification

The exact candidate commit completed a full `soh` build successfully on both CachyOS systems.

| Machine | Result |
|---|---|
| Desktop | Passed |
| Chromebook (Jasper Lake) | Passed |

## Runtime setup

Two clients connected through Anchor.

- Initial authority: Desktop (entered the area first)
- Initial remote target: Chromebook
- Scene: 96 — Death Mountain Trail
- Room: 0
- Enemy: Red Tektite
- Actor-list index: 9

Both clients used the prototype pin CVars:

```
set gRemote.Anchor.TestTektiteRoom 0
set gRemote.Anchor.TestTektiteActorListIndex 9
```

## Runtime results

### Remote damage and knockback — passed in both directions

**Direction A: Desktop authority → Chromebook target**

- Chromebook Link's actual health decreased after the Tektite attack.
- Chromebook Link received the corresponding knockback and slide reaction.

**Direction B: Chromebook authority → Desktop target**

- The roles were reversed.
- The remote target again lost actual health and received the knockback reaction.

The owner confirmed the reverse-direction test also worked. This closes the previously observed one-way gap for the tested two-client Tektite scenario: remote-player health damage and physical hit reaction work regardless of which client is area authority.

The test report does not quantify the exact health decrement, so this evidence records successful health loss rather than claiming a measured half-heart amount.

## Confirmed visual issue

The remote Tektite shadow-height issue is consistently visible on the second player's/follower's view and does not appear on the first player's/authority's view. The defect is therefore role/view-specific in this two-client setup, not an intermittent occurrence. It remains deferred visual cleanup and does not block the functional work.

## Remaining verification

This runtime pass does **not** establish that all H1–H4 checks are complete. The following focused cases remain unverified in the report:

- H2: unrelated enemy collision isolation, including PvP-on and PvP-off behavior.
- H3: hammer-ground reaction uses the local hammerer's distance.
- H4: authority-off-camera attack registration and off-camera dummy collision updates.

The authority-departure freeze is a separate confirmed failure and remains required work under D-083.

## Conclusion

The candidate builds on both CachyOS systems, and the H1 remote-player damage/knockback behavior passes in both authority directions. The result is limited to the tested two-client, manually pinned red-Tektite encounter; it does not validate automatic enemy discovery/registration or authority handoff.
