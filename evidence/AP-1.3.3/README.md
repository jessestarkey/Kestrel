# AP-1.3.3: Requirements Validation Against Threat Model

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-8 (partial), SA-17 (partial) |

## What Was Done

The PMO ISSE checked the requirement set against every threat model the register marks as modeled. The Confluence model's abuse cases and High risk findings added five requirements the control-derived set had missed, APR-003, APR-007, APR-013, APR-014, and APR-024.

Every modeled threat now names what mitigates it. An ASVS-keyed abuse case names a requirement, or the outcome that holds it, such as token replay under ID-2.6. A control-keyed abuse case and each Critical or High risk category name their outcome or requirements. A new modeled threat model reopens the check until its threats are mapped.

## Artifacts

| Artifact | Kind |
|---|---|
| [The requirements file](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/requirements.yaml), its threats section | Real, in this repository |
| [The threat model register](https://github.com/jessestarkey/Kestrel/blob/main/threat-models/register.yaml) and the Confluence model | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 2, Validation against the threat models | Real, in this repository |

## How It Was Verified

- The check fails on an ASVS abuse case with no citing requirement and no held-elsewhere entry, and on a control-keyed abuse case with no named outcome.
- It fails on a Critical or High risk category in a model's gate snapshot with no mapping, and on an outcome that is not in the SIP's outcome list. Its test proves each.
