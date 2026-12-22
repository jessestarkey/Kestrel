# CO-1.1.3: Regulatory Landscape Monitoring and Update Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The PMO ISSE, Jordan Ellery, holds the watch by position. It sits each quarter in the same sitting as the AI regulatory watch, so one person notices both kinds of change. Each sitting checks DoD and CNSS issuances, OMB memoranda, and DISA's cloud guidance. It also checks the performer's contract file and the subcontract terms, since a flowed-down clause is the change most often missed. The supply chain lead tells the PMO ISSE of each contract modification as it happens.

The first sitting set the baseline. It found no contract modification that adds a clause, and it entered the workforce coding gap. Later sittings re-run the mapping as a diff against the register when an instrument is revised, a clause is added, or a holding changes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The regulatory requirement register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/regulatory.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_regulatory.py) and its test | Real, in this repository |
| [Regulatory Compliance Mapping](https://github.com/jessestarkey/Kestrel/wiki/Regulatory-Compliance-Mapping), generated from the register | Real, in this repository |
| [The Compliance Program Plan, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#1-regulatory-and-framework-requirement-mapping) | Real, in this repository |
| [The AI regulatory watch](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/regulatory.yaml), which names this watch as its partner | Real, in this repository |

## How It Was Verified

- The check fails if the watch names no position and holder, is not quarterly, or does not sit with the AI watch held by the same person.
- It fails if no sitting falls in the last quarter, or if a sitting skipped a source the watch lists, such as the contract file.
- Its test rejects a watch apart from the AI watch, an AI watch held by someone else, and a sitting that skipped the contract file.
