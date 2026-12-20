# ID-3.4.1: TLS Authentication for Services

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-9 (partial) |

## What Was Done

Every class of KESTREL service now names the certificate it presents and how it authenticates its callers, in the non-person entity inventory. Mesh workloads present mesh certificates, data center services present Keyfactor-issued program PKI certificates, and edge services present DoD PKI certificates.

The check holds each class to the file that enforces it, such as the STRICT mesh policy and Splunk's certificate settings. It also holds every API in the inventory to an authentication method a class allows.

Items to confirm on a live system:
- That each data center service presents its Keyfactor-issued certificate, as the certificate inventory shows it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service authentication rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), in the non-person entity inventory's service_authentication section, and [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_authentication.py), with its test | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 2 | Real, in this repository |
