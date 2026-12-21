# RS-3.5.4: Spillage Reporting and Authority Notification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RS-3.5](https://github.com/jessestarkey/Kestrel/issues/1268) |
| Issue | [#1272](https://github.com/jessestarkey/Kestrel/issues/1272) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-9 |

## What Was Done

IRP Section 6 now names the roles accountable for spill response by position, beside the reporting table. The ISSM leads and traces, the PSO directs sanitization, the original classification authority determines the classification, and the AO releases held copies with the PSO. The spillage register holds both tables, and the check holds the IRP to them.

Every report travels by phone, secure phone, or the parent organization's classified network, never over a KESTREL system or the Microsoft 365 DoD tenant. The IL6 enclave's owner delivered its security office's spill contact and its commitment to sanitize the high side's copies, received as a Notional delivery.

That delivery exposed a mismatch. IRP Section 6 gave the IL6 enclave four hours, while the interconnection agreement requires notice of a filter failure within one hour. The row now reads one hour, under the interconnection agreement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The spillage register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/spillage.yaml), reporting section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_spillage.py) | Real, in this repository |
| [IRP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#6-classified-data-spillage-notification) | Real, in this repository |
| [The IL6 enclave's spill coordination](delivery-il6-spill-coordination.md) | Notional |

## How It Was Verified

- The check confirms the PSO, the AO, the original classification authority, and the IL6 enclave's owner are told, and that no path names email, Teams, Jira, or a KESTREL system.
- It confirms IRP Section 6's reporting table matches the register row for row, and that the section names every accountable role and owning team.
- Its test rejects a report by email and a reporting table that differs.
