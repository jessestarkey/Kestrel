# ID-1.1.7: Address Confirmation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Program Office |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-12(5) (full) |

## What Was Done

Every KESTREL proofing is in person, so the program sends a notice of proofing to the address of record instead of a registration code. For CAC holders, the address is the organizational email address in the person's personnel record or sponsor agreement, never one the person gives at enrollment. The enrollment playbook opens a task carrying that address, and the Program Office sends the notice from the parent organization's enterprise email, outside the boundary.

Vendors' notices go from their sponsor to the support contact in the vendor's support agreement. From Phase 3, partners' notices go to the point of contact in each nation's memorandum of agreement. If the government AO ever approves remote proofing, a registration code valid for 72 hours would replace the notice.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [The enrollment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |
| The notice of proofing tasks and the notices sent | Notional, would exist in a live system |

## How It Was Verified

- The enrollment check fails if remote proofing is allowed or any status lacks exactly one address of record.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) confirms the enrollment playbook opens the notice task.
