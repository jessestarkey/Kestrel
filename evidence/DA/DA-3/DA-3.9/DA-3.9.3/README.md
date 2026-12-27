# DA-3.9.3: Revocation Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.9](https://github.com/jessestarkey/Kestrel/issues/1055) |
| Issue | [#1058](https://github.com/jessestarkey/Kestrel/issues/1058) |
| Performed by | Platform Team, with Fleet Operations and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-17 (partial) |

## What Was Done

The certificate profiles said each online issuing authority publishes a revocation within 60 minutes, but nothing set its publication periods or its Online Responder. A register now holds the revocation cases, each with its RFC 5280 reason code and deadline, the requesters and the authorizer, and the publication settings. A compromise or a lost aircraft is revoked within an hour, and a decommissioning or role change within a day. A Tier 0 administrator other than the requester authorizes each one.

The new `adcs_authority` Ansible role sets each authority's lists to seven days with a two-day overlap, and its delta lists to one day with a 12-hour overlap. It sets the Online Responder to reload every 15 minutes, turns on Certification Services auditing, and makes the authority sign with SHA-384 rather than its SHA-256 default. A runbook takes a revocation from request to a confirmed responder answer, and publishes a new list at once. Splunk raises a high finding if an authority revokes a certificate and publishes no list within the hour. The lifecycle check keeps the register, the role, the profiles, and the detection in step.

A relying party that reads only a cached list sees a revocation when its copy expires. The KMP records that limit and contains such a compromise by disabling the account or workload as well.

Items to confirm on a live system:
- That the Online Responder runs on the issuing authority hosts, and that the `RefreshTimeOut` property set through the OCSPAdmin COM object takes effect.
- That `certutil -setreg` writes the `CSP\CNGHashAlgorithm` value and the authority signs with SHA-384 after its restart.
- The first annual exercise, timed from request to responder for each online authority.

## Artifacts

| Artifact | Kind |
|---|---|
| [The revocation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/revocation.yaml), checked by [the lifecycle check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check_lifecycle.py) | Real, in this repository |
| [The `adcs_authority` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/adcs_authority) and [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/configure-adcs-authority.yml), with its settings test | Real, in this repository |
| [The Certificate Revocation runbook](https://github.com/jessestarkey/Kestrel/wiki/Certificate-Revocation) and [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 4 | Real, in this repository |
| The first revocation exercise record | Notional |
