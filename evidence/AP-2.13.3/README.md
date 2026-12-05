# AP-2.13.3: Signature Verification Enforcement at Deploy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-08, on the demo clock |
| Story | [AP-2.13](https://github.com/jessestarkey/Kestrel/issues/553) |
| Issue | [#556](https://github.com/jessestarkey/Kestrel/issues/556) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | CM-14 (partial), SI-7(15) (partial) |

## What Was Done

Gatekeeper now runs on every AKS cluster with external data on and a webhook that fails closed. Ratify answers Gatekeeper's calls and checks each image's Cosign signature against the trusted public keys. The prod cluster admits only images signed with the release key, and the dev, test, and stage clusters admit either key. A constraint denies every pod whose image Ratify cannot verify, outside kube-system and gatekeeper-system.

Gatekeeper went in here, ahead of Policy-as-Code Evaluation, so nothing reaches a cluster unsigned. That outcome adds its own constraints to the same engine. Admission checks the signature only, until Certification to Field's attestation and the build provenance exist.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission): Gatekeeper and Ratify values, the trusted keys, and the constraint | Real, in this repository |
| [Decision CCB-2027-036](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Gatekeeper's audit report and a refused unsigned pod | Notional, would exist in a live system |

## How It Was Verified

- The [admission check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/check.py) confirms Gatekeeper fails closed with Ratify, prod trusts only the release key, and each trusted key is a P-384 public key matching an HSM key in a platform vault. It also confirms the signing template signs by digest without the public transparency log, and only the release runner may use the release key. [A test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/admission/test_check.py) proves it rejects ten broken settings, such as a webhook that fails open.
