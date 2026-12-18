# AP-5.8.2: Audit Finding Remediation and Rotation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-5.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(7) (partial) |

## What Was Done

The Security Team closes each runtime secret finding with a disposition record, and a check holds each closed record to three rules. An exposed credential is rotated and its old value revoked, never only deleted, and its consumer moves to a registered vault secret. An idle or unissued secret is retired only after someone confirms nothing calls it, and it leaves the register. Someone other than the person who rotated it verifies the consumer still works.

No disposition is recorded yet, since the audit has not run against a live cluster.

## Artifacts

| Artifact | Kind |
|---|---|
| [The disposition template](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secret-dispositions/TEMPLATE.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_secret_dispositions.py), and [the check's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_secret_dispositions.py) | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), closing a secret finding | Real, in this repository |
| The disposition records | Notional, would exist in a live system |

## How It Was Verified

- The disposition check's test rejects an exposure only deleted, a retirement left in the register, and a verifier who also rotated the credential.
