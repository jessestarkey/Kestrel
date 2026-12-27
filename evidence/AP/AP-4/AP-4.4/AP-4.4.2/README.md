# AP-4.4.2: Pre-Deployment Baseline Conformance Check

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-4.4](https://github.com/jessestarkey/Kestrel/issues/630) |
| Issue | [#632](https://github.com/jessestarkey/Kestrel/issues/632) |
| Performed by | Platform Team, with each owning team |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6(1) (partial) |

## What Was Done

Before the release key signs, [the stage job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/runtime-baseline.gitlab-ci.yml) checks the eleven settings admission cannot. Conftest evaluates the release's composed manifests, after every overlay, against [the runtime policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/runtime-baseline/runtime.rego) and the release's copy of the baseline. That covers workload identities, secrets read only from Key Vault, service account tokens, and exposed interfaces.

[The probe](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/probe.py) then tests the release running in stage. It checks transport, the content security policy and other headers, cookies, CORS, debug endpoints and stack traces, and that the release sends its security events to Splunk. [The decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/conformance.py) combines both results and blocks the release on any failed setting an unexpired runtime waiver does not cover.

The probe reads Splunk with a read-only search token held in Platform Prod's Key Vault and granted only to the release runner. The hardening waiver register now accepts runtime waivers, and the gate waits for this job.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runtime policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/runtime-baseline/runtime.rego) and [its 15 tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/runtime-baseline/runtime_test.rego) | Real, in this repository |
| [The probe](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/probe.py), [the decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/conformance.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/runtime-baseline/test_conformance.py) | Real, in this repository |
| The `splunk-stage-probe-token` entries in [the secrets register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/secrets.yaml), [the workload grants](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), and [the credential register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml) | Real, in this repository |
| The search token in Splunk, and a release's `runtime-baseline-result.json` | Notional, would exist in a live system |

## How It Was Verified

- The OPA tests pass on OPA 1.4.2, covering each rule's pass and fail cases and a missing release copy.
- The conformance test confirms the probe and the decision refuse every broken release case, and that a runtime waiver applies only to its project and before its expiry.
- The runtime baseline check now confirms every stage setting has an evaluator, and its test rejects 10 broken baselines.
