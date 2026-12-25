# DI-5.5.6: Live Response

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/304) |
| Issue | [#310](https://github.com/jessestarkey/Kestrel/issues/310) |
| Performed by | Security Team, with Kendra Voss, ISSO |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(12) (partial) |

## What Was Done

A responder opens an interactive live response session only through the privileged access path. That path is a PIM for Groups activation of the group holding a responder role, with a justification and the incident record as its ticket. Only the two responder roles grant live response, and a check fails any other role that does. Tier 0 hosts take a session only from the Tier 0 administrators on a privileged access workstation.

Every session is recorded in three places. The responder saves the command log to the incident record, and the Action center history lists every command run. A session a playbook opens through the API must name its incident record in its comment. The hourly response job now raises one that does not, and a new Splunk detection pages the ISSO on duty. Microsoft keeps portal sessions out of the machine actions API, so an ISSO compares the Action center history with the incident records each week.

The incident pattern joins the incident ID alignment check, so it cannot drift from the format the other registers read. Microsoft's own limits apply unchanged: 30 idle minutes, five sessions per user, and one per device.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml), live_response, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [The hourly findings script](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response_actions.py), with its test, and [its new detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-response.yaml) | Real, in this repository |
| [The incident ID alignment check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_incident_ids.py) | Real, in this repository |
| [CMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Live response | Real, in this repository |
| The weekly Action center reconciliations | Notional |

## How It Was Verified

- `check_response.py` rule (10) holds live response to the named roles, PIM for Groups activation with a ticket, an incident pattern that takes INC-YYYY-NNNN alone, both records, and a weekly reconciliation. Its test rejects each of these broken.
- `test_response_actions.py` confirms an API session naming its incident raises nothing, and one naming none or a malformed key raises live-response-uncited.
- Microsoft's live response documentation was read for the session limits, the command log, and the note that portal sessions do not reach the machine actions API. The Action center documentation was read for its history of live response commands.
