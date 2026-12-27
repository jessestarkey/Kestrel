# DE-3.1.4: Response Action Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1181](https://github.com/jessestarkey/Kestrel/issues/1181) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(12) (partial) |

## What Was Done

Every finding Splunk Enterprise Security raises now goes to Splunk SOAR through the App for SOAR Export's Send to SOAR action. The finding arrives as a container whose label its severity selects, and the triage playbook active on that label runs at once. Three playbooks cover the five severities. Critical and high findings are enriched, tagged, joined to any earlier finding for the same entity, and opened as a triage request, and the on-call analyst and the CSSP's operations center are paged. Medium findings take the same steps without the page, and low and informational findings are only enriched and tagged.

These five actions are the only ones allowed before an analyst reads a finding. None of them changes a system KESTREL operates, so each runs under the IRP Section 5 row for actions with no disruption, which runs unattended. Isolation, account disablement, workload quarantine, and identity suspension are held for after an analyst reads the finding, under Automated Containment and Isolation Procedures. The register names each held action, and a playbook that names one fails the check.

Fleet and ground segment detections take no automated action at all. A detection is human only when it searches the ot index or sits in one of the three ground segment detection files. The files cover detections that watch fleet systems through another index, such as the ground segment's credential checkouts. Five detections are human only today, and 168 send their findings to SOAR.

render.py writes each detection's SOAR settings from the register, so the rendered correlation searches and the design cannot differ. Splunk documents the Send to SOAR action, its sendtophantom command, and its server, severity, sensitivity, label, and container name parameters on the App for SOAR Export's adaptive response page. The page does not give the savedsearches.conf form, so the action.sendtophantom keys follow Splunk's standard alert action convention and are confirmed on the live search head.

Items to confirm on a live system:
- The saved search keys for Send to SOAR, and the container name value, on the installed App for SOAR Export release.
- Each triage playbook in SOAR's editor, active on its label and taking only its listed actions.

## Artifacts

| Artifact | Kind |
|---|---|
| [The automation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/automation.yaml) | Real, in this repository |
| [The rendered correlation searches](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf), written by [render.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) | Real, in this repository |
| [The automation check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_automation.py) and [its test of broken copies](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_automation.py) | Real, in this repository |
| [IRP Section 5, Containment Authorities](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities) | Real, in this repository |
| The three triage playbooks in Splunk SOAR | Notional, would exist in a live system |

## How It Was Verified

- The check confirms that only enrichment, ticketing, tagging, suppression, and notification run before an analyst, each under an IRP Section 5 row with no disruption that runs unattended. It also confirms every severity selects one playbook and every playbook takes only allowed actions.
- It confirms the ot index is human only, and that every rendered detection either sends nothing to SOAR, for a fleet detection, or sends its finding to the named server with its severity's label.
- Its test rejects isolation allowed before an analyst, an action under a row the IRP lacks or a disruptive one, and a playbook taking a held action. It also rejects a severity with no playbook or two, and a fleet detection sent to SOAR. The last cases are a rendered detection with no SOAR action, and an IRP whose enrichment row needs approval.
