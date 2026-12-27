# AP-2.19.3: Policy Violation Blocking and Exception Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-12, on the demo clock |
| Story | [AP-2.19](https://github.com/jessestarkey/Kestrel/issues/572) |
| Issue | [#575](https://github.com/jessestarkey/Kestrel/issues/575) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-3(1) (partial) |

## What Was Done

Every rule denies, so a violating pod is refused at admission and a violating manifest or plan fails the pipeline. An exception names one image by digest, one rule, the board's decision, and an expiry date. It goes into the [exemption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/exemptions.yaml) and the rule's constraint together, and Gatekeeper stops honoring it on its expiry date.

No admission exemption is approved today, so the constraints' exemption lists are empty. OpenTofu plan exemptions keep the path that decision CCB-2027-022 already uses, a decision tag on the resource checked against the same register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies), with their templates, constraints, and Gator tests | Real, in this repository |
| [The exemption register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/exemptions.yaml), with its admission section | Real, in this repository |
| [Decision CCB-2027-038](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| An approved exemption's decision and its lapse on the expiry date | Notional, would exist in a live system |

## How It Was Verified

- Gator 3.18.0, the Gatekeeper release the clusters run, passes all 13 test cases on Gatekeeper's own engine. They include a lookalike registry host, an outside init container, a missing memory limit, a writable root, and exemptions both current and lapsed.
- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms every rule denies, checks pods, and exempts only the system namespaces. It also confirms each rule's exemptions match the register, and the workflow tests the rules at the release the clusters run. Its test rejects 14 broken settings, such as an admission rule that only warns.
