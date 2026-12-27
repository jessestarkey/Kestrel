# RC-3.5.3: Fallback Trigger Criteria and Activation Authority Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-13, on the demo clock |
| Story | [RC-3.5](https://github.com/jessestarkey/Kestrel/issues/1335) |
| Issue | [#1338](https://github.com/jessestarkey/Kestrel/issues/1338) |
| Performed by | Fleet Operations, with the Program Office |
| Approved by | Configuration Control Board, [CCB-2027-156](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CP-2(5) |

## What Was Done

Five observable conditions now start a fallback, and each names the role that observes it and the signal it reads. Two of the CP's earlier triggers, "the data center or the cloud hub is lost" and "identity is unavailable," named no signal. They now read as 30 minutes with no health probe answered from either other site, and sign-in failing at every site beyond the 4-hour recovery time.

A security incident starts a fallback only at severity 1 or 2 under IRP Section 2, and only when its containment isolates a site, a hub, or the data center. A fifth trigger covers the mission-planning agent being unavailable for 30 minutes or its model being withdrawn.

The program manager declares and ends a fallback, backed by the chief engineer, which matches the roster's fallback authority. Fleet Operations' operations lead may move the fleet to station-only operation at once, and the program manager confirms it within 4 hours. A fallback ends only when four conditions hold, so resuming early does not re-enter the fault.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fallback register](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/fallback.yaml), triggers and authority sections, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/contingency/check_fallback.py) | Real, in this repository |
| [CP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#5-restoration-testing-and-manualdegraded-mode-fallback), triggers, authority, and ending a fallback | Real, in this repository |

## How It Was Verified

- The check confirms each trigger names its observer, signal, and duration, that an incident trigger names its severities, and that every process falls back under at least one trigger.
- It confirms the declaring and ending roles match the roster, the immediate decision is confirmed within a stated time, and the CP lists every trigger and the end conditions.
