# ID-3.2.2: Service Account Least Privilege

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6 (partial) |

## What Was Done

Each directory service account now lists the rights its service needs, and nothing else. The register names the privileged groups, and only the Veeam automation account belongs to one, for a recorded reason.

Splunk raises a service account unused for 90 days to its owning team, which removes or justifies it within 30 days.

Items to confirm on a live system:
- The directory's sign-in events carry each service account's last use as the detection reads it, owned by the Security Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-person entity governance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/npe-governance.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_npe_governance.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_npe_governance.py) | Real, in this repository |
| [The idle account detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/npe-rightsizing.yaml) | Real, in this repository |
| The accounts' group memberships in Active Directory | Notional, would exist in a live system |

## How It Was Verified

- The governance check confirms each service account's entitlements and rejects a privileged group with no reason.
