# DA-1.6.3: DRM Revocation and Expiration Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the foreign disclosure officer |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(8) (partial) |

## What Was Done

The foreign disclosure officer may withdraw any release, and the Security Team revokes it with the AIPService cmdlets under the release job's issuer. The mapper builds the revocation command from the content ID, so it is never typed by hand. Expiry needs no one to act.

Each quarter the Security Team wraps two test reports with a test label, revokes one, and lets the other expire after a day. It then confirms a test recipient is refused online at once, offline after the window, and on the expired report. A refusal that does not happen is a finding, worked as an incident. The first cycle is due by 2029-03-31.

Items to confirm on a live system:
- That the test label and its recipient group exist in the tenant before the first cycle.

## Artifacts

| Artifact | Kind |
|---|---|
| [The revocation exercise record](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rights-exercises.yaml) | Real, in this repository |
| The first quarterly cycle's content IDs and results | Notional |

## How It Was Verified

The check holds the exercise to a quarterly cadence with its own test label, and fails any recorded cycle where a refusal did not happen without a finding.
