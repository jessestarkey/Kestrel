# ID-4.7.4: Vendor Engagement Automatic Deactivation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-4.7](https://github.com/jessestarkey/Kestrel/issues/166) |
| Issue | [#170](https://github.com/jessestarkey/Kestrel/issues/170) |
| Performed by | Platform Team, with IT Operations for the service desk trigger |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | AC-2(2) (partial), MA-4 (partial) |

## What Was Done

An engagement now ends when its case closes, its approved window ends, or its account expires, with no one having to remember. The service desk runs the end-of-engagement playbook for the one account when a case closes. Ansible Automation Platform runs it every hour for every vendor account as a backstop. A small decision script ends any engagement whose case is closed, missing, or past its window, or whose account has expired. Missing data ends the engagement rather than keeping it.

For each ended engagement, the playbook disables the account and removes both vendor groups in Active Directory. It then calls the DoD Graph endpoint to revoke the account's Entra ID sessions and remove its vendor access package assignment. Last, it ends any live PSM session through the PVWA.

## Artifacts

| Artifact | Kind |
|---|---|
| [The end-of-engagement playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/end-vendor-engagement.yml) | Real, in this repository |
| [The decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/vendor_engagements.py) | Real, in this repository |
| The hourly job template in Ansible Automation Platform and the service desk automation rule | Notional, would exist in a live system |

## How It Was Verified

- [The decision script's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_vendor_engagements.py) proves each trigger ends an engagement, an open one is kept, and Jira's own field and time zone forms are read correctly.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/end-vendor-engagement.yml) proves the playbook carries out every step on DoD endpoints, keeps tokens out of the log, and ends only the closed and caseless sample accounts.
- [The vendor support check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_vendor_support.py) fails if the playbook drops a step or the backstop is less often than hourly.
