# DI-7.1.2: VPMP Review and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-29, on the demo clock |
| Story | [DI-7.1](https://github.com/jessestarkey/Kestrel/issues/317) |
| Issue | [#319](https://github.com/jessestarkey/Kestrel/issues/319) |
| Performed by | Security Team lead |
| Approved by | Configuration Control Board |
| Controls supported | RA-1 (partial) and SI-1 (partial) |

## What Was Done

The VPMP was circulated to IT Operations, the Platform Team, Fleet Operations, the ML Team, the mission teams, the Security Team, and the CSSP. The Configuration Control Board approved version 1.0 on 2027-11-29, so its deadlines are what assessors measure findings against and what exceptions are granted from.

The approval came with one change outside the plan. Every accepted container vulnerability now carries a review date within 90 days of its decision, and the container gate's check refuses an entry without one. The risk charter section the VPMP now defers to still awaits the AO's approval, and the decision records that.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Vulnerability and Patch Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan), version 1.0 | Real, in this repository |
| [Decision CCB-2027-050](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| [The accepted container vulnerability register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/vulnerability-exceptions.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_container_scanning.py), now with review dates | Real, in this repository |

## How It Was Verified

- The plan's approval block, its version history, and the decision log record the approval and its date.
- The container gate's test now rejects an acceptance with no review date, and one reviewed more than 90 days after its decision, among eight bad registers.
