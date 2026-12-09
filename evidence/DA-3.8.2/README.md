# DA-3.8.2: Automatic Certificate Binding

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-05, on the demo clock |
| Story | [DA-3.8](https://github.com/jessestarkey/Kestrel/issues/1052) |
| Issue | [#1054](https://github.com/jessestarkey/Kestrel/issues/1054) |
| Performed by | The Platform Team's Tier 0 administrators |
| Approved by | Configuration Control Board, decision CCB-2027-054 |
| Controls supported | None of its own, since renewal carries out the SC-17 decisions Certificate Lifecycle and Revocation holds |

## What Was Done

Every registered endpoint now names how its service picks up a renewed certificate. The service desk's internal Istio gateway reads its secret by name, and istiod pushes a changed secret to the gateway without a restart. On the Splunk indexers and heavy forwarders, the Keyfactor orchestrator writes the renewed certificate to its store and restarts Splunkd.

A renewed certificate a service never picked up still looks current in Keyfactor, so a probe checks what each service presents. It fails if a presented certificate is inside its renewal window or names another host. Each endpoint names the site that probes it each day, so the probe uses paths the service already allows. The access proxy's backend is held as pending until its product is selected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The renewal register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check_renewal.py), and [the check's test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/test_check_renewal.py) | Real, in this repository |
| [The cluster issuer](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/cluster-issuer.yaml), [the service desk's certificate and gateway](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/service-desk.yaml), and [cert-manager's Helm values](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/certificates/cert-manager-values.yaml) | Real, in this repository |
| [The remote file orchestrator's config](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/orchestrator-config.json), with the Splunkd restart command | Real, in this repository |
| [The probe](https://github.com/jessestarkey/Kestrel/blob/main/tools/certs/probe.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/certs/test_probe.py), and [the scheduled job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certificate-probe.gitlab-ci.yml) | Real, in this repository |
| [KMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management), version 0.10 | Real, in this repository |
| The deployed issuer, cert-manager, the Keyfactor expiration alert, and the data center probe timer | Notional |

## How It Was Verified

- The renewal check passes on the register and the Kubernetes files. Its test breaks nineteen settings, one at a time, and each is rejected for its own reason. Both run in the Validate infrastructure workflow on every change.
- The check confirms every cluster certificate is presented by a gateway, every server certificate has a restart command, and every live edge backend is registered or pending.
- The probe's test serves three certificates from a local TLS server. It passes a current one, and rejects one with ten days left and one issued for another name.
