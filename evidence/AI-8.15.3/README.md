# AI-8.15.3: Memory Content Screening and Poisoning Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-8.15](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Owen Pritchard, Platform Team lead, with Priya Raman, ISSO |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

Every note is screened when it is stored and again when it is recalled. The memory module runs LLM Guard's two model-free scans itself: hidden characters, including Unicode tag characters, and eight instruction patterns, plus encoded runs. The guard's injection classifier then scores the note, and a guard that does not answer refuses it.

A recalled note is screened before it can influence an action. It enters the prompt between markers that name it as data, and the sandbox action policy still decides every action it leads to. A note that passed when written but fails now is dropped and logged, which catches poison planted before the patterns improved.

Three Splunk detections read the memory records. A write from processed content alerts the Security Team at high severity, as the signature of memory poisoning, and the analyst follows runbook AR-07. An entry failing its seal alerts at high severity, and a note the screen refuses alerts the Platform Team at medium.

The injection classifier's model is still returned under catalog request AICR-2028-001. The register names that request, and the check keeps memory off until it is approved.

## Artifacts

| Artifact | Kind |
|---|---|
| [The memory module's screen](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.py) | Real, in this repository |
| [The memory register's scanners and patterns](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/memory.yaml) | Real, in this repository |
| [The memory detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/agent-memory.yaml), rendered into the detections app | Real, in this repository |
| [AISP Section 9](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#9-agent-memory-scopes-and-retention) | Real, in this repository |
| The self-hosted LLM Guard service with its injection classifier | Notional, would exist in a live system |

## How It Was Verified

- [The memory module's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/test_memory.py) refuses an injected instruction, a standing order, a fetch to an address, a tag character, a zero-width character, and an encoded run. It stores none of them.
- The same test shows the classifier's refusal, a silent guard refusing the write, and a note the screen now refuses dropped on recall with a screen record.
- [The memory check](https://github.com/jessestarkey/Kestrel/blob/main/infra/coding-agent/check_memory.py) fails a screen that fails open, a pattern that does not compile, and a detection set without the processed-content search.
- The injection suite's memory path (INJ-MEMORY) already routes memory-write effects to this screen, so its findings tune the patterns.
