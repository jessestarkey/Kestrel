# GV-5.7.3 Condition C6: The Open Board Conditions List

> **Notional system.** KESTREL is fictional. This record shows how the program met condition C6 of the government AO's decision on IATT-2028-EXT.

| Field | Value |
|---|---|
| Condition | C6 of [the decision on IATT-2028-EXT](../GV-5.7.4/decision-iatt-2028-ext.md), due 2030-01-31 |
| Delivered | 2030-01-31, on the demo clock |
| Prepared by | Marcus Oyelaran, ISSM, with Ruth Castellanos, chief engineer |
| Sent to | The government AO, through eMASS (Notional) |
| Status | Met, and C6 closed on 2030-01-31 |

## What Was Delivered

The AO asked for every open board condition at 2030-01-31, with the component each names and whether it carries test traffic. The list is the [open board conditions register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/board-conditions.yaml), and the [Open Board Conditions](https://github.com/jessestarkey/Kestrel/wiki/Open-Board-Conditions) page shows it in full.

It holds the 229 conditions open in the decision log on 2030-01-31. For each, the ISSM and the chief engineer named the component and the kind of condition. A confirm condition is a live confirmation of a design, a build condition is something to build or configure before use, and a decide condition names a decision, record, document, or person.

| Kind | Conditions |
|---|---|
| Confirm | 155 |
| Build | 42 |
| Decide | 32 |

| Test traffic standing | Conditions |
|---|---|
| A record shows the component carries test traffic | 0 |
| A record shows the component carries none | 4 |
| No record shows the standing | 193 |
| No component to carry traffic | 32 |

## What the Records Show

Only four conditions have a standing a record shows. They are CCB-2027-103, the two CCB-2027-116 confirmations, and CCB-2027-117, which the 2028-11 decision log review tied to condition C4 under RISK-2028-011. The risk owner's monthly updates state that their components carry no test traffic. In those words, the last such update is from 2029-08-29.

There is also a conflict in those records. The update of 2029-03-28 says two of the four were confirmed in March 2029, but it names neither, and the decision log still holds all four open. The list therefore keeps all four open, and the conflict goes to the Platform Team lead to settle at the next decision log review.

For the other 193 component conditions, no record shows whether the component carries test traffic. The monthly POA&M reviews stopped stating it in 2029-01, and no other record pairs a condition with its component's traffic. The list says so for each one rather than guessing. Thus no component was found carrying test traffic with an open confirmation, and nothing had to stop. However, the list cannot show that none does.

## What Follows

Condition C6's stop and report term continues under C4. A component found carrying test traffic with its confirm or build condition open stops that traffic the same day, and the ISSM tells the AO that day. The register's check fails an entry that shows such traffic without both dates.

Under C4's plan, each owning team establishes the standing of its not shown conditions by 2030-03-15. By 2030-04-07, the ISSM sends the AO every condition still open on 2030-03-31, from this same register. The monthly summary to the AO reads it too, so all three reports agree.

## How It Stays Current

The register keys each entry to a digest of its condition's text. `board_conditions.py --check` fails when the log holds a condition the register lacks, when an entry matches no open condition, or when a condition is reworded. After each board meeting the ISSM runs `--sync`, which adds an empty entry for each new condition and drops those closed. The check then fails until the ISSM and the chief engineer name the new entry's component and standing.

## Artifacts

| Artifact | Kind |
|---|---|
| [The open board conditions register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/board-conditions.yaml) | Real, in this repository |
| [Its check and page writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/board_conditions.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_board_conditions.py) | Real, in this repository |
| [The Open Board Conditions page](https://github.com/jessestarkey/Kestrel/wiki/Open-Board-Conditions) | Real, in this repository |
| The list as uploaded to eMASS, and the ISSM's cover note | Notional |

## How It Was Verified

`python tools/authorization/board_conditions.py --check` passes, matching all 229 open conditions to their entries. `python tools/authorization/test_board_conditions.py` rejects 13 broken copies, among them a missing entry, a reworded condition, a confirmation given no component, and traffic left running on an open confirmation.
