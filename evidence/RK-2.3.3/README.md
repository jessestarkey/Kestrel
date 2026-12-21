# RK-2.3.3: Indicator Hand-Off to Operate Pillar's IOC Feed Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-16(1) |

## What Was Done

Admitted indicators now leave vetting in a form Indicator of Compromise (IOC) Feed Management can consume without asking where they came from. Each hour the indicator playbook hands over one STIX 2.1 bundle holding only the admitted indicators and the producer identities they name. Each indicator carries three things beside its value: its source, the confidence vetting set, and its valid_until. An indicator that arrived with no expiry takes its observable's lifetime from the register, such as 30 days for an address and a year for a file hash.

The script refuses to write a bundle in which any indicator lacks one of the three, so feed management never receives a bare value. The hand-off goes through Splunk Enterprise Security's threat intelligence upload under the playbook's own service identity. A detection raises a medium finding when no hand-off has succeeded for four hours, and an hour with nothing admitted still records an empty, successful hand-off.

Items to confirm on a live system:
- That Splunk Enterprise Security accepts the STIX 2.1 bundle through its upload interface and keeps each indicator's valid_until, confirmed by the Security Team with IOC Feed Management's first build. Splunk's documentation could not be read for this record, so the format is not yet verified against it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hand-off in the vetting script](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/indicators.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_indicators.py) | Real, in this repository |
| [The hand-off rules in the threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) | Real, in this repository |
| [The hand-off stall detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/threat-intel.yaml) | Real, in this repository |
| Each hourly hand-off bundle | Notional, would exist in a live system |

## How It Was Verified

- The vetting test confirms the hand-off carries only the admitted indicators, with the producers they name and the confidence vetting set. It also confirms a bundle missing any indicator's source, confidence, or expiry is refused.
- The threat intelligence check confirms the hand-off goes to IOC Feed Management as STIX 2.1, carries all three fields, and has a stall detection that exists and waits longer than two intervals. Its test rejects a hand-off that drops the expiry, goes elsewhere, or alerts too soon.
