# AP-4.5.2: Automated Go/No-Go Gate Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-4.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial), RA-7 (partial) |

## What Was Done

A release gate job runs on the protected release runner before the release key signs anything. It fetches each scan job's report by job name, reads the findings already dismissed in GitLab, and verifies the image signature. It rescans nothing.

The gate applies the model and returns block, refer, proceed, or proceed under override. It writes a decision record with the score and every finding counted, which goes into the release bundle so the signed manifest carries it. The job cannot be allowed to fail.

## Artifacts

| Artifact | Kind |
|---|---|
| [The gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_gate.py), [its inputs](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_gate_inputs.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_release_gate.py) | Real, in this repository |
| [The release gate template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/release-gate.gitlab-ci.yml) | Real, in this repository |
| Decision records from live releases | Notional |

## How It Was Verified

- The gate's test runs 23 cases against fixed reports, covering each block, a refer, a proceed, dismissals, the exposure doubling, and each evidence failure.
- The model check fails when the template drops the release runner, the tag rule, or its decision record, or adds a scanner command.
- The GraphQL dismissal query and the artifact download are to be confirmed on the live GitLab instance.
