# DE-1.8.4: Compromised Account Identification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.8](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(5) (partial) |

## What Was Done

A detection now raises an account showing two or more kinds of compromise indication within a day. The kinds are a risk detection, a token anomaly, an exposed credential, a takeover change such as a new authenticator, and a leaked credential.

The exposure intake job now writes a credential exposure record for each leaked credential that names an account. The CSSP's breach notices arrive the same way through the indicator playbook. A raised account is disabled and its sessions revoked under the IRP's account row. No runbook yet covers a compromised person account beyond that action.

## Artifacts

| Artifact | Kind |
|---|---|
| [The identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_identity_detection.py), with its test | Real, in this repository |
| [The exposure intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/exposure.py), with its test | Real, in this repository |
| [The leak monitoring account match delivery](delivery-leak-account-match.md) and [the CSSP breach notice delivery](delivery-cssp-breach-notices.md) | Notional |
| [AMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#7-session-and-risk-based-access) | Real, in this repository |

## How It Was Verified

- The check confirms the detection reads every signal's risk types and both exposure sources, and that its response is a SOAR action under the IRP row it names.
- The exposure test confirms a leaked credential naming an account becomes one record.
