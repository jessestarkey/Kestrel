# DI-2.3.2: Orphaned Resource Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial) |

## What Was Done

A weekly job on the key import host now finds orphaned resources under `infra/inventory/orphans.yaml`. It reads Resource Graph, the inventory export, the claims on service desk requests, and the last 90 days of each resource's activity from the security workspace. A resource is orphaned when its owning team no longer resolves, when the inventory still lacks it a week after discovery, or when it has sat idle 60 days. Network plumbing is never judged idle, since it carries no activity of its own.

The job opens an Orphaned Resource request to the owning team, or to the Platform Team when no team resolves. A team claims a resource with a reason and a review date at most 180 days out. An orphan unclaimed after 14 days gets a Decommissioning request, once, and a Splunk detection raises it to the owning team. A second detection raises a missed weekly run. CMP Section 3 now states these rules.

Items to confirm on a live system:
- The key import host's Azure sign-in holds Reader at the KESTREL management group and can run the three Resource Graph queries, owned by the Platform Team, by 2028-12-15.
- The activity query's traffic analytics column and the workspace's diagnostic tables, owned by the Platform Team, by 2028-12-15.
- The service desk's Orphaned Resource request type, its claim fields, and its ID, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The orphan rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/orphans.yaml) | Real, in this repository |
| [The orphan job](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/orphans.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_orphans.py), and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-orphaned-resources.yml) | Real, in this repository |
| [The activity query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/resource-activity.kql) | Real, in this repository |
| [The orphan detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/orphaned-resources.yaml) | Real, in this repository |
| [CMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| Each week's orphan results and requests | Notional, would exist in a live system |

## How It Was Verified

- The orphan job's test runs four weeks from the demo clock. It confirms an idle and an unowned orphan, a week's grace for an unrecorded one, one Decommissioning request after the claim window, and resolution once retired.
- The decommissioning check holds the rules to the CMP and the Splunk source, and its test rejects a claim window as long as the idle window.
- The Splunk render and its check pass with the new source, the cluster runtime query, and the detections.
