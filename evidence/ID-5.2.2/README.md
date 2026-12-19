# ID-5.2.2: AMP Compliance Finding Remediation and Escalation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

Every variance the reconciliation finds is entered in a variance register with a named owner, the run and kind that found it, and a status. A variance closes when the configuration is fixed, or when the AMP is revised through the Configuration Control Board, whichever is right. One still open 30 days after it was found is escalated to the ISSM, who carries it into the POA&M or sends it to the Risk Acceptance Process. A monthly report's variances must each have an entry, so none is dropped between the report and the register.

The four variances from the first run are closed. In each, the configuration was stricter than the AMP stated, so the AMP was revised in Sections 2, 6, and 10 rather than weakening the configuration.

## Artifacts

| Artifact | Kind |
|---|---|
| [The variance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp-variances.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_amp_variances.py) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Sections 2, 6, and 10 and the Compliance Verification Cross-Reference | Real, in this repository |

## How It Was Verified

- The check fails on a variance owned by a team, naming an unknown determination, open past 30 days, escalated before 30 days or to a POA&M item that does not exist, or closed with no remediation. It also fails on a report variance the register lacks. The reconciliation's test rejects each.
- Every identity check that reads the AMP still passes on the revised sections.
