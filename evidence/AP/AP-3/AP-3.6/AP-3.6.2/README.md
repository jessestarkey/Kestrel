# AP-3.6.2: Crash/Finding Triage and Remediation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AP-3.6](https://github.com/jessestarkey/Kestrel/issues/616) |
| Issue | [#618](https://github.com/jessestarkey/Kestrel/issues/618) |
| Performed by | Mission teams and Data Team, with the Security Team (ISSO) |
| Approved by | Configuration Control Board, [CCB-2027-163](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A triage script groups each run's crashes by signature: the sanitizer's error kind or the Java exception, and the top three frames in the project's own code. A recorded signature only adds a count. A new one fails the triage job and becomes a draft finding with its smallest reproducer by digest.

The ISSO and the owning team's lead then rate exploitability on five levels, since that stays human judgment. The rating sets the finding's VPMP inputs, so it takes a tier, a deadline, and a place in the remediation ranking like any other finding. It goes to the owning team's backlog as a confidential issue and closes only when the reproducer replays cleanly against the fix.

No crash has been triaged yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The triage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/fuzz_triage.py) | Real, in this repository |
| [The fuzz register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/fuzz.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_fuzz.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_fuzz.py) | Real, in this repository |
| [ASP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene) | Real, in this repository |

## How It Was Verified

- The test groups two overflow inputs into one signature with the smaller reproducer, groups a Jazzer exception by its project frames, and treats a known signature as a duplicate.
- The check fails a finding whose tier differs from the VPMP model, one with no minimized reproducer, one sent to the wrong team, and a closed one with no clean replay.
