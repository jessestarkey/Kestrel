# AP-4.5.3: Risk Acceptance and Exception Workflow for Threshold Overrides

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

A release the gate blocks or refers proceeds only under an override that cites a granted acceptance from the Risk Acceptance Process. Releases are CCSD row 10, so the PMO ISSE may accept only a Very Low residual and anything higher goes to the government AO. The team whose release is blocked never decides it.

The gate applies an override only while its acceptance is in force and only when it names every finding the release carries. A secret, missing evidence, or a failed gate job is never overridden. No release has needed an override yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The override file](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/release-risk/overrides.yaml) | Real, in this repository |
| [The Risk Acceptance Process](https://github.com/jessestarkey/Kestrel/wiki/Risk-Acceptance-Process) and [its register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/acceptances.yaml) | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, Overrides | Real, in this repository |

## How It Was Verified

- The model check fails on an override whose acceptance is missing, of another kind, for another release, outside CCSD row 10, or covering a never-overridden condition.
- The gate's test proves an expired acceptance, one that misses a finding, and one for another release all leave the release blocked.
