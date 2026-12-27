# DA-3.7.1: Certificate Management Infrastructure

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [DA-3.7](https://github.com/jessestarkey/Kestrel/issues/1049) |
| Issue | [#1050](https://github.com/jessestarkey/Kestrel/issues/1050) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | SC-17 (partial) |

## What Was Done

KESTREL’s certificate profiles are declared in one file: workload and service TLS, mesh workload identity, 802.1X devices, aircraft and stations, code signing, and break-glass. Each states its issuer, key, validity, key usages, subject names, and renewal.

The `adcs_templates` Ansible role builds the AD CS templates from that file with `microsoft.ad.cs_template` and publishes each to its issuing authority, so the templates cannot drift from the KMP. Issuing keys stay in the HSMs under the issuing-ca card set, and Keyfactor Command distributes the certificates.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certificate profiles file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check.py), and [the test of broken settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/test_check.py) | Real, in this repository |
| [The `adcs_templates` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adcs_templates), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/adcs-templates.yml), and [its render test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/adcs-templates-render.yml) | Real, in this repository |
| [KMP, Section 4, Certificate Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The templates in the directory’s configuration partition, and Keyfactor Command’s inventory | Notional, would exist in a live system |

## How It Was Verified

- The check confirms each profile against KMP Section 4, and the test confirms that nine broken settings are each rejected.
- The render test confirms every template is RSA-3072 or larger, every extended key usage maps to an OID, and every template is published to an issuing authority, never the root. The checks and tests run in the Validate infrastructure workflow.
