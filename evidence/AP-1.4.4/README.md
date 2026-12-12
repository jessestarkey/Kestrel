# AP-1.4.4: Threat Model Creation at Design-Review Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-23, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#498](https://github.com/jessestarkey/Kestrel/issues/498) |
| Performed by | PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | SA-11(2) (partial) |

## What Was Done

A completed, reviewed threat model is now a recorded condition of the design gate. The PMO ISSE records each review in the threat model register as cleared or returned, with the run's findings kept as the gate snapshot. A returned model lists the findings left open, and building waits until each is mitigated in the design or accepted under RK-1.4.

Confluence's model is the first through the gate. Jordan Ellery, PMO ISSE, first found four High findings open on 2027-12-23. The program changed the design for two of them the same day: ClamAV now scans every attachment, and Entra ID's sign-in and audit logs now reach Splunk. The gate was returned with the other two open: no binding of sessions to the device, and no client authentication on the NFS shared home. Both can only be accepted, and the Risk Acceptance Process (RK-1.4) does not exist yet. The model was then rebuilt with one asset per resource the code declares, which raised its findings from 139 to 177. Jordan Ellery reviewed it again the same day, and no new High finding stayed open. A fix to the program's Threagile fork then stopped charging private endpoints, load balancers, and firewalls with the findings of the assets behind them, and the findings fell to 149. Every finding removed had been recorded as a false positive, apart from one in-progress check on the gateway's route. That check found the route missing from the code, and it now exists and is checked. Its 54 open Elevated findings each carry an owner, a due date, and a ticket.

**Amended 2028-01-10.** Under CCB-2027-081, Confluence's threat model moved from mission-support to mission-essential, which turns on the incident response readiness checks. The findings rose from 149 to 168. The untested IRP and six assets' containment dispositions are Elevated, tracked to the Security Team as PLAT-1219 and PLAT-1220. The DMZ gateway's containment disposition is High. Jordan Ellery reviewed the run the same day, and the gate stays returned with three findings open.

The Pages site publishes each model's report, data flow diagram, and data asset diagram from the threat model workflow's run, beside the register's status for every intake request.

## Artifacts

| Artifact | Kind |
|---|---|
| [The gate check](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_gate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_check_gate.py) | Real, in this repository |
| [Confluence's gate snapshot](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/gate/TM-001-confluence.json) and [risk tracking](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/models/modular-apps-repo/confluence/08-risk-tracking.yml) | Real, in this repository |
| [The threat model page on the Pages site](https://jessestarkey.github.io/Kestrel/threat-models/) and [its builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/site/threat_models.py) | Real, in this repository |
| The Jira items tracking each Elevated finding | Notional, would exist in a live system |
| [ASP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling), version 1.6 | Real, in this repository |
| [Decisions CCB-2027-064 and CCB-2027-066](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The gate check applies ASP Section 2's table to each model. Every Critical or High finding must be mitigated with a named design row or stated control, accepted with an expiration and a ticket, or a reasoned false positive, and otherwise counts as open.
- It confirms a gate reads cleared only with nothing open, that a returned gate lists the open findings and no others, and that every Elevated finding has an owner, a due date, and a ticket. It fails on any tracking entry that matches no finding.
- A test proves 16 broken registers and ledgers are rejected. The threat model workflow gates each fresh run the same way.
