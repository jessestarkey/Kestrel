# AP-2.24.2: Provenance Verification at Deploy Gate

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-10, on the demo clock |
| Story | [AP-2.24](https://github.com/jessestarkey/Kestrel/issues/588) |
| Issue | [#590](https://github.com/jessestarkey/Kestrel/issues/590) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SR-4(3) (partial) |

## What Was Done

Before the release key signs anything, the release pipeline verifies the image's provenance against the dev/test public key and checks it with Conftest. The policy refuses the image unless one of KESTREL's team runners built it, from the project and commit being released. Since the release signature follows only a passed check, admission's check of that signature also stands for verified provenance.

The policy runs on Open Policy Agent, the engine Policy-as-Code Evaluation uses, and its builder list must match the team runners. Admission checks the signature alone until the Certification to Field attestation exists.

## Artifacts

| Artifact | Kind |
|---|---|
| [The provenance policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/provenance/provenance.rego), [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/provenance/provenance_test.rego), and [the team runners it trusts](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/provenance/builders.json) | Real, in this repository |
| [The signing keys' public halves](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/signing) | Real, in this repository |
| [Decision CCB-2027-037](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The release pipeline's log of a refused image | Notional, would exist in a live system |

## How It Was Verified

- The policy's eight tests pass, covering an unknown runner, another host, another commit, another project, a statement a script wrote, a missing revision, and another provenance version.
- Conftest 0.59.0 ran the gate's exact command on a sample statement, which passed for the right commit and failed for another.
- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms the runner generates the provenance, the attestation stays off the public transparency log, and the gate uses the provenance policy. It also confirms the gate's public key matches the one admission trusts, and the policy trusts only the team runners, each by its own ID.
