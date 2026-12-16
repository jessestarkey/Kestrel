# ID-4.7.1: Vendor Support Access Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-4.7](https://github.com/jessestarkey/Kestrel/issues/166) |
| Issue | [#167](https://github.com/jessestarkey/Kestrel/issues/167) |
| Performed by | Security Team (Marcus Oyelaran, ISSM), with each system-owning team lead |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | PS-7 (partial), MA-4 (partial) |

## What Was Done

Vendor support access now exists only for an open support case. Each engagement starts as a Vendor Support Access request in Jira Service Management, numbered VSA, linked to the vendor's case. The lead of the team that owns the system approves it and decides whether the named engineer is eligible, which systems are in scope, and when access ends. The vendor account playbook now refuses an account whose case number is not a VSA request.

AMP Section 12 states this policy, and the vendor support register holds its rules for the checks and the playbooks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor support register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/vendor-support.yaml) | Real, in this repository |
| [AMP Section 12](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#12-third-party-and-vendor-access) | Real, in this repository |
| [The vendor account playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/create-vendor-account.yml) | Real, in this repository |
| The Vendor Support Access request type and its first approved request | Notional, would exist in a live system |

## How It Was Verified

- [The vendor support check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_vendor_support.py) fails if a request does not need an open case or if the approver stops deciding eligibility, scope, and time bound. It also fails if AMP Section 12 stops tracing these activities or stating the limits.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_vendor_support.py) proves the check rejects 19 broken copies of the register.
