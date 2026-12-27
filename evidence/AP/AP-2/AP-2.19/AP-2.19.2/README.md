# AP-2.19.2: Policy Rule Authoring and Version Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-12, on the demo clock |
| Story | [AP-2.19](https://github.com/jessestarkey/Kestrel/issues/572) |
| Issue | [#574](https://github.com/jessestarkey/Kestrel/issues/574) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SA-15 (partial), PL-9 (partial) |

## What Was Done

KESTREL's admission rules are now code in the repository, reviewed like any other change. They refuse a pod whose image is not from Artifactory, or whose containers lack CPU and memory limits or a read-only root filesystem, as the ASP's runtime baseline requires. Each rule has Gator tests against pods it must refuse and pods it must admit, and the Validate infrastructure workflow runs them.

The tests caught a real fault before any cluster did. Gatekeeper 3.18 rejects the rego.v1 import, so the rules use the older syntax it accepts. However, the policy files are not yet on a list of sensitive paths, since the pre-merge sensitive file check is not built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/policies), with their templates, constraints, and Gator tests | Real, in this repository |
| [Decision CCB-2027-038](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The merge requests that change a rule, with their reviews | Notional, would exist in a live system |

## How It Was Verified

- Gator 3.18.0, the Gatekeeper release the clusters run, passes all 13 test cases on Gatekeeper's own engine. They include a lookalike registry host, an outside init container, a missing memory limit, a writable root, and exemptions both current and lapsed.
- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms every rule denies, checks pods, and exempts only the system namespaces. It also confirms each rule's exemptions match the register, and the workflow tests the rules at the release the clusters run. Its test rejects 14 broken settings, such as an admission rule that only warns.
