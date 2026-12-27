# GV-3.1.3: Vendor Assessment Findings Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-02, on the demo clock |
| Story | [GV-3.1](https://github.com/jessestarkey/Kestrel/issues/1394) |
| Issue | [#1397](https://github.com/jessestarkey/Kestrel/issues/1397) |
| Performed by | Program Office (supply chain lead), with the SCRM team |
| Approved by | Configuration Control Board |
| Controls supported | SR-6 (partial) |

## What Was Done

Every finding is recorded with its severity, owner, due date, state, and Jira key. Three are open: CyberArk's change of parent, the PSO's review of Nozomi Networks' foreign parent, and the Infoblox SBOM that lacks component hashes. Two are closed. Payload Vendor B completed its subtier supplier list, and the aircraft manufacturer's refusal to deliver a flight control firmware SBOM before its 2028 block went to the steering committee. The committee kept the award and required each firmware image's hash to be checked against the manufacturer's signed release list at receipt.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Supplier Register](https://github.com/jessestarkey/Kestrel/wiki/Supplier-Register), generated from [suppliers.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check.py) | Real, in this repository |
| [Decision CCB-2027-071](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The findings' Jira issues, SCRM-4 to SCRM-16 | Notional |

## How It Was Verified

- The check rejects an open finding past its due date that was not escalated, an escalation with no recorded decision, and a finding with no Jira key.
- A closed finding must say whether it closed by a vendor fix, a compensating control, an accepted risk, or a decision not to use the vendor.
