# CO-1.1.1: Regulatory/Framework Requirement Inventory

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

The PMO ISSE has inventoried the 13 instruments that bind KESTREL. Each entry records its basis, binding, contract, or voluntary, and the authority or contract clause that binds KESTREL to it. It also records the part of KESTREL the instrument reaches. Twelve are DoD or national issuances, and DFARS 252.204-7012 reaches KESTREL only through the performer's contract.

The register also lists nine holdings, such as CUI, personal information, and intelligence collection, and names the instruments each one brings into scope. When KESTREL takes on or drops a holding, the inventory can therefore be re-derived rather than rebuilt. Airworthiness, Section 508, and foreign disclosure are tracked in the register with their owners, since they are met outside the SADD. The DoD AI tailoring guide is inventoried here but decomposed in the AI regulatory mapping, which is the AI slice of the same register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The regulatory requirement register](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/regulatory.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_regulatory.py) and its test | Real, in this repository |
| [Regulatory Compliance Mapping](https://github.com/jessestarkey/Kestrel/wiki/Regulatory-Compliance-Mapping), generated from the register | Real, in this repository |
| [The Compliance Program Plan, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Compliance-Program-Plan#1-regulatory-and-framework-requirement-mapping) | Real, in this repository |
| The contract file and subcontract terms the PMO ISSE read | Notional, would exist in a live system |

## How It Was Verified

- The check fails if an instrument lacks a basis, an authority, a reach, or a trigger, or names a holding the register does not list.
- It fails if a holding triggers no instrument, or if an instrument is missing from Section 1's table in the plan.
- Its test rejects an unknown basis, an unlisted holding, an instrument the plan lacks, and an AI instrument the AI slice does not hold.
