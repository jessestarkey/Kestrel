# AI-3.4.2: Exfiltration Monitoring for Proprietary AI Code/IP

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [AI-3.4](https://github.com/jessestarkey/Kestrel/issues/748) |
| Issue | [#750](https://github.com/jessestarkey/Kestrel/issues/750) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Four Splunk detections watch the ML source repositories through GitLab's audit stream. They catch bulk cloning, archive or export downloads, a repository opened beyond its group, and a fetch of a repository the account has not touched in 90 days.

Each lands in the Security Team's queue for its severity. A fetch shortly before a departure goes to incident response under the IRP. GitLab streams Git operations without keeping them in its own database, so the stream is the only record of who cloned this code.

The departure trigger is manual for now. The analyst checks the personnel record, since separation dates do not yet reach Splunk. User/Entity Behavior Analytics (UEBA) / Insider Threat Detection (`DE-1.6`) automates it once built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ML source detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ml-source.yaml) | Real, in this repository |
| [The rendered saved searches](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| Alerts in the triage queue | Notional |

## How It Was Verified

- [The ML source check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_ml_source.py) fails when a detection the register names does not exist or does not search the group. [The Splunk check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) passes the detections' routing and drilldowns.
- The event type names are GitLab's, from its audit event type list. Confirm them against the first events the stream delivers.
