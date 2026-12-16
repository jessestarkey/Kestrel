# ID-4.7.3: Vendor Support Access Monitoring and Audit Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-4.7](https://github.com/jessestarkey/Kestrel/issues/166) |
| Issue | [#169](https://github.com/jessestarkey/Kestrel/issues/169) |
| Performed by | Security Team, with Priya Raman (ISSO) |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | AC-17(1) (partial), MA-4(1) (partial), MA-4 (partial), PS-7 (partial) |

## What Was Done

PSM records every vendor session, and an ISSO may watch any session live from the PVWA and end it. CyberArk's vault records and the Entra sign-in logs already reach Splunk. Four new detections now raise a finding for a vendor sign-in outside the vendor desktop, a vendor session with no approval before it, and a vendor session past eight hours. The fourth fires when an ended vendor account is enabled again. Each finds vendor accounts by their kv- prefix and brings back the account's records in its drilldown.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor support detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/vendor-support.yaml) | Real, in this repository |
| [The rendered saved searches](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| Session recordings and the first findings each detection raises | Notional, would exist in a live system |

## How It Was Verified

- [The vendor support check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_vendor_support.py) fails if a detection the register names is missing from Splunk or does not search vendor accounts, or if sessions are not recorded.
- The Splunk render check confirms the saved searches match the detection YAML, and the Splunk check confirms every detection has its fields, severity, and drilldown.
- Each search's field names are confirmed against the first records each source delivers.
