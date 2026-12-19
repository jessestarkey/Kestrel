# DI-5.4.4: Custom File Indicators

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(24) (partial) |

## What Was Done

KESTREL now keeps its custom file indicators in a register the Security Team owns, and loads them into Defender for Endpoint after each approved merge. The register holds three kinds of file indicator for the Security Team. First, SHA-256 and SHA-1 hashes, which block and remediate a matching file on Windows and on RHEL. Second, signing certificate thumbprints, which block every file the certificate signed. Third, attribute rules for a file a hash cannot express, such as a binary named after a Windows process running from the wrong folder, which Splunk searches in each host's process creation events.

Each indicator names its source, such as the CSSP, DC3, or a Security Team hunt, and the Security Team approves it. It expires within 365 days of the demo clock, so it is either renewed or dropped. The EICAR test file's hashes stay in the register to prove a block end to end on each system.

Defender for Endpoint takes no YARA rules, so the CSSP's YARA rules go to ClamAV beside its signatures from Artifactory. ClamAV runs in the pipeline's malware scan and in the Confluence and Jira upload scanners. The load job posts the rendered register to the GCC High and DoD API host, and every indicator raises an alert as well as acting.

Microsoft's documentation confirms that file indicators support Linux from version 101.85.27, and that a tenant may hold 15,000 indicators. It names the GCC High and DoD API host as `api-gov.securitycenter.microsoft.us`. It does not state custom indicator availability in a DoD tenant feature by feature.

Items to confirm on a live system:
- That file and certificate indicators are available in the DoD tenant, and that the EICAR indicator blocks on a Windows and a RHEL host.
- The import body's field names and the `customTi` detection source on Graph alerts.

## Artifacts

| Artifact | Kind |
|---|---|
| [The indicator register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/indicators.yaml), [its renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/indicators.py), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_indicators.py), with its test | Real, in this repository |
| [The load playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/load-indicators.yml) | Real, in this repository |
| [The indicator detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-indicators.yaml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The indicators in the tenant, and the first EICAR block | Notional, would exist in a live system |

## How It Was Verified

- The indicator check confirms each hash has the right length, no indicator allows a file, every indicator is sourced, approved, and unexpired within a year, and each attribute rule has a Splunk detection.
- Its test rejects a short hash, an allow action, an expired indicator, one that escapes re-review, a duplicate ID, an attribute rule with no detection, YARA rules sent to Defender, and a commercial API host.
