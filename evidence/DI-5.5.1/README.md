# DI-5.5.1: Extended Detection and Response (XDR)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(4) (partial) |

## What Was Done

Defender XDR's incident view is KESTREL's one place where endpoint, identity, and cloud identity alerts join into a single incident. The response baseline records which sources Defender XDR correlates and which reach Splunk Enterprise Security instead, each with its reason.

Defender for Endpoint, Defender for Identity, and Entra ID Protection correlate in Defender XDR, and their incidents reach Splunk through the platform alerts source. Defender for Cloud and the firewalls correlate in Splunk, since Defender for Cloud in Azure Government does not report to the DoD tenant's incident view. The check fails a source the baseline names that Splunk does not receive.

Items to confirm on a live system:
- That Defender for Identity and Entra ID Protection alerts appear in the DoD tenant's incident queue, joined to the endpoint alerts of the same incident.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [The IRP](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan), Section 5 | Real, in this repository |
| The first correlated incident in the DoD tenant | Notional |
