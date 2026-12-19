# CO-1.2.3: Non-Compliant Finding Remediation Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team for results |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7(6) (partial) |

## What Was Done

The compliance finding register tracks every non-compliant finding from the surfaces in the schedule to a disposition of fixed, deviated, or accepted. ASD STIG findings in fielded applications stay with STIG Risk Tracking.

- **Deadlines.** A finding's deadline is the configuration monitoring register's deadline for its severity, counted from first seen.
- **Dispositions.** A fix is verified by an ISSO through a rescan. A deviation cites its entry in a register the policy exception index lists, and an acceptance cites a granted risk acceptance.
- **The POA&M.** A finding past its deadline must be bound to an open POA&M item, and the register holds no milestones of its own.

The register starts empty. The only STIG results so far come from the DI-3.1.2 trial against a container, whose four failures belong to the test host rather than a server KESTREL runs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The compliance finding register](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/findings.yaml) and [The compliance monitoring schedule](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/schedule.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/test_check.py) | Real, in this repository |
| [ConMon, Sections 2 and 4](https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan), Tracking each finding | Real, in this repository |

## How It Was Verified

- The register check's test adds four sample findings, one in each disposition. It then rejects broken copies with an overdue finding lacking a POA&M item, milestones on a finding, a fix verified by someone who is not an ISSO, and an acceptance that does not exist.
- The committed, empty register passes.
