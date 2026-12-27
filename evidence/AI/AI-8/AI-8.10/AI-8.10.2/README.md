# AI-8.10.2: System Prompt Change Control Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-06, on the demo clock |
| Story | [AI-8.10](https://github.com/jessestarkey/Kestrel/issues/907) |
| Issue | [#909](https://github.com/jessestarkey/Kestrel/issues/909) |
| Performed by | Priya Raman and Tomás Herrera, ISSOs |
| Approved by | Configuration Control Board, [CCB-2027-148](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-3 (partial) |

## What Was Done

Every prompt version records who asked for it, why, the ISSO who signed it off, and the board decision. The ISSO never approves a version they requested. A change to a prompt's roles or limits goes to the Configuration Control Board under the CMP.

An emergency version follows the CMP's emergency path. It records its justification at the change, and an ISSO reviews it within two business days. A rollback restores the previous version and is recorded as a new one.

The first version of each prompt went through this path. Tomás Herrera signed off the triage prompt, since its service runs in the data center, and Priya Raman signed off the three cloud prompts.

## Artifacts

| Artifact | Kind |
|---|---|
| [The version records](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/register.yaml) | Real, in this repository |
| [The CMP Configuration Control Board section](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| Merge requests for each version | Notional |

## How It Was Verified

- [The prompt check](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/check.py) fails when a prompt differs from its last approved digest, or when a version lacks its requester, rationale, or board decision. It also fails when its approver requested it, or when an emergency has no timely retrospective. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/prompts/test_check.py) breaks each rule.
