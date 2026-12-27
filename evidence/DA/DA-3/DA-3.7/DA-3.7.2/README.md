# DA-3.7.2: Certificate Authorities Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [DA-3.7](https://github.com/jessestarkey/Kestrel/issues/1049) |
| Issue | [#1051](https://github.com/jessestarkey/Kestrel/issues/1051) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-17 (partial) |

## What Was Done

Each certificate purpose has one issuer. The offline root issues only to KESTREL’s own authorities. Issuing CA 1 issues workload TLS and code signing, Issuing CA 2 issues devices and the fleet, the break-glass CA issues only break-glass cards, and the mesh CA issues workload identities through istiod.

KESTREL relies on three external sources, each limited to named purposes. DoD PKI is trusted for user authentication and edge server TLS, the ECA for vendors and partners, and each partner nation’s PKI for the partner API under its memorandum of agreement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certificate profiles file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check.py), and [the test of broken settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/test_check.py) | Real, in this repository |
| [KMP, Section 4, Certificate Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The PMO ISSE’s confirmation of the root’s approval under DoDI 8520.02, and the trust anchors loaded in the identity provider | Notional, would exist in a live system |

## How It Was Verified

- The check rejects a profile with more than one issuer for its purpose, a profile issued by the root, and an external anchor with no named purpose. The checks and tests run in the Validate infrastructure workflow.
