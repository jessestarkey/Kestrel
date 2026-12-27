# AP-3.3.3: STIG Finding Remediation Within CD Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-3.3](https://github.com/jessestarkey/Kestrel/issues/603) |
| Issue | [#606](https://github.com/jessestarkey/Kestrel/issues/606) |
| Performed by | Mission teams and the ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's CM-6 claims rest on the mapping and the scan |

## What Was Done

The release gate now reads the ASD STIG scan as an input. [The release risk model](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/model.yaml) maps CAT I to Critical, CAT II to High, and CAT III to Low, and lists ASD STIG among the scanners whose High findings block. An open or unreviewed CAT I or CAT II rule therefore halts the release until the team fixes it or the board approves a deviation.

[The gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/release-gate.gitlab-ci.yml) reads the scan's report, and the gate now waits for the stage runtime baseline check too. The ASP's blocking list and score table changed to match, and the earlier design, where an ASD High scored 8 points without blocking, is gone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release risk model](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/model.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/check.py), and [the gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/release-gate.gitlab-ci.yml) | Real, in this repository |
| [ASP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene), Conditions that block outright | Real, in this repository |
| A release blocked by an open CAT II rule, and its decision record in the bundle | Notional, would exist in a live system |

## How It Was Verified

- The release risk check confirms the model's blocking scanners match the ASP's list word for word, and that the template lists every gate job. Its test rejects 13 broken copies.
- The ASD STIG check confirms every category maps onto the gate scale and that CAT I and CAT II block.
