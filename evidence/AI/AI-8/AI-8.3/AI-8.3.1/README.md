# AI-8.3.1: Third-Party Model API Data Governance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-8.3](https://github.com/jessestarkey/Kestrel/issues/882) |
| Issue | [#883](https://github.com/jessestarkey/Kestrel/issues/883) |
| Performed by | ISSM Marcus Oyelaran, with the ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9(5) (partial) |

## What Was Done

The vendor API register records what may be sent to the Azure OpenAI deployments, by CCSD Section 2 row and use case, with retrieved context counted as sent. Rows 3, 5, 9, and 14 may be sent, while rows 1, 6, 12, 13, and 15 never may. The provider's terms are recorded: IL5 US Gov regions only, no retention under the abuse monitoring exemption, no training use, and deletion on retirement.

Each permitted row keeps the retention the DMP's schedule sets for it. The ISSM reconfirms the terms each year. AISP Section 2 now states the permitted rows and the reasoning.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor API register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-apis.yaml) | Real, in this repository |
| [AISP Section 2](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/wiki/AI-ML-Security-Plan.md) | Real, in this repository |

## How It Was Verified

- [The vendor API check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_apis.py) fails a row the CCSD lacks, raw collection allowed, a use case on the API with no row on record, a row with no DMP retention, and an unconfirmed retention exemption. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_apis.py) proves each.
- The CCSD's notes name the foundation model for rows 3 and 9 only. Rows 5 and 14 also reach it, through the mission-planning agent and alert triage, so the CCSD's notes are passed to the PMO ISSE to update.
