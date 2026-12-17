# GV-2.1.3: Policy Retirement/Supersession Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | The Configuration Control Board, for the Governance Program Charter's Section 1, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-1 (partial) |

## What Was Done

The policy framework now states how a document leaves force. A new version names the version it supersedes, and the superseded version leaves Confluence's working space the day the new one is published. It is archived read-only for 6 years. A document retired with no successor names what ends the need for it. Either way, the authority that approves the tier approves the retirement, and every population the document binds is told. Fleet Operations' operations lead destroys the ground segment's printed copies within 5 business days.

Policy written as code changes or is removed in the same merge request as the document it enforces. A new register in the framework lists each retired document with its last version, date, and successor or reason. KESTREL has retired none yet. The policy check fails if a retired document stays in the register or the working space, or names no successor or reason.

## Artifacts

| Artifact | Kind |
|---|---|
| [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml), the `lifecycle.retirement` block and the `retired` register | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), rule (8), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1, Retirement | Real, in this repository |
| Confluence's archive space and its restrictions | Notional |

## How It Was Verified

- The policy check passes on 20 documents, and its test rejects 29 broken frameworks.
- The new cases reject a retirement with no retention, one approved by the wrong authority, a retired page still in the working space, and a retirement with no successor or reason.
- A valid retired entry, checked by hand on a copy, passes.
