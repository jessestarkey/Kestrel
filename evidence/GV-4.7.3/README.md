# GV-4.7.3: Assistant Data Boundary and Fallback

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [GV-4.7](https://github.com/jessestarkey/Kestrel/issues/1662) |
| Issue | [#1665](https://github.com/jessestarkey/Kestrel/issues/1665) |
| Performed by | Marcus Oyelaran, ISSM, with Tomás Herrera, ISSO |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None |

## What Was Done

The triage assistant runs on the foundation model, Azure OpenAI in Azure Government at IL5, which may receive CUI. It may send only alert fields, CCSD row 14, which the vendor API register permits for AIUC-006. Nothing from the IL6 side, raw collection, credentials, or key material in an event ever goes.

When the model is unavailable, analysts triage from the raw finding under IRP Section 2, as they did before the assistant. The first fallback exercise is due by 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The use case inventory, AIUC-006 boundary and fallback](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) | Real, in this repository |
| [The vendor API register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-apis.yaml) | Real, in this repository |
| The fallback exercise record | Notional |

## How It Was Verified

- [The assistant check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_assistants.py) fails when the boundary names a model the use case does not run, or a row the vendor register does not permit or prohibits. It also fails when the fallback exercise is overdue. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_assistants.py) breaks each rule.
