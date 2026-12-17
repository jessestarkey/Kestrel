# GV-1.1.3: Policy Taxonomy and Scope/Applicability Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE, Jordan Ellery |
| Approved by | Program manager, who signed the policy |
| Controls supported | PM-1 (partial) |

## What Was Done

Every document in the framework is classified in the policy's Section 4 register, 19 in all, each with its tier, owner, locations, and populations. The policy binds seven locations and five populations, and no document binds a value the policy does not define.

The scope names the ground segment as KESTREL's control-system enclave, so the ground control stations and launch equipment are bound by name. KESTREL has no air-gapped enclave, and the policy says so, binding aircraft that operate disconnected as part of the fleet. The IL6 enclave and the parent organization's facilities are listed as outside the policy.

## Artifacts

| Artifact | Kind |
|---|---|
| [The KESTREL System Security Policy](https://github.com/jessestarkey/Kestrel/wiki/System-Security-Policy), generated from [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml) | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/wiki.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1 | Real, in this repository |

## How It Was Verified

- The check fails when the policy binds less than every scope value, or a document names a location or population the policy does not define.
- It fails when the scope does not name the control-system enclave or does not state the air-gapped case.
