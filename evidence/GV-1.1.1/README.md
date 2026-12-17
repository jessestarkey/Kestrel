# GV-1.1.1: Policy Framework Structure Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program manager, Dana Whitfield, with the PMO ISSE, Jordan Ellery |
| Approved by | Program manager, who signed the policy |
| Controls supported | PM-1 (partial) |

## What Was Done

The program office fixed KESTREL's three documentation tiers in the KESTREL System Security Policy, Section 1. A policy states what is required and who is accountable, a standard sets assessable values, and a procedure states steps. The program manager approves the policy, the Configuration Control Board approves standards unless the AO reserves one, and the ISSM approves procedures.

Each tier cites the one above it by name and version. The policy cites the parent organization's enterprise cybersecurity policy, which arrived as the delivery recorded beside this file. The program manager then signed the policy as version 1.0, and the Supply Chain Risk Management Plan now cites it by name.

## Artifacts

| Artifact | Kind |
|---|---|
| [The KESTREL System Security Policy](https://github.com/jessestarkey/Kestrel/wiki/System-Security-Policy), generated from [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml) | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/wiki.py) | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1 | Real, in this repository |
| [The enterprise policy delivery record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-1.1.1/delivery-enterprise-policy.md) | Notional |
| The signed policy in Confluence | Notional |

## How It Was Verified

- The check fails unless there are exactly three tiers, ranked in order, and only the system security policy sits in the policy tier.
- It fails on a procedure that names no standard above it, and on a policy dated before the enterprise policy it sits beneath was received.
- Its test rejects 15 broken frameworks, and the page generator fails if the policy page differs from the file.
