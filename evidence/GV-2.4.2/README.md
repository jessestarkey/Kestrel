# GV-2.4.2: User Acknowledgment Collection and Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.4](https://github.com/jessestarkey/Kestrel/issues/1389) |
| Issue | [#1391](https://github.com/jessestarkey/Kestrel/issues/1391) |
| Performed by | Marcus Oyelaran, ISSM, with IT Operations for the playbooks |
| Approved by | The government AO, for the charter's Section 7, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PL-4 (partial) |

## What Was Done

Every person now signs the rules of behavior before their account is enabled, rather than after first sign-in. Before this, enrollment enabled the account once the card was bound, and the acknowledgment gated only the first role. The person now signs the current version with their CAC, ECA certificate, or partner credential, and the signed form is attached to the Account Enrollment request or the vendor's request. An ISSO validates the signature before the request is approved. The enrollment and vendor account playbooks then refuse to enable an account without a record of the current version, and write the record to the account as the version, the date, and the request. The access request still asks for the acknowledgment before any role, as a second gate.

The access prerequisites register holds the cycle. Each person signs again every year and within 30 days of a new version, through the Rules of Behavior Acknowledgment request. A daily sweep reads every marked account's record, and a decider names who is reminded at 30, 14, and 7 days, who is held, and whose hold clears. The record sits in its own extension attribute, so it travels to Entra ID with the account. The register is built for more than one prerequisite. Training can join it with its own attribute, and the playbooks and the decider will act on it unchanged.

Before the sweep's first run, the ISSOs collected a signed copy of version 1.0 from every person who already held an account, and recorded each one through the sweep's record mode. The first sweep therefore runs against a current record on every enabled account.

## Artifacts

| Artifact | Kind |
|---|---|
| [`prerequisites.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.yaml), [the decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_prerequisites.py) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_prerequisites.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_prerequisites.py) | Real, in this repository |
| [`verify-prerequisites.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-prerequisites.yml), the gates in [`enroll-person.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml) and [`create-vendor-account.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/create-vendor-account.yml), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/prerequisites.yml) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 7, and AMP Section 1 | Real, in this repository |
| Each signed form, the acknowledgment requests, and the records collected from current account holders | Notional |

## How It Was Verified

- The decider's test covers a current record, a reminder at 30 days and none at 13, a lapse a day past the year, and a missing or unreadable record. It also covers a superseded version past its 30 days, a version not yet in effect, and a staged account left alone.
- The playbook test confirms that enrollment and vendor account creation refuse a request before the account is enabled, and that the sweep never changes a Tier 0 account.
- The register check rejects a record on an enrollment mark, a cycle longer than a year, a revision window longer than 30 days, and reminders that do not count down.
