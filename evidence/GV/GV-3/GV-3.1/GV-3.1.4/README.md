# GV-3.1.4: Third-Party Application Registration in Authoritative Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-02, on the demo clock |
| Story | [GV-3.1](https://github.com/jessestarkey/Kestrel/issues/1394) |
| Issue | [#1398](https://github.com/jessestarkey/Kestrel/issues/1398) |
| Performed by | Program Office (supply chain lead), with the SCRM team |
| Approved by | Configuration Control Board |
| Controls supported | CM-8 (partial) |

## What Was Done

Eleven self-hosted third-party products are registered in Jira Service Management Assets. Each record names the supplier, the product and version, where it runs, its owner, criticality, and classification, and its intake record where Application Intake approved it. Dependency-Track is open source, so its record names the Artifactory catalog entry that admitted it instead of a supplier.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Supplier Register](https://github.com/jessestarkey/Kestrel/wiki/Supplier-Register), generated from [suppliers.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/test_check.py) | Real, in this repository |
| [Decision CCB-2027-071](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The products' records in Jira Service Management Assets, KAPP-101 to KAPP-111 | Notional |

## How It Was Verified

- The check fails if an approved intake record for a COTS product has no registration, or a registration names a supplier that has not passed and been awarded.
- A version the code pins, for Confluence, Dependency-Track, Splunk, and GitLab, must match the registration.
