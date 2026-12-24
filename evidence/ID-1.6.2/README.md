# ID-1.6.2: SaaS Application Discovery and Security Posture Management (CASB)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team and the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(2) (partial) |

## What Was Done

Defender for Cloud Apps in the Microsoft 365 DoD tenant is the broker. Azure Firewall is not a supported discovery source, but KESTREL's egress firewalls are all Palo Alto, which is. The vendor's log collector takes plaintext Syslog or FTP, so KESTREL does not run it. Instead, `discovery_upload.py` uploads a daily Splunk export of each firewall's outbound traffic through the Cloud Discovery API into that firewall's continuous report. The upload runs as a new application identity, KESTREL CASB Discovery Upload, which holds only the Discovery.manage role and leaves through the Microsoft 365 DoD rule. The sanctioned list in `casb.yaml` is the rule base's outside destinations, so an application found outside it means an allow rule is too wide. A new Splunk detection on the existing alerts index raises it, and the Platform Team narrows the rule. Posture management covers the one admitted SaaS service, the Microsoft 365 DoD tenant, through its app connector. Its recommendations come through Secure Score, because Microsoft Security Exposure Management is unavailable in the US government clouds. The Tier 0 administrators triage each within 30 days. AMP Section 12 sets the procedure.

## Artifacts

| Artifact | Kind |
|---|---|
| [The broker's register](https://github.com/jessestarkey/Kestrel/blob/main/infra/casb/casb.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/casb/check_casb.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/casb/test_check_casb.py) | Real, in this repository |
| [The discovery upload](https://github.com/jessestarkey/Kestrel/blob/main/infra/casb/discovery_upload.py) | Real, in this repository |
| [The upload identity](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) | Real, in this repository |
| [The discovery detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/saas-discovery.yaml) | Real, in this repository |
| [AMP Section 12](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#12-third-party-and-vendor-access) | Real, in this repository |
| The tenant's data sources, app connector, and first discovery report | Notional |

## How It Was Verified

- `check_casb.py` holds the sanctioned list equal to the rule base's outside destinations, with one data source for each egress firewall in the device baseline. It holds the upload to a Security Team identity granting only the broker, and every admitted SaaS service to posture management. Its test rejects 16 broken copies, among them a new allow-list entry nobody sanctioned and a new firewall with no data source.
- The test also confirms `discovery_upload.py` plans the three API calls with the file name, the source value, and the data source, and refuses a file over the 64 MB single-request limit.
- The API calls, the source values, the permission, and the government cloud limits were checked against Microsoft's Defender for Cloud Apps documentation. The tenant's API host, the endpoint list's coverage of the broker, and Secure Score's coverage in the DoD environment are confirmed on the live tenant.
