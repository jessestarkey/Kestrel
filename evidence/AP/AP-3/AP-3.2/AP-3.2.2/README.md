# AP-3.2.2: Interactive Application Security Testing (IAST) Instrumentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-3.2](https://github.com/jessestarkey/Kestrel/issues/598) |
| Issue | [#600](https://github.com/jessestarkey/Kestrel/issues/600) |
| Performed by | Owen Pritchard, Platform Team, with the mission teams and Tomás Herrera, ISSO |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(9) (partial), SA-11(8) (partial) |

## What Was Done

The Contrast agent operator injects Contrast Assess into each stage namespace that the DAST and API tests scan, when the stage pod starts. No release image carries the agent, so Assess never reaches production.

The stage agents run in the QA environment with Assess on and Protect off. The analyst portal, the signals workbench, and the analyst assistant are instrumented today, and the partner API waits on its stage namespace under MT2-1312.

After the scans, the IAST results job reads the findings the agent recorded for the build and writes them as SARIF. Each result carries the route the request reached, the vulnerable call, and the data flow from source to sink.

The nightly findings run now reads those logs and ranks each Contrast finding as externally reachable. The agents report over F10 to the TeamServer in the security monitoring segment, under contract C19.

Go, Rust, C, and C++ services cannot take an injected agent, and the register records each of them.

Items to confirm on a live system:
- That the TeamServer's traces API path and field names match the job's read.
- That the operator marks each injected pod the way the register expects.
- That the partner API's stage namespace is added under MT2-1312.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contrast register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/contrast.yaml) | Real, in this repository |
| [The rendered stage manifest](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/manifests/mt1-devtest.yaml) | Real, in this repository |
| [The Contrast check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/check.py) | Real, in this repository |
| [The IAST results job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/dast.gitlab-ci.yml) | Real, in this repository |
| [The SARIF writer](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/iast_report.py) | Real, in this repository |
| [The writer test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_iast_report.py) | Real, in this repository |
| [The findings collector](https://github.com/jessestarkey/Kestrel/blob/main/infra/findings/collect.py) | Real, in this repository |
| [ASP Section 5, interactive testing](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene) | Real, in this repository |
| [The C19 award](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP/AP-5/AP-5.9/AP-5.9.1/delivery-contrast-award.md) | Notional, in this repository |
| The TeamServer and its agents | Notional |

## How It Was Verified

- The Contrast check confirms every DAST and API target is instrumented or listed with a reason, and that stage never protects.
- The check confirms the rendered manifests are current and that no image build installs an agent.
- The writer test confirms the SARIF carries the route, location, and data flow, and that the findings run reads it as a Contrast finding.
- The operator resources and agent settings were checked against Contrast's operator and agent documentation.
