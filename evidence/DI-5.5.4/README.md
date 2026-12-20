# DI-5.5.4: Device Isolation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(5) (partial) |

## What Was Done

Isolation is full on Windows and RHEL alike, and keeps the host's connection to Defender so the Security Team can still investigate it. Non-Production hosts are isolated automatically by the SOAR playbook, Production hosts only after the Security Team approves in the playbook, and Tier 0 hosts only by a Tier 0 administrator by hand.

The playbook's application permission is not scoped by device group, so a guard runs before every isolation. It reads the host's device group and tags, refuses a Tier 0 tag outside the Tier 0 group or an unknown group, and can only make the containment register's decision stricter.

Microsoft releases an isolation on its own after seven days, so Splunk raises every isolation that reaches six days. The incident lead then either confirms the release criteria in CMP Section 7 or isolates the host again.

Items to confirm on a live system:
- That an isolation from the playbook's application reaches a Non-Production test host and is refused for a Tier 0 test host by the guard.
- Microsoft's automatic release after seven days, on a test host.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [The SOAR isolation guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/isolation_guard.py), with its test | Real, in this repository |
| [The hourly endpoint response job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/watch-endpoint-response.yml), [its findings script](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response_actions.py), and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-response.yaml) | Real, in this repository |
| [The IRP](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Section 5 | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
| The first test isolation and release | Notional |
