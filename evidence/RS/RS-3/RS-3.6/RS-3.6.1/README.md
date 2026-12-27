# RS-3.6.1: Pre-Restoration Clean-State Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.6](https://github.com/jessestarkey/Kestrel/issues/1273) |
| Issue | [#1274](https://github.com/jessestarkey/Kestrel/issues/1274) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The recovery register now holds the clean-state gate the Contingency Plan's restoration waits for. A source qualifies only if it predates the earliest confirmed adversary activity by at least a 24-hour margin, and its scan for the incident's indicators is clean. Each of five source kinds says how it is scanned, from Veeam Secure Restore's antivirus and YARA scan to signature checks on Artifactory versions.

restore_gate.py approves the newest qualifying source, and the incident lead records the decision before any restore starts. With none, the system is rebuilt from its golden image or OpenTofu root, and only its data is restored. The CP's Section 3 now makes every restore wait for the gate, standbys included.

The register also compares each system's deepest backup with a plausible dwell time of 90 days. Seven systems keep shallower copies, and each has a rebuild answer, raised to the backup coverage baseline's review in 2029-09.

Veeam's help center lists antivirus and YARA scans under Secure Restore. What a restore does on a detection is confirmed on the live system.

Items to confirm on a live system:
- That Veeam Secure Restore stops or isolates a restore whose scan finds an indicator, as the gate assumes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The recovery register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/recovery.yaml), gate and dwell sections | Real, in this repository |
| [The gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/restore_gate.py) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_recovery.py), with [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_recovery.py) | Real, in this repository |
| [CP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#3-recovery-objectives-and-restoration-priorities), the known state | Real, in this repository |
| Veeam Secure Restore scans against each incident's indicators | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the incident lead decides before restoration, both rules and the margin are set, every source kind is scanned, and the CP waits for the gate.
- It confirms every system shallower than 90 days is answered and none deep enough is listed.
- The test confirms 7 gate decisions, including a source inside the margin and an unscanned source rejected, and rejects broken copies.
