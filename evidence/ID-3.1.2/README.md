# ID-3.1.2: Cloud Workload Identity Permissions

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

Every cloud workload identity's grants are now right-sized against use. The governance register sets 90 days as unused and gives an owning team 30 days to remove or justify a finding.

Splunk reads a lookup of every workload's vault grants, built from the workload register, and raises a grant unused for 90 days to its owning team. Grants Splunk cannot see in use, such as Azure roles, are reviewed in the AMP Section 6 campaign.

Seven grants used only rarely, such as yearly key rotation, are listed with their reasons, so they are not removed by mistake.

Items to confirm on a live system:
- Key Vault's audit records carry the caller's object ID as the detection reads it, owned by the Security Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity governance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/npe-governance.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_npe_governance.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_npe_governance.py) | Real, in this repository |
| [The right-sizing rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/rightsize.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_rightsize.py) | Real, in this repository |
| [The idle grant detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/npe-rightsizing.yaml) | Real, in this repository |
| The findings raised and the grants removed | Notional, would exist in a live system |

## How It Was Verified

- The governance check passes, and its test rejects thirteen broken registers. The right-sizing test decides seven grants correctly against a fixed date.
