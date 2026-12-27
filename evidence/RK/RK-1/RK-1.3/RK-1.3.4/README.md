# RK-1.3.4: Risk Register Automation/Integration with POA&M and SCTM

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RK-1.3](https://github.com/jessestarkey/Kestrel/issues/1512) |
| Issue | [#1516](https://github.com/jessestarkey/Kestrel/issues/1516) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The register, the POA&M, and the SCTM each held their own records, linked by ID, with no check that the links agreed. The link between a risk and its POA&M items is now held once, on the register entry, and every other view is generated from it. The POA&M page and the OSCAL POA&M show each item's register entry, and the Risk Register page shows each control with its open risks and items beside its SCTM status.

A check holds the three stores to five rules. Every control named is in the SCTM, and a risk lists every control its items fix. No item is linked from two open risks. Every open authorization condition's item has an open risk. A risk still treating after all its items complete must be updated. The records stay where their authorities need them, since the POA&M stays in eMASS and the SCTM in OSCAL.

## Artifacts

| Artifact | Kind |
|---|---|
| [The links check and table writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/links.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_links.py) | Real, in this repository |
| [The POA&M page writer](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/wiki.py) and [the OSCAL POA&M builder](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/oscal.py), each carrying the register entry | Real, in this repository |
| [The Risk Register page](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), Section 4 | Real, in this repository |

## How It Was Verified

The check reports five risk-to-POA&M links, every control in the SCTM, and every open condition's item linked. Its test rejects six broken copies, among them a risk that omits a control its item fixes and an item linked from two risks. It also rejects an open condition whose item no risk links, and a risk left treating after its items complete. The POA&M page and the OSCAL POA&M checks pass after regeneration.
