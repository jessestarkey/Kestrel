# ID-1.1.2: Sponsor/Nomination and Identity Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | IT Operations, with the Program Office for sponsorship |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-12 (partial), IA-12(1) (full), IA-12(2) (partial), IA-12(3) (partial) |

## What Was Done

KESTREL verifies identity through sponsorship and four pieces of evidence, and never proofs anyone itself. The nomination is the CAC's sponsorship: each government employee's own component, the program office's Trusted Agents for performers, and the CSSP or the testing provider for its own staff. Vendors and partners are sponsored by a named KESTREL sponsor instead.

The evidence is the card's certificate, the DoD ID number it carries, the person's active record in their own organization's personnel extract, and an Account Enrollment request their team lead approves. The register records how each piece is validated. CSSP analysts and penetration testers have no personnel feed, so the enrollment playbook stages their accounts from the request alone and refuses to do so for any population that has one.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrollment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) | Real, in this repository |
| [The enrollment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml) | Real, in this repository |
| [AMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |
| [The DoD CAC issuance delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID-1.1.1/delivery-dod-cac.md) | Notional, labelled as such |
| The first Account Enrollment requests and their approvals | Notional, would exist in a live system |

## How It Was Verified

- [The enrollment check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_enrollment.py) fails if a CAC holder is proofed below IAL3, any route rests on proofing KESTREL performs, a status lacks a sponsor or an address of record, or the AMP states a different level or trigger. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_enrollment.py) proves it rejects 32 broken copies of the register, each for its own reason.
- [The playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) confirms the playbook stages only populations without a feed. It runs in the Validate infrastructure workflow's Ansible job.
