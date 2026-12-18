# RK-3.2.2: BIA Execution per System/Mission-Critical Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Dana Whitfield, program manager, with each mission owner |
| Approved by | Program manager, with the board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-11 (partial) |

## What Was Done

The program manager worked each of the six mission processes through the method with its mission owner, not its system owner. Fleet Operations' operations lead owns flying the aircraft, the chief engineer owns signing and releasing, and the intelligence mission leads own the rest. Each record now names the essential functions the process supports and the systems it cannot run without. It also names the derivative dependencies owners tend to omit, such as identity, the PKI, the hubs' rule base, and the security monitoring platform.

Every score held, so the objectives the program manager approved on 2028-01-03 are now confirmed. Each dependency is a system in the backup coverage baseline, and each system a process cannot run without recovers at least as fast as the process. The interview dates are DATE-PENDING.

## Artifacts

| Artifact | Kind |
|---|---|
| [`business-impact.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/business-impact.yaml) | Real, in this repository |
| [The business impact check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_business_impact.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_business_impact.py) | Real, in this repository |
| [The Risk Management Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 6, The full analysis | Real, in this repository |
| Each mission owner's interview notes | Notional |

## How It Was Verified

- The check passes six processes, each with a confirmed record and every dependency in the coverage baseline.
- Its test rejects a process with no record, a dependency the backups do not know, an untraced foundation, a dependency slower than its process, and objectives confirmed while a process is pending.
