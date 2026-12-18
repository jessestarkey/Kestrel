# NE-3.1.2: Network Security Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the dashboard presents posture other outcomes produce |

## What Was Done

The network security posture dashboard is now generated from code. It presents posture other outcomes produce, in four rows:

1. **Segmentation coverage.** Every segment by site, telemetry, and status from the segment lookup, and a count of segments silent for the last hour.
2. **Rule health.** Every allow rule in the rule base with no traffic in 30 days, denied sessions by rule, and the last week's rule base changes. A new lookup, generated from the rule base, lets Splunk find rules that carry nothing.
3. **Alerts.** DoS floods from the cloud hub's protection policies, WAF blocks by application, and intrusion prevention matches by severity and action.
4. **Findings.** Open network findings in Enterprise Security.

Cloud and on-premises records arrive on different schemas, so each panel reads them through the CIM data models or the segment lookup rather than one vendor's raw fields. The view sits in the detections app, readable by every Splunk role. The Platform Team, the Security Team, and the CSSP's readers, who hold the Splunk user role, therefore see the same dashboard.

## Artifacts

| Artifact | Kind |
|---|---|
| [The posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/network-posture.yaml), rendered to [Simple XML](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_network_posture.xml) | Real, in this repository |
| [The rule lookup](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/lookups/kestrel_firewall_rules.csv), generated from [the rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) by [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_views.py) | Real, in this repository |
| The dashboard in a live Splunk | Notional, would exist in a live system |

## How It Was Verified

- The views check confirms the dashboard shows segmentation coverage, rule health, DoS floods, WAF blocks, and intrusion prevention, and that every lookup and index it reads exists.
- Its test proves a dashboard without DoS floods, and one reading a lookup nothing defines, are rejected.
- The renderer's check confirms the rendered view and the rule lookup match the YAML and the rule base.
