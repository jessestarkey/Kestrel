# DA-3.9.1: Certificate Monitoring and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [DA-3.9](https://github.com/jessestarkey/Kestrel/issues/1055) |
| Issue | [#1056](https://github.com/jessestarkey/Kestrel/issues/1056) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-092](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-17 (partial) |

## What Was Done

The SIP said Splunk alerts on certificate expiry, but no alert, source, or setting existed. A file now declares four watches, and a check in the Validate infrastructure workflow tests them against the certificate profiles, the renewal register, and the detections. Its test proves 24 broken settings are rejected.
1. Keyfactor's expiration alerts cover every profile. An automated profile alerts at 21 days, after renewal should have happened, and a manual profile alerts before its window opens. The authorities' own certificates alert a year or more ahead.
2. The issuing authorities' Certification Services audit events now reach Splunk, through a new source class. An issuance requested by anyone but Keyfactor's service account or a computer account raises a high finding.
3. Keyfactor's weekly discovery flags any certificate outside the KMP's baseline to the Security Team.
4. The daily probe now also fails a certificate that its profile's authority did not issue.

Keyfactor writes each alert to the authority hosts' Application log through its event logger handler, so Splunk receives it with no new connection. An expiry finding goes to a new queue for the team the certificate's Owner metadata names.

Items to confirm on a live system:
- Keyfactor's event logger source name and the tokens each alert message uses.
- The field names in events 4887, 4870, and 4872 as Splunk extracts them, such as Requester.
- That the Owner metadata field is filled on every certificate Keyfactor holds.
- The first weekly discovery run across every site.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certificate watches](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/monitoring.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check_lifecycle.py) and its test | Real, in this repository |
| [The certificate detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/certificate-lifecycle.yaml), [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), and the rendered Splunk apps | Real, in this repository |
| [The probe](https://github.com/jessestarkey/Kestrel/blob/main/tools/certs/probe.py), with its issuer test | Real, in this repository |
| [The KMP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 4 | Real, in this repository |
| Keyfactor's alert definitions and the first discovery results | Notional |
