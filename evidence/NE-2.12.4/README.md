# NE-2.12.4: PPSM Periodic Review and Recertification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.12](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSO, Priya Raman) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(3) (partial) |

## What Was Done

The PPS baseline now carries its yearly recertification. Each year the Security Team revalidates every entry with its owning team's stakeholder, who confirms three things: (1) the service is still required, (2) it still meets its CAL category's mitigation, and (3) its approval is current. An entry that fails any of them is retired from the baseline, with its rule, in the same merge request as the cycle's record.

The baseline's registration on 2028-03-01 starts the first year, so the first cycle is due by 2029-02-28. Each cycle's record is a file in the recertification folder, named for its year, from a template that lists one row per entry. The PPSM check now fails when the next cycle is overdue or more than a year after the last, when a record keeps an entry without all three confirmations, and when a record retires an entry still in the baseline. The matrix page shows the cycle and the due date.

The baseline moves to version 1.1 in this batch, with the new CSSP telemetry entry and the exposure services added to the access point's HTTPS entry.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PPS baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ppsm.py), and [the test of broken baselines and records](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_ppsm.py) | Real, in this repository |
| [The recertification record template](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm-recertification/TEMPLATE.yaml) | Real, in this repository |
| [The matrix page](https://github.com/jessestarkey/Kestrel/wiki/Ports-Protocols-and-Services-Matrix) and [CMP appendix](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#appendix-reference-data-and-configuration-baselines) | Real, in this repository |
| Each year's recertification record and the stakeholders' confirmations | Notional until the first cycle, due 2029-02-28 |

## How It Was Verified

- The PPSM check passes, and its test now rejects twenty-two broken baselines and records, including an overdue cycle, a cycle more than a year out, a record keeping an entry that fails a confirmation, and a record retiring an entry still present. It accepts a sound record.
