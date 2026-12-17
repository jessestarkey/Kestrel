# AP-3.3.1: ASD STIG Checklist Mapping to Application Controls

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-3.3](https://github.com/jessestarkey/Kestrel/issues/603) |
| Issue | [#604](https://github.com/jessestarkey/Kestrel/issues/604) |
| Performed by | PMO ISSE, with the mission teams and the ML Team |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

[The extraction script](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/extract.py) reads DISA's ASD STIG, Version 6 Release 5, benchmark date 2026-09-30, into [a rule list](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/asd-v6r5.json) with each rule's ID, category, title, and CCIs. The archive's SHA-256 digest is recorded with it. The list holds 286 rules: 34 CAT I, 230 CAT II, and 22 CAT III.

[The mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/mapping.yaml) gives every rule a disposition. 247 are met, each by a named implementation. That is a requirement in the requirement register, a coding standard rule, a runtime baseline setting, or another control the repository holds. 35 are not applicable, each with its reason, such as KESTREL publishing no SOAP or SAML service. Four are deviations awaiting the board, each with an expiry within a year.

The four deviations are the concurrent session limit, the last logon notice, the quarterly CM repository access review, and IPv6 support. The AMP reviews developer access every six months rather than every three, and the network design runs IPv4 only.

## Artifacts

| Artifact | Kind |
|---|---|
| [The mapping](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/mapping.yaml), [the rule list](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/asd-v6r5.json), [the check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/asd-stig/test_check.py) | Real, in this repository |
| [ASP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene), ASD STIG compliance | Real, in this repository |
| The board decision on the four deviations, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) | Notional, would exist in a live system |

## How It Was Verified

- The check confirms the mapping covers all of DISA's 286 rules and no others, every implementation it names exists, every not-applicable rule gives its reason, and every deviation names its decision and expiry. It also confirms the ASP names the mapping.
- Its test rejects 20 broken mappings, such as a missing rule, an implementation the repository lacks, and a deviation with no expiry.
