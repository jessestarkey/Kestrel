# AP-4.4.1: Runtime Configuration Baseline Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-13, on the demo clock |
| Story | [AP-4.4](https://github.com/jessestarkey/Kestrel/issues/630) |
| Issue | [#631](https://github.com/jessestarkey/Kestrel/issues/631) |
| Performed by | Platform Team, with the PMO ISSE |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial) |

## What Was Done

The [runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml) states 17 settings every release must run with, each as a required value a check can evaluate. It covers workload identity, privilege, filesystem, image source, resource limits, interfaces, transport, logging, and diagnostics. It also covers the content security policy and other response headers, cookie attributes, and allowed origins. It adds only what the platform does not already set, since the restricted Pod Security Standard and the AKS CIS benchmark cover the rest.

Each setting names what enforces it. Six are refused at admission by Gatekeeper, Ratify, or the restricted standard, and the pipeline's policy gate refuses the same manifests first. The other eleven are checked against the running release in stage from Phase 2, under AP-4.4.2, and the owning team confirms them at Certification to Field until then.

Each release keeps a versioned copy and records its own interfaces, allowed origins, and workload identities. ASP version 1.1 points its appendix to the file.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runtime baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/baseline.yaml), version 1.0, [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/test_check.py) | Real, in this repository |
| [ASP, Appendix, Reference Catalogs and Configuration Baselines](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#appendix-reference-catalogs-and-configuration-baselines), version 1.1 | Real, in this repository |
| [Decision CCB-2027-039](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A release's copy of the baseline with its release values filled in | Notional, would exist in a live system |

## How It Was Verified

- The baseline check confirms every area the outcome names has a setting, and every setting has a required value and what enforces it. It also confirms each admission setting names a rule the clusters run and each KESTREL admission rule is named, so the two cannot drift apart. Finally, it confirms the ASP points to the file and states the same header, cookie, and transport values.
- A test proves the check rejects eight broken baselines, such as an admission setting naming a rule no cluster runs.
