# DA-3.8.1: Automated Renewal Configuration

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-05, on the demo clock |
| Story | [DA-3.8](https://github.com/jessestarkey/Kestrel/issues/1052) |
| Issue | [#1053](https://github.com/jessestarkey/Kestrel/issues/1053) |
| Performed by | The Platform Team's Tier 0 administrators |
| Approved by | Configuration Control Board, decision CCB-2027-054 |
| Controls supported | None of its own, since renewal carries out the SC-17 decisions Certificate Lifecycle and Revocation holds |

## What Was Done

Every certificate profile now names how it renews. Cluster workload certificates renew through cert-manager v1.21 and Keyfactor's command-issuer, and server certificates through a daily Keyfactor Command expiration alert with its renewal handler. Mesh identities renew through istiod, devices by autoenrollment, and aircraft and station certificates in maintenance windows. Code-signing and break-glass certificates stay manual, as the KMP requires, and DA-3.9 watches their expiry.

Each lead time is at least a tenth of the certificate's life and covers three tries at its method's longest wait. The longest wait for cert-manager, 32 hours, is written into its Helm values. The issuer signs in to Keyfactor Command with AKS workload identity, so no password is stored in the cluster. The cert-manager images come through a new Artifactory mirror of quay.io.

## Artifacts

| Artifact | Kind |
|---|---|
| [The renewal register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check_renewal.py), and [the check's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/test_check_renewal.py) | Real, in this repository |
| [The cluster issuer](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/cluster-issuer.yaml), [the service desk's certificate and gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/service-desk.yaml), and [cert-manager's Helm values](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/cert-manager-values.yaml) | Real, in this repository |
| [KMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management), version 0.10 | Real, in this repository |
| The deployed issuer, cert-manager, the Keyfactor expiration alert, and the data center probe timer | Notional |

## How It Was Verified

- The renewal check passes on the register and the Kubernetes files. Its test breaks nineteen settings, one at a time, and each is rejected for its own reason. Both run in the Validate infrastructure workflow on every change.
- The check confirms each Certificate's lifetime, lead time, key, uses, names, and issuer against its profile, and that each issuer enrolls with the profile's authority and template.
- The certificate manifests validate against the published cert-manager and Istio schemas in the same workflow.
