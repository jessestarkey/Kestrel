# RK-2.3.1: Inter-Org/ISAC Indicator Sharing Participation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-2.3](https://github.com/jessestarkey/Kestrel/issues/1551) |
| Issue | [#1552](https://github.com/jessestarkey/Kestrel/issues/1552) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-15 (partial), PM-16 (partial), PM-16(1) |

## What Was Done

KESTREL now takes part in three sharing programs, each under its own agreement. It both receives from and contributes to the CSSP's indicator exchange, under the service agreement. It only receives from the DoD intelligence producers and from DC3's DIB Cybersecurity program, whose terms forbid resharing. KESTREL joins no separate ISAC, since its outbound sharing goes only through the CSSP, which relays to DoD's sharing community.

Contributions leave only on the ISSM's recorded release determination, which the PSO joins when the activity behind an indicator touched cleared personnel or the IL6 boundary. A new release function in the indicator script applies the outbound rules to each candidate STIX 2.1 bundle. It withholds an indicator KESTREL did not produce, one no release determination covers, and one without a TLP:GREEN or TLP:AMBER marking, a confidence, or an expiry. It also withholds one derived from the producers or DC3, and one naming KESTREL's own addresses or domains. A Splunk SOAR playbook writes released indicators to the CSSP's contribution collection over F31, and nothing crosses the cross domain solution.

Items to confirm on a live system:
- That the CSSP's contribution collection accepts a bundle signed with KESTREL's identity and marked TLP:AMBER, confirmed by the Security Team with the first contribution by 2029-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The sharing rules in the threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_threat_intel.py) | Real, in this repository |
| [The release function in the indicator script](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/indicators.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_indicators.py) | Real, in this repository |
| [The Risk Management Program Charter's Section 3](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#3-threat-intelligence-program-charter) | Real, in this repository |
| [The CSSP's contribution collection](delivery-cssp-contribution.md), [the DoD producers' handling terms](delivery-dod-producers-handling.md), and [the performer's DIB Cybersecurity participation](delivery-dc3-dibcs-participation.md) | Notional delivery |
| The contribution playbook in Splunk SOAR and the Indicator Release queue | Notional, would exist in a live system |

## How It Was Verified

- The indicator test proposes eleven notional contributions, using documentation addresses only, and confirms each is released or withheld for the stated reason. The TLP marking identifiers match those in OASIS's STIX 2 Python library.
- The threat intelligence check confirms every membership is a register source with its agreement and delivery, and that only the CSSP takes contributions. Its test rejects ten broken copies of these rules, including a second contribution path, a release decided below the ISSM, and a TLP:RED marking allowed out.
