# AP-2.18.2: Alert Routing and Review Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-14, on the demo clock |
| Story | [AP-2.18](https://github.com/jessestarkey/Kestrel/issues/569) |
| Issue | [#571](https://github.com/jessestarkey/Kestrel/issues/571) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3(1) (partial), CM-3(4) (partial) |

## What Was Done

Each sensitive path appears in two required sections, so GitLab needs an approval from the Platform Team and one from the Security Team's designated reviewers before the merge completes. The [branch protection](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml) requires code owner approval, takes no direct pushes or force pushes, and resets approvals when new commits arrive. The approvals stay on the merge request as its record.

GitLab streams its audit events into Splunk, and a [detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/source-control.yaml) alerts when anyone loosens branch protection or merge approvals. It does not alert on each sensitive change, since GitLab's audit events do not name the files a merge request touched, as decision CCB-2027-040 records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The branch protection](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/protected-branches.yaml) and [the audit stream settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/audit-streaming.yaml) | Real, in this repository |
| [The source control detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/source-control.yaml) and [the Splunk source](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The sensitive path list](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/CODEOWNERS), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check.py) | Real, in this repository |
| [Decision CCB-2027-040](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The merge request approvals and the first streamed audit events in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The check confirms both sections are required and list the same paths, and that the paths cover every category the SIP names and every Artifactory ecosystem's manifests. It also confirms every file in this repository that sets what the pipeline enforces matches a path, including the list itself. A test proves it rejects nine broken settings, such as the Security Team section made optional.
- The Splunk check confirms the GitLab audit source lands in a defined index with its parsing, and the detection has its routing and drilldown.
