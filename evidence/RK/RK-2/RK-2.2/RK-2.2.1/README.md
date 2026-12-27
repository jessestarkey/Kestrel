# RK-2.2.1: Strategic Threat Actor/Campaign Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-2.2](https://github.com/jessestarkey/Kestrel/issues/1547) |
| Issue | [#1548](https://github.com/jessestarkey/Kestrel/issues/1548) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3(3) |

## What Was Done

The threat intelligence analyst now keeps a threat landscape register of six tracked actors and campaigns, under the charter's limit of ten. Two are state-sponsored actors, one collecting on unmanned ISR programs and one exploiting edge devices. Three are campaigns, against datalinks and navigation, against public model hubs and package registries, and against assistants through indirect prompt injection. The sixth is ransomware affiliates working the known exploited list.

Each entry records what it targets, how it gains access, and how it keeps it. It names the MITRE techniques it uses, the intelligence requirements it informs, and the register sources that report it. It ends with what KESTREL would observe if the actor were present, each observation naming the Splunk sources where it would show, so the threat hunting program can hunt from it. The entries are invented composites, labeled Notional, and argue no attribution.

The CSSP's monthly campaign reporting and the DoD producers' quarterly summaries feed the register, each recorded as a notional delivery.

## Artifacts

| Artifact | Kind |
|---|---|
| [The threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_landscape.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_landscape.py) | Real, in this repository |
| [The Risk Management Program Charter's Section 4](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#4-threat-landscape-monitoring-and-reporting) | Real, in this repository |
| [The CSSP's campaign reporting](delivery-cssp-campaign-reporting.md) and [the DoD producers' threat summaries](delivery-dod-threat-summaries.md) | Notional delivery |

## How It Was Verified

The check confirms six entries under the limit, each with its targets, access, persistence, MITRE IDs, requirements, sources, and observations in Splunk sources that exist. Its test rejects a set over ten, a duplicate ID, an entry with no persistence, and a requirement or source that does not exist. It also rejects a technique that is no MITRE ID and an observation in a source Splunk lacks. The MITRE IDs were checked against MITRE's ATT&CK pages and the ATLAS data.
