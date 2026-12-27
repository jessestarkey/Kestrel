# RK-2.1.3: Program Maturity Assessment and Periodic Review

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-31, on the demo clock |
| Story | [RK-2.1](https://github.com/jessestarkey/Kestrel/issues/1543) |
| Issue | [#1546](https://github.com/jessestarkey/Kestrel/issues/1546) |
| Performed by | Security Team (ISSM), Marcus Oyelaran |
| Approved by | Configuration Control Board, [CCB-2027-192](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-16 (partial) |

## What Was Done

The threat intelligence register now carries the function's maturity review. The ISSM assesses the function each year against version 1.3 of the Cyber Threat Intelligence Capability Maturity Model (CTI-CMM), which scores practices from CTI0 (Pre-Foundational) to CTI3 (Leading). The program aims at CTI2 (Advanced), since the leading level would need a dedicated team. Each of the four dimensions the SADD names is read through its closest CTI-CMM domain.

Marcus Oyelaran ran the first assessment, TIA-2029-01, over the function's first full year. It scored analyst throughput and decisions changed at CTI2, and requirements coverage and source usefulness at CTI1. Three products changed a decision. TTP-2029-001 kept the injection risk's likelihood at 3, and two tracked actors led to hunts that became detection rules. The assessment names each one, and none is counted by volume.

The two shortfalls are recorded as improvement items. First, requirement 3 has no timely government source for attacks on AI models and agents, so the ISSM asks the cleared point of contact for sanitized reporting. That late warning bears on RISK-2028-010, which the shortfall names. Second, vendor advisories repeated the KEV catalog and DC3's indicators never reached detection. The next source review decides both, and the shortfall records why it leaves no exposure. The next assessment falls due by 2030-12-31. The charter's Section 3 states the model, the target, and the dimensions.

## Artifacts

| Artifact | Kind |
|---|---|
| [The threat intelligence register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/threat-intel.yaml), maturity, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_threat_intel.py) and its test | Real, in this repository |
| [Risk Management Program Charter Section 3](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#3-threat-intelligence-program-charter), maturity | Real, in this repository |
| The assessment's scores and evidence, and the two Jira improvement items | Notional |

## How It Was Verified

- `check_threat_intel.py` rule (11) fails on a model other than CTI-CMM, a target that is no CTI-CMM level, a review other than yearly, or a dimension the SADD does not name.
- It also fails on an unscored dimension, a score with no evidence, a low score with no shortfall, and a decision citing a record that does not exist.
- It fails on a shortfall with no improvement item, one naming a closed risk, or one with neither a risk nor a reason, and on a missing next date or charter target. Its test proves each case is rejected.
- The CTI-CMM version, its four levels, its 11 domains, and its debt to C2M2 were checked against cti-cmm.org and the version 1.3 document.
