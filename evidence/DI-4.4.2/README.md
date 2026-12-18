# DI-4.4.2: Compute Configuration Compliance Dashboard/Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

A compute configuration compliance dashboard in Splunk now shows the compute and service monitors' results in one view. It has four panels. The first shows conformance by owning team and spoke, from each run's watched assets. The second counts open findings by severity. The third lists open findings oldest first, with each deadline and whether it has passed. The fourth shows what was resolved in the last 30 days and how long each stayed open.

The Splunk render writes the dashboard from the register's dashboards section, so its monitors and audience cannot drift from the register. The register check requires every monitor on exactly one dashboard, shown to the Platform Team, the Security Team, the PMO ISSE, and the CSSP. The PMO ISSE and owning teams read it directly. The CSSP's analysts read it from their host pool.

## Artifacts

| Artifact | Kind |
|---|---|
| [The configuration monitoring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/monitoring.yaml) | Real, in this repository |
| [The dashboard writer](https://github.com/jessestarkey/Kestrel/blob/main/infra/drift/dashboards.py) | Real, in this repository |
| [The rendered dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_compute_configuration_compliance.xml) | Real, in this repository |
| [CMP, Section 4](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The dashboard populated with live results | Notional, would exist in a live system |

## How It Was Verified

- The Splunk render writes the three dashboards, each parses as XML, and `render.py --check` matches them.
- The register check passes, and its test rejects 21 broken registers, such as a class no monitor watches, storage watching encryption, and a deadline apart from CMP Section 6. One case drops a monitor from its dashboard, and another hides the dashboards from the CSSP.
