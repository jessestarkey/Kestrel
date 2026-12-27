# RK-1.6.2: SAR Review and Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.6](https://github.com/jessestarkey/Kestrel/issues/1526) |
| Issue | [#1528](https://github.com/jessestarkey/Kestrel/issues/1528) |
| Performed by | SCA, with Marcus Oyelaran, ISSM, for the factual accuracy check |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The SCA sent the draft to the ISSM on 2030-02-07, and the ISSM returned the factual accuracy check on 2030-02-12. The check was factual rather than editorial. It confirmed every cited repository path exists and every scoped control has a determination, and it changed no determination.

The check raised four points the delivered report still carries. The ISSM restated them against the delivered report on 2030-02-19 and asked the SCA for an addendum with both positions, as the SAR's own Section 9 provides. One corrects a fact, that PT-2029-02 was scheduled but never ran. One takes a different position on SAR-2030-001's corrective action, under C7. The other two correct a citation and an owner.

SAR-2030-003 found three POA&M milestones that had lost their text after the first comma. The ISSM quoted them and added rules to the POA&M check, so a split milestone and an unrecorded past-due T&E finding now both fail. Tomás Herrera, ISSO, verified the fix on 2030-02-27, and POAM-2030-003 closed on that verification.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program's response to SAR-2029-01](response-sar-2029-01.md) | Real, in this repository |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |
| [The POA&M check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py), with its new rules (7) to (9), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/test_check.py) | Real, in this repository |
| The ISSM's marked draft and the SCA's addendum in eMASS | Notional |

## How It Was Verified

`python tools/authorization/intake.py --check` holds each response to its record and its dates. `python tools/poam/check.py` passes with the three milestones whole, and `python tools/poam/test_check.py` rejects a milestone a comma has split, a past-due T&E finding with no item, and a SAR finding with no item.
