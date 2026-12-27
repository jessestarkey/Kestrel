# AP-5.9.1: RASP Agent Deployment and Application Instrumentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-5.9](https://github.com/jessestarkey/Kestrel/issues/670) |
| Issue | [#671](https://github.com/jessestarkey/Kestrel/issues/671) |
| Performed by | Owen Pritchard, Platform Team, with the mission teams and Tomás Herrera, ISSO |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(17) (partial) |

## What Was Done

The operator injects Contrast Protect into every production instance of the four internet-reachable applications. Production runs Protect with Assess off and writes security events to the container's output.

The agent fails open by a deliberate decision. An application stays available when the TeamServer is unreachable, and the coverage report raises the gap instead.

The daily coverage report compares every running pod in an instrumented namespace with the operator's injection mark and the TeamServer's last activity. A pod without its agent fails the job, and Splunk raises it as a coverage gap rather than a tolerated exception.

The agents report over F10, which now carries a new tcp/8443 service to the TeamServer. A read-only audit user's key sits in Platform Prod's vault, and only the release runner may read it.

Unsupported runtimes and the three applications left uninstrumented are recorded with their reasons.

Items to confirm on a live system:
- That the TeamServer's server list API matches the coverage job's read.
- That the agent fails open when the TeamServer is unreachable.
- That the first records confirm the CEF fields the detections read.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Contrast register](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/contrast.yaml) | Real, in this repository |
| [The rendered production manifest](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/manifests/mt1-prod.yaml) | Real, in this repository |
| [The coverage logic](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/coverage.py) | Real, in this repository |
| [The coverage test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/test_coverage.py) | Real, in this repository |
| [The coverage job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-audit.gitlab-ci.yml) | Real, in this repository |
| [The flow map](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml) | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-protection.yaml) | Real, in this repository |
| [ASP Section 6, runtime protection](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| [The C19 award](https://github.com/jessestarkey/Kestrel/blob/main/evidence/AP/AP-5/AP-5.9/AP-5.9.1/delivery-contrast-award.md) | Notional, in this repository |

## How It Was Verified

- The coverage test flags an uninjected pod and a silent agent, and it passes a reporting one.
- The Contrast check confirms every edge application has a production agent and that the F10 rule carries the agent service.
- The network, credential, and Splunk checks pass with the new service, secret, and detections.
