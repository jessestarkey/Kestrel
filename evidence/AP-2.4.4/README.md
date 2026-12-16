# AP-2.4.4: Server-Side Push Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team (Kendra Voss, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

GitLab's secret push protection is on for the whole KESTREL group, with no project excluded. The instance setting is Available, since GitLab 17.11 cannot yet enforce it instance-wide, and the Platform Team turns it on through the group security settings API. A push carrying a known credential pattern is rejected before it lands, with the commit and path returned to the developer.

Push protection uses GitLab's high-confidence default patterns and reads no custom rules, so the program formats are caught in the pipeline instead. A file or diff over 1 MiB, or a very large push, is not scanned at push, and the pipeline scans it after.

A skip, by push option or commit message, is recorded as a GitLab audit event. Two new Splunk detections raise a skip and any change that turns protection off or excludes a project. Only the Security Team adjudicates a skip, and it counts as a disclosure until they rule it a false positive.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secret scanning settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/settings.yaml), with the push protection settings | Real, in this repository |
| [The secret detection detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/secret-detection.yaml), rendered into the Splunk app | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards) | Real, in this repository |
| The group's security settings and the first skip audit events | Notional, would exist in a live system |

## How It Was Verified

- [The secret scanning check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_detection.py) fails if push protection is off, if any project is excluded, if a skip is not treated as a disclosure, or if Splunk does not raise a skip.
- [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_secret_detection.py) proves the check rejects 19 broken copies of the settings and the policies, each for its own reason.
- The Splunk render check confirms the detections are in the generated app.
- GitLab's secret push protection and group security settings API documentation was read for its tier, its 17.5 and 17.11 versions, its limits, its skip methods, and its audit events.
