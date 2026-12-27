# CO-3.1.2: Audit Schedule/Cadence and Execution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [CO-3.1](https://github.com/jessestarkey/Kestrel/issues/1593) |
| Issue | [#1595](https://github.com/jessestarkey/Kestrel/issues/1595) |
| Performed by | The parent organization's internal review office, with Marcus Oyelaran, ISSM, for access |
| Approved by | Configuration Control Board, [CCB-2027-203](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-14 |

## What Was Done

The office sent its audit plan for March 2030 to February 2032 on 2030-02-26. It scores each area by the likelihood and impact of unnoticed divergence and orders eight engagements by score. The register maps each of the 20 registered documents to the engagement that audits its execution.

The first engagement, IA-2030-01, audited the policy lifecycle, and its fieldwork ran from 2030-03-02 to 2030-04-10, and the office issued its report on 2030-04-28 with one High, three Moderate, and one Low finding.

## Artifacts

| Artifact | Kind |
|---|---|
| [The audit plan](delivery-audit-plan-2030-2031.md), with [its data](delivery-audit-plan-2030-2031.yaml) | Notional, delivered by the office and filed unchanged |
| [The IA-2030-01 report](delivery-ia-2030-01-report.md), with [its data](delivery-ia-2030-01-report.yaml) | Notional, delivered by the office and filed unchanged |
| [The assessment and audit register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/audits.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_audits.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/test_check_audits.py) | Real, in this repository |

## How It Was Verified

`python tools/compliance/check_audits.py` holds the register to the filed deliveries, the POA&M, the pentest register, and the Compliance Program Plan. `python tools/compliance/test_check_audits.py` shows it rejects a broken copy. The check fails a registered document no engagement audits within two years of the cycle start, or engagements and report dates that differ from the plan.
