# DA-3.1.3: Non-Compliant Cryptographic Usage Detection and Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-3.1](https://github.com/jessestarkey/Kestrel/issues/1025) |
| Issue | [#1028](https://github.com/jessestarkey/Kestrel/issues/1028) |
| Performed by | Platform Team (Tier 0 administrators), with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-13 (full), in part |

## What Was Done

Phase 1 enforced the baseline at deployment, through Azure Policy and Conftest, but nothing looked for what slipped past. An estate scan now does, in two parts.

1. **The scan.** A script reads the approved baseline from KMP Section 1's own tables, so the scan and the plan cannot differ. It takes observations from five sources. They are ACAS's TLS, SSH, and certificate results, Keyfactor's weekly discovery, and the key job's daily read of every vault. The other two are the weak-cryptography detections and a survey of the module behind each inventory entry. It names the rule each use breaks, and fails on any use no finding covers.
2. **The findings register.** Every use outside the baseline becomes a finding with one disposition. Either its owner remediates it within 30, 90, or 180 days by severity, or it joins the cryptographic inventory's mitigations, each with its own review date. A check fails on an overdue remediation, a mitigation for the wrong entry, or an unidentified module with no finding.

The first scan, in July 2028, raised twelve findings (Notional results, recorded in the register). Seven ask an owner to record the module and FIPS mode a product runs: Splunk, Infoblox NIOS for syslog and DNSSEC, Dependency-Track's Java runtime, the mesh's proxies, cert-manager, and KeyControl. KMP Section 1 had said six such uses, but the backup key manager added a seventh. One finding extends the KESTREL-CNSA crypto policy from SSH to TLS on RHEL, which mitigation M6 had left open. The other four are uses the inventory already carries as mitigations M1, M10, M11, and M12. Every remediation is due 2028-10-12.

The vendor documentation could not settle the modules. Microsoft's pages for the AKS Istio add-on name no FIPS build of its proxies, and cert-manager's upstream documentation names no validated build. Splunk's, Infoblox's, and Entrust's FIPS pages could not be reached. Each finding therefore asks its owner to read the module from the running product.

Items to confirm on a live system:
- The ACAS plugin output each observation is built from, and the field names in Keyfactor's discovery export.
- Each of the seven modules and its FIPS mode, read from the running product by its owner by 2028-10-12.

## Artifacts

| Artifact | Kind |
|---|---|
| [The scan script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.py), [the findings register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_noncompliance.py), and their test | Real, in this repository |
| [KMP, Section 1, TLS and Algorithm Baselines](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines), Finding what slips past | Real, in this repository |
| Mitigation M6's path in [the cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml), now pointing to its finding | Real, in this repository |
| The first estate scan's exports | Notional |

## How It Was Verified

- The test runs the scan on seven approved uses, which it passes, and on twelve kinds of non-compliant use, each of which it flags under the right rule. These include TLS 1.1, an AES-128 suite, a P-256 key exchange, curve25519 for SSH, an RSA-2048 certificate, a SHA-1 key wrap, and an unlisted module.
- The findings check passes on the committed register, and its test rejects 11 broken registers, including an overdue remediation, a mitigation for another entry, and an unidentified module with no finding.
