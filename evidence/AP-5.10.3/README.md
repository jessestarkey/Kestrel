# AP-5.10.3: Researcher Acknowledgment and Coordinated Disclosure Timeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the PSO and the foreign disclosure officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(11) (full) |

## What Was Done

DC3 agrees a disclosure date with the researcher at triage, using KESTREL's remediation estimate. KESTREL updates DC3 at each remediation milestone and at least every 30 days, so DC3 can keep the researcher informed. Because KESTREL is a restricted program, what it may say publicly is agreed with the PSO and the foreign disclosure officer at triage, rather than by going quiet later. The researcher is credited through DC3's acknowledgments unless they decline.

Each confirmed report in the program record carries its agreed disclosure date, or the researcher declining one, and whether the researcher takes credit.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program record's disclosure terms](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/program.yaml), with [the check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/check.py) and its test | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |

## How It Was Verified

- The check confirms the date is agreed at triage, DC3 is updated at least every 30 days, credit is offered, and every confirmed report records its disclosure date and credit decision.
- Its test rejects a confirmed report with no disclosure date and one with no credit decision.
