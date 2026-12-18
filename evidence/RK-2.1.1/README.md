# RK-2.1.1: Threat Intelligence Program Charter and Source/Feed Strategy

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RK-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-16 (partial) |

## What Was Done

The threat intelligence charter in the Risk Management Program Charter's Section 3 is now backed by a register a check holds it to. The register states four intelligence requirements, each with the decision an answer would change, such as the remediation order or which ATLAS techniques the red team suite tests. Requirements came first, and every source must answer at least one.

Five sources answer them. The CSSP and DoD intelligence products are government sources, and CISA's Known Exploited Vulnerabilities catalog, MITRE ATT&CK and ATLAS, and vendor advisories are open sources. DoD products arrive only as sanitized releases through the cleared government point of contact and the CSSP, and the classified originals never enter KESTREL.

The charter now records the two kinds of source KESTREL declined. It buys no commercial feed, since the CSSP already aggregates commercial feeds into its advisories, and it joins no sharing community before Phase 3, since membership expects contributions that wait for the indicator release process. Every source is reviewed each year. A source that answers no requirement, or produced nothing used for two quarters in a row, is dropped, and recurring cost is reviewed at each renewal.

## Artifacts

| Artifact | Kind |
|---|---|
| [The threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) and its test | Real, in this repository |
| [The Risk Management Program Charter's Section 3](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#3-threat-intelligence-program-charter) | Real, in this repository |
| [The cleared government point of contact's release arrangement](delivery-government-poc.md) | Notional |

## How It Was Verified

- The threat intelligence check confirms every requirement names the decision it changes and has a source, every source answers a requirement, each kind of source is used or declined with a reason, and the charter's requirements and source table match the register.
- Its test rejects a requirement that changes nothing, a source answering nothing or a requirement that does not exist, classified products taken whole, a kind neither used nor declined, and a charter that differs from the register.
