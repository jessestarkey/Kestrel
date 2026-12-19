# GV-1.4.4: Security Program Metrics/Posture Dashboard for Leadership Reporting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (program manager) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-6 (partial) |

## What Was Done

The steering committee opens each meeting with a leadership posture dashboard in Splunk. It reports what other records decide and recomputes none of them. It shows the risk register by rating and tolerance tier, risks past review, the POA&M by status and severity, delayed or rebaselined items, compliance status by surface from the status store's events, open critical and high findings, the AI/ML Governance Posture Report's measures, and the committee's open items.

The register, the POA&M, and the committee's log reach Splunk as lookups render.py builds from their files. The AI measures come from the posture report's own builder, so the dashboard and the report cannot differ. The Risk and Compliance focus areas' own posture dashboards are not built yet. When they are, each replaces its panel's source rather than adding a second answer. The view lists every risk KESTREL carries, so it is limited to Splunk's administrators and the Security Team's and the CSSP's readers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/leadership-posture.yaml) and its four lookups in [views.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py) | Real, in this repository |
| [The rendered view](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/data/ui/views/kestrel_leadership_posture.xml) | Real, in this repository |
| The dashboard on the live search head | Notional |

## How It Was Verified

- The views check now requires the leadership dashboard to show the risk register, the POA&M, compliance status, open findings, the AI governance measures, and the committee's log, and confirms every lookup it reads is defined. Its existing test still rejects all 16 broken copies.
- `render.py --check` confirms the rendered app matches the YAML.
