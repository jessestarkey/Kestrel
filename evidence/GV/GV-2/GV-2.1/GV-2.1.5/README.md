# GV-2.1.5: Policy-as-Code Implementation for Machine-Enforceable Policies Where Applicable

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/1374) |
| Issue | [#1379](https://github.com/jessestarkey/Kestrel/issues/1379) |
| Performed by | Security Team (ISSM), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

KESTREL already enforced policy as code in Azure Policy, OPA, and Gatekeeper, but nothing tied a policy file to the approved statement it enforces. An index now records 18 statements from the CMP, KMP, ASP, AISP, and DMP. Each statement holds its text as the plan states it, the values a system can check, and the policy files that enforce it.

A check holds the index to the plans and the code. Every policy file in scope must be claimed by a statement or excluded with a reason. Each statement's text must still appear in its plan's section, and each value must still appear in the code. Each policy file must cite a SIP activity. Fielded controllers stay outside the index, since IT/OT Zone and Conduit Segmentation carries the machine-enforceable slice there.

## Artifacts

| Artifact | Kind |
|---|---|
| [The policy-as-code index](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/as-code.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check_as_code.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check_as_code.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1 | Real, in this repository |

## How It Was Verified

The check reports 20 statements covering all 102 policy files. Its test rejects eleven broken copies, among them an unclaimed policy file, a statement whose text left its plan, and a value no longer in the code. It also rejects a policy file with no activity citation, and a charter that no longer names the index.
