# AP-3.2.4: Finding Triage and Remediation SLA

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (Priya Raman, ISSO) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11 (partial) |

## What Was Done

DAST findings adopt the VPMP's remediation tiers, and the ASP documents only how a first-party finding enters them. The finding is not in KEV, its exposure comes from intake, and the Security Team rates it at triage. An untriaged finding takes the fastest tier the table allows.

Triage dismisses noise in GitLab's vulnerability report with a reason. A confirmed finding that misses its tier goes through Risk Acceptance Process or becomes a POA&M item. The findings run tiers each open DAST finding this way and shows its deadline on the unified dashboard.

## Artifacts

| Artifact | Kind |
|---|---|
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5, DAST findings | Real, in this repository |
| [The VPMP decision table](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/tiers.yaml) | Real, in this repository |
| [The findings run](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/aggregate.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/test_findings.py) | Real, in this repository |
| The Security Team's triage records in GitLab | Notional |

## How It Was Verified

- The findings test confirms an unrated first-party finding in a public mission-critical application is tiered 3-day by the VPMP table, and that its deadline follows from the tier.
- The release risk check still passes, so a dismissed DAST finding leaves the gate's count as Section 5 says.
