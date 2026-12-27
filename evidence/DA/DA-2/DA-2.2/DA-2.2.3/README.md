# DA-2.2.3: Non-TLS Connection Detection and Blocking

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-07, on the demo clock |
| Story | [DA-2.2](https://github.com/jessestarkey/Kestrel/issues/1009) |
| Issue | [#1012](https://github.com/jessestarkey/Kestrel/issues/1012) |
| Performed by | The Platform Team, with the Security Team |
| Approved by | Configuration Control Board, decision CCB-2027-055 |
| Controls supported | SC-8 (partial) |

## What Was Done

Azure Policy now denies storage that accepts plain HTTP, Conftest refuses the same in each OpenTofu plan, and both storage accounts set it explicitly. STRICT mutual TLS refuses plaintext between workloads in the mesh.

On premises, a Splunk detection raises a finding for any connection Corelight sees to a KESTREL service over HTTP, LDAP without TLS, FTP, Telnet, SMTP, syslog over UDP, SNMP, or a plaintext database protocol. Each finding names the service and its clients, so each dependent moves to TLS before the service stops accepting plaintext. The firewalls already block and log plaintext the rulebase does not allow.

## Artifacts

| Artifact | Kind |
|---|---|
| [The plain HTTP storage policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-storage-https-only.json) and [its plan rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/opa/crypto.rego) | Real, in this repository |
| [The plaintext detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/weak-cryptography.yaml) | Real, in this repository |
| [The AKS module's mesh settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/modules/aks/main.tf) and [the namespace baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/baseline/namespace.yaml) | Real, in this repository |
| The deployed mesh, its sidecars, and the detection's findings | Notional |

## How It Was Verified

- The Conftest tests pass, 32 of 32, including one that refuses storage accepting plain HTTP. The policy definitions check passes.
- The Splunk check passes with the new detection, and the rendered saved searches match it.
- The TLS baseline check fails any storage account that does not set HTTPS only.
