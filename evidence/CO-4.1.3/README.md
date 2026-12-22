# CO-4.1.3: PII Accuracy and Correction Request Handling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [CO-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (privacy officer), Mei Hartigan |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-22 (full), AC-3(14) (full), SI-18 (full), SI-18(4) (full) |

## What Was Done

A person now opens a Privacy Record Request in the service desk to see the records KESTREL holds about them, or to correct or amend them. The request records the records concerned, the correction sought, the system of record, the disposition, and every system notified. It is acknowledged within 10 working days. A disputed correction goes to the privacy officer, and a denied amendment may be appealed to the DoD component privacy office, whose terms are in the delivery record beside this file.

Before the request type opened, the privacy officer and IT Operations walked two exercise requests through it. In the first, a stale team attribute was corrected in Active Directory and confirmed in Entra ID, CyberArk, and the service desk, the three systems the inventory says receive it. In the second, a misspelled surname was redirected to its source, since CAC attributes are corrected in DoD's personnel records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privacy program record](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/program.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/privacy/check_program.py) and its test | Real, in this repository |
| [The Privacy Program Charter and Policy, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Privacy-Program-Charter-and-Policy#3-pii-accuracy-and-correction-request-handling) | Real, in this repository |
| [The component privacy office delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/CO-4.1.3/delivery-component-privacy-office.md) | Notional, labelled as such |
| The Privacy Record Request type in Jira Service Management | Notional, would exist in a live system |

## How It Was Verified

- The check fails if the request type omits the disposition or systems notified, promises more than 10 working days, or is not named in the charter.
- It fails if a logged request was acknowledged late, closed before it arrived, or was approved without reaching every system the inventory lists.
- It fails if a request not approved gives no reason, or a dispute was decided by anyone but the privacy officer.
