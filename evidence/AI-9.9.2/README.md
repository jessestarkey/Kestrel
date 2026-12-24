# AI-9.9.2: Out-of-Cycle Re-Testing on Model, Agent, or Suite Change

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-9.9](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the ML Team and mission teams |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5 (partial) |

## What Was Done

The [re-testing register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml) lists three events that start a re-test at once, each with the sources that detect it. A provider model change is seen in the daily pin comparison, the provider's notices, and a canary failure on an unchanged configuration. An agent change covers its tools, memory, orchestration, and input trust, including a tool that appears without a person adding it. A suite change covers the monthly jailbreak corpus refresh and any new attack the board approves.

The [re-test tool](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) names the targets and classes each event re-tests. A provider model change or an agent change also goes to Security Impact Analysis through the SIA intake. Whether a target stays in use during the re-test is decided in advance by level, as AISP Section 3's table sets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The triggers and their detection sources](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retesting.yaml) | Real, in this repository |
| [The trigger function](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/retest.py) | Real, in this repository |
| [AISP Section 3](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology), out-of-cycle re-testing | Real, in this repository |
| Each out-of-cycle re-test | Notional, from the first trigger after certification |

## How It Was Verified

- The tool test re-tests every foundation use case on a provider change, with an SIA, and only the detection models on a new evasion technique, without one.
- The check rejects a trigger whose detection source does not exist and an agent change kept from the SIA.
