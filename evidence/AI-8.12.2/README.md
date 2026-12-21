# AI-8.12.2: Model Weight Extraction Resistance Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.12](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the ML Team and the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity tests its sibling's mechanism |

## What Was Done

The onboard model register now sets the yearly extraction test. The penetration testing provider tries to recover the weights from a spare aircraft, never a fielded one, with Fleet Operations and the ML Team. It works through five paths: storage, memory, the debug and JTAG interfaces, inference timing, and power draw. A change to the aircraft's compute hardware, the enclave's firmware, or the model's format starts a new test.

Each report states what each path cost and what fraction of the model it yielded, and whether the content key fell. It also cites the manufacturer's enclave evaluation with its scope, which leaves power analysis to this test. Any recovery is entered in the program risk register against the fielding decision. The first annual cycle is scheduled for 2029, and the check holds each recorded run to every path and its risk entry.

Items to confirm on a live system:
- The first test on the spare aircraft, recorded as a run in the register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The onboard model register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/onboard-models.yaml), validation block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_onboard_models.py) | Real, in this repository |
| [The AI/ML Security Plan, Section 5](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#5-ot-and-safety-critical-ai-risk-assessment-and-architecture), extraction testing | Real, in this repository |
| The first extraction test report | Notional, would exist in a live system |

## How It Was Verified

- The onboard model check confirms the test is annual and on change, on a spare aircraft, through all five paths, and that its report states cost, yield, and the evaluation's scope.
- It confirms any recovery enters the risk register, and every recorded run has a result for each path.
- Its test rejects a biennial test, a test on a fielded aircraft, a path left untested, and a run missing a path.
