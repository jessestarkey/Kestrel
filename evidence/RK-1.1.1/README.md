# RK-1.1.1: Risk Assessment Methodology Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-18, on the demo clock |
| Story | [RK-1.1](https://github.com/jessestarkey/Kestrel/issues/1504) |
| Issue | [#1505](https://github.com/jessestarkey/Kestrel/issues/1505) |
| Performed by | PMO ISSE |
| Approved by | PMO ISSE, as the charter's Approval section assigns |
| Controls supported | PM-9 (partial) |

## What Was Done

KESTREL scores risk with one semi-quantitative method based on NIST SP 800-30. Likelihood and impact each run from 1 to 5, with the evidence a scorer must hold for each likelihood score, and impact anchored to the CCSD's categorization, mission effects, and privacy harm. Their product falls into one of five bands from Very Low to Very High, and a likely exposure of the row 13 key material reaches the top band.

The PMO ISSE approved the method as Section 1 of the Risk Management Program Charter on 2027-11-18. Version 0.3 also names every plan that uses its ratings: the SCRM Plan, the VPMP, the AISP, and the ASP's release score. A change to a scale therefore updates each of them in the same cycle.

## Artifacts

| Artifact | Kind |
|---|---|
| [Risk Management Program Charter, Section 1, Risk Assessment Methodology](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#1-risk-assessment-methodology), version 0.3 | Real, in this repository |
| The PMO ISSE's approval record in Confluence | Notional, would exist in a live system |

## How It Was Verified

- Every product of the two scales falls in one band and no more, and the top band is reachable, since a likely key exposure scores 4 × 5 = 20.
- The SCRM Plan, the VPMP, the AISP, and the ASP each refer to this scale for their ratings rather than defining their own. The charter now names each of them as a user of its units.
- The Home check confirms the charter's Home row shows its current version, 0.3, after the check was widened to read the charters' Version cells.
