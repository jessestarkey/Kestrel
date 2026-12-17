# ID-1.1.4: Contractor and Foreign National Identifier Marking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-4(4) (full) |

## What Was Done

Each identity is marked when it is bound to its authoritative record, in four extension attributes: affiliation, personnel category, citizenship, and authoritative source. Affiliation marks the CSSP, penetration testers, vendors, and partners as non-organizational users. Personnel category, taken from the person's DEERS record, marks contractors. Any citizenship code other than USA marks a foreign national, and the display name carries a prefix such as CTR or PTR GBR.

Microsoft documents that Entra Connect Sync carries `extensionAttribute1` to 15 to Entra ID, while it does not list `employeeType` among the attributes it synchronizes. KESTREL therefore marks in extension attributes. The personnel sync writes the marks for staff, the enrollment playbook for the CSSP and penetration testers, and the vendor account playbook now marks each vendor account too. A change of mark is a re-proofing trigger.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [The personnel sync playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) | Real, in this repository |
| [The vendor account playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/create-vendor-account.yml) | Real, in this repository |
| [AMP Appendix](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#appendix-reference-catalogs-and-configuration-data) | Real, in this repository |

## How It Was Verified

- The enrollment check fails if two marks share an attribute, a mark is not an extension attribute, two statuses share a prefix, or an outside party is not marked non-organizational.
- [The sync decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_personnel_sync.py) confirm the display names, including a foreign national's code.
- The synchronized attributes were checked against Microsoft Learn's Entra Connect Sync attribute reference and the Microsoft Graph user resource.
