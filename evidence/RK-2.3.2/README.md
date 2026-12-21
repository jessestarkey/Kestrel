# RK-2.3.2: Strategic Indicator Curation and Quality Vetting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-16 (partial) |

## What Was Done

No inbound indicator now reaches detection without vetting. A Splunk SOAR playbook pulls the CSSP's TAXII 2.1 indicator collection each hour, and the vetting script applies the rules the threat intelligence register sets to each STIX 2.1 indicator. The DoD producers' sanitized releases travel in the same collection, and DC3's indicators reach the same queue through the performer's security office.

The script rejects an indicator in four cases. First, its producer is not a register source. Second, it has expired, been revoked, or is older than 180 days with no expiry. Third, it names an observable KESTREL does not collect. Fourth, its confidence is missing or below 30. An indicator tied to no intelligence requirement, by an ATT&CK, ATT&CK for ICS, or ATLAS kill chain phase or a targeting label, loses 30 points. Appearing on a list is no claim of its own. An indicator at 50 or above is admitted, and the analyst decides the rest from the Indicator Vetting queue each business day.

DC3's DIB Cybersecurity program joined the register as a government source answering requirements 1 and 4, and the charter's source table carries it. A detection raises a medium finding when the pull has not succeeded for four hours.

Items to confirm on a live system:
- That the CSSP's collection serves each producer's STIX identity as the register records it, confirmed by the Security Team on the first pull in 2029-01.
- That the SOAR playbook writes the cssp_indicator_pull event the stall detection reads, confirmed by the Security Team on the first pull in 2029-01.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vetting rules in the threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) and its test | Real, in this repository |
| [The vetting script](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/indicators.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_indicators.py) | Real, in this repository |
| [The pull stall detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/threat-intel.yaml) | Real, in this repository |
| [The Risk Management Program Charter's Section 3](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#3-threat-intelligence-program-charter) | Real, in this repository |
| [The CSSP's indicator collection access](delivery-cssp-indicators.md), [the DoD producers' release format](delivery-dod-producers.md), and [DC3's indicators through the performer](delivery-dc3-dibcs.md) | Notional |
| The indicator playbook in Splunk SOAR and the Indicator Vetting queue | Notional, would exist in a live system |

## How It Was Verified

- The vetting test runs twelve notional indicators, using documentation addresses only, through the script. It confirms each is admitted, held, or rejected for the stated reason, including a list-only indicator that is admitted at reduced confidence and one held for the analyst.
- The threat intelligence check confirms every producer maps to a source, every government source has a producer, the floor sits below the admission mark, and every observable names Splunk sources that exist. Its test rejects thirteen broken copies of these rules, as well as the earlier ones.
