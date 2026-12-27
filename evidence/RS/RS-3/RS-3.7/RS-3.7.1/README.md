# RS-3.7.1: Lessons Learned Framework

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [RS-3.7](https://github.com/jessestarkey/Kestrel/issues/1276) |
| Issue | [#1277](https://github.com/jessestarkey/Kestrel/issues/1277) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The review that follows an incident is now recorded in the improvement register as well as IRP Section 7, and a check holds the two together. Every incident of severity 1 or 2 gets one, and the incident lead may call one for any other, such as a recurring severity 3. It convenes within 10 business days of closure.

The incident lead runs it, with the responders, the owning team's lead, the performer engineers who own the affected system, and the CSSP. Fleet Operations joins when the fleet was involved, and the ML Team when a model was. The review is blameless, and its findings are written against the detection, the procedure, or the architecture, never a person. Design findings go to the PMO ISSE, who decides whether the SADD changes. Each review is a Confluence page linked from the incident record.

## Artifacts

| Artifact | Kind |
|---|---|
| [The review terms in the improvement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/improvements.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_improvement.py) and its test | Real, in this repository |
| [IRP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#7-response-performance-metrics-and-continuous-improvement) | Real, in this repository |

## How It Was Verified

- The check confirms the review follows every severity 1 and 2 incident, convenes within the interval IRP Section 7 states, and is blameless. It also confirms the review writes findings against detection, procedure, and architecture, and sends design findings to the PMO ISSE.
- Its test rejects a review that skips severity 2, one slower than the IRP, one that assigns blame, and design findings kept in the Security Team.
