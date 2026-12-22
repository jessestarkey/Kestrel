# GV-1.6.2: Target-Level Gap Identification and Roadmap Development

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each of the 10 capabilities below target became one roadmap entry. An entry names the outcomes still to be built, which are already Security Implementation Plan records, so each entry is their story. It also names the owning team and the date the SIP phase finishes those outcomes. The SIEM entry ranks above the six whose outcomes depend on it in the SIP.

Every entry is funded by a SIP phase, so none went to the risk register. All of them finish after the department's target date for target level, the last on 2029-12-31. The steering committee therefore takes the roadmap as a decision at its first meeting of 2029. The build carries the roadmap into the SIP's GV-1.6 record, in the same shape as the application capability gap register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The zero trust register](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/zero-trust.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/check_zero_trust.py) and its test | Real, in this repository |
| [The Governance Program Charter, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter#6-zero-trust-maturity-and-roadmap), whose tables the check writes | Real, in this repository |
| [The Security Implementation Plan's GV-1.6 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/11-governance.md) | Real, in this repository |

## How It Was Verified

- The check fails if a capability below target has no entry or two, or if an entry names an outcome that is not a target outcome of its capability.
- It fails if an entry's owner is not its outcomes' SIP team, or if its target differs from the end of the SIP phase that finishes them.
- It fails if ranks break, if an entry ranks before one its outcomes depend on, or if an unfunded entry names no risk.
