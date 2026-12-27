# DI-5.4.3: Advanced Threat Hunting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-31, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#296](https://github.com/jessestarkey/Kestrel/issues/296) |
| Performed by | Security Team, with the CSSP |
| Approved by | Configuration Control Board, [CCB-2027-192](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-10 (partial) |

## What Was Done

Endpoint hunts are the endpoint layer of the enterprise hunt register, so the two RA-10 slices share one backlog and one record, as the SADD tracks them jointly. They run in Defender XDR advanced hunting, which keeps 30 days of raw endpoint data, so the check holds every endpoint hunt to a 30-day window. Their queries are KQL files under `infra/endpoint/queries/`, beside the unmanaged device query. A confirmed endpoint finding goes to Endpoint Response for containment and to the IRP as an incident.

The first cycle ran two endpoint hunts with the CSSP's analysts. HUNT-004 searched process and file events for archive tools run with a password switch, and archives written outside the Veeam backup path. It found none, and the pattern became a detection rule. HUNT-006 searched registry events for Run and RunOnce values written by anything other than Configuration Manager or Windows servicing. Every writer traced to a change record, so nothing was handed to Endpoint Response.

Vendor documentation was checked on Microsoft Learn. The advanced hunting overview gives the 30-day default retention, and the schema reference lists every table the queries read. The US Government page names no advanced hunting gap for DoD tenants, but it does not state availability outright.

Items to confirm on a live system:
- That advanced hunting and its tables are available in KESTREL's Microsoft 365 DoD tenant, since Microsoft's US Government page lists no gap but does not name the feature.
- That Configuration Manager's client and Windows servicing are the only routine Run key writers on the server images.

## Artifacts

| Artifact | Kind |
|---|---|
| [The archive staging query](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/queries/hunt-004-archive-staging.kql) and [the Run key query](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/queries/hunt-006-run-key-persistence.kql) | Real, in this repository |
| [The hunt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/hunts.yaml), endpoint layer, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_hunts.py) and its test | Real, in this repository |
| The endpoint hunts' results in Defender XDR | Notional |

## How It Was Verified

- `check_hunts.py` rule (1) fails when the endpoint layer reads past 30 days or hands a finding anywhere but Endpoint Response and the IRP.
- Rules (2) and (4) fail on an endpoint hypothesis naming a table advanced hunting lacks, an endpoint hunt past 30 days, and a query reading a table the hunt did not record.
- Its test proves each case is rejected.
