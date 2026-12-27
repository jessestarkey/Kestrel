# DI-7.1.1: VPMP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-29, on the demo clock |
| Story | [DI-7.1](https://github.com/jessestarkey/Kestrel/issues/317) |
| Issue | [#318](https://github.com/jessestarkey/Kestrel/issues/318) |
| Performed by | Security Team lead, with IT Operations and Fleet Operations |
| Approved by | Configuration Control Board |
| Controls supported | RA-1 (partial) and SI-1 (partial) |

## What Was Done

The VPMP sets remediation deadlines by severity and asset class, the scoring that sets each finding's severity, the rollout rings and rollback points, and OT validation from Phase 3. It also sets the exception path and how security directives are received and tracked. The plan was drafted in 2026, so the Security Team rechecked it against what has been built since.

The recheck found four problems, and version 1.0 corrects them. Section 5's approval rule let the AO accept risks the risk charter never lets anyone carry, so the section now defers to the charter's table. Exceptions had no maximum length, and now last at most a year, the charter's limit. The plan also used Tier 0 and Tier 1 from two different scales without naming either, and its source versions were stale.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Vulnerability and Patch Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan), version 1.0 | Real, in this repository |
| [The plan check](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/vpmp/test_check.py) | Real, in this repository |
| [The accepted container vulnerability register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/vulnerability-exceptions.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_container_scanning.py), now with review dates | Real, in this repository |
| [Decision CCB-2027-050](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The plan check confirms the severity bands run from 0.1 to 10.0 with no gap, and the deadlines lengthen as severity falls. It also confirms each phase marker matches the SIP, Section 5 defers to the risk charter's table, and the container gate enforces Section 5's limits. Its test proves it rejects eight kinds of drift. Both run in the Validate infrastructure workflow on every change.
- Run against draft 0.1, the check reported the restated approval rule and the missing one-year limit, and version 1.0 passes it.
