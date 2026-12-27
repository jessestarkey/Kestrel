# ID-4.5.3: Time-Bound Account Enablement and Automatic Disablement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [ID-4.5](https://github.com/jessestarkey/Kestrel/issues/152) |
| Issue | [#155](https://github.com/jessestarkey/Kestrel/issues/155) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-183](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(2) (partial), AC-2(6) (partial) |

## What Was Done

The ground segment safe's maintainer group now holds no one outside a window. At the window's start, an Ansible playbook adds each maintainer the decision script admits. At its end, the playbook empties the group and ends every live session on the safe's accounts, and the CPM changes each retrieved credential at check-in. Ansible Automation Platform also runs the playbook every hour as a sweep, which keeps members only inside an open window or a granted extension. Anyone left in the group is removed within the hour.

A Splunk detection raises any addition to the group outside the window's hours.

Items to confirm on a live system:
- That CyberArk applies a group removal at the member's next vault request, so a removed maintainer can retrieve nothing more.

## Artifacts

| Artifact | Kind |
|---|---|
| [The window playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/ot-maintenance-window.yml), with its test | Real, in this repository |
| [The window decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance_window.py) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), the ground segment safe | Real, in this repository |

## How It Was Verified

- The script's test confirms the close empties the group, the sweep keeps members only inside a window, and a granted extension ends at its schedule.
- The playbook's test confirms it adds and removes the safe's group only, ends live sessions, and keeps every token out of the log.
- ansible-lint passes on the playbook.
