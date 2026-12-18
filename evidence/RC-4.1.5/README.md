# RC-4.1.5: Contingency Information Sharing and Disclosure Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RC-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team lead, with program counsel and the PSO |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2 (partial) |

## What Was Done

Program counsel and the PSO set what contingency information may be shared during an active disruption, with whom, and who releases it. Contingency information is CUI, and nothing classified is shared through any KESTREL channel. A reportable incident follows the IRP's Section 3 instead.

The rules cover five recipients. A partner nation may be told that a release is delayed and when it is expected, and hears only through the foreign disclosure officer. The parent organization or another agency giving mutual aid learns the services down, the sites affected, and the help asked for. Microsoft and the circuit carriers receive only the identifiers their restoration needs. The CSSP receives what it needs to monitor the recovery, through the IRP's channels. The press and the public are told nothing beyond what the program manager approves after public affairs review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), Section 7's sharing table | Real, in this repository |
| [The disclosure rules in the contingency plan register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/plan.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check.py) and its test | Real, in this repository |
| Program counsel's and the PSO's concurrence | Notional |

## How It Was Verified

- The contingency check confirms program counsel and the PSO set the rules, a reportable incident defers to the IRP, every rule names what may be shared, its handling, its releaser, and its path, and the plan's table matches the register.
- Its test rejects rules set without the PSO, a partner told directly, a rule with no releaser, and a table that differs.
