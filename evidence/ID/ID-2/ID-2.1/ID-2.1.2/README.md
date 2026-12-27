# ID-2.1.2: Assurance-Level-to-Resource-Sensitivity Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#57](https://github.com/jessestarkey/Kestrel/issues/57) |
| Performed by | KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | IA-2(1), IA-2(2) |

## What Was Done

The AMP appendix maps each resource tier to its authenticator assurance level. Key material and Tier 0 need AAL3 with a fresh certificate at activation from a privileged access workstation. Mission data, releases, and Tier 1 need AAL3, and shared reports and training content need AAL3, or AAL2 for partners on released products only.

The mapping is held as data in the authentication policy file. Its check rejects any tier set below AAL3, and any partner exception set below AAL2.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, appendix, Assurance-Level-to-Resource-Sensitivity Mapping](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#appendix-reference-catalogs-and-configuration-data), version 1.1 | Real, in this repository |
| [The authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_authentication.py) | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The access reviews that confirm each resource still sits in its tier | Notional, would exist in a live system |

## How It Was Verified

- The authentication check confirms the policy file matches AMP Section 2, and a test proves nine broken policies are rejected, including a tier below AAL3. Both run in the Validate infrastructure workflow on every change.
