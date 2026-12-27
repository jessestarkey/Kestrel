# GV-1.2.2: Role Assignment and RACI/Responsibility-Matrix Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [GV-1.2](https://github.com/jessestarkey/Kestrel/issues/1352) |
| Issue | [#1354](https://github.com/jessestarkey/Kestrel/issues/1354) |
| Performed by | ISSM |
| Approved by | Program manager |
| Controls supported | PM-1 (partial), PM-2 (partial) |

## What Was Done

The responsibility matrix in the SSP binds 19 governance activities to positions, from categorization and the SADD through releases, risk acceptance, incidents, spills, and the matrix itself. Each row separates who performs the work from who approves it, who is consulted, and who is informed.

It binds positions rather than people, so it survives a change of role holder. It also records that the Security Team and the CSSP hold no administrative roles beyond the exceptions Privileged Access Control lists.

## Artifacts

| Artifact | Kind |
|---|---|
| [SSP, Section 2, Responsibility Matrix](https://github.com/jessestarkey/Kestrel/blob/main/docs/06-ssp/index.md#responsibility-matrix) | Real, in this repository |
| [Its source, `tools/ssp/raci.md`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ssp/raci.md) | Real, in this repository |
| [Decision CCB-2027-005](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- Each of the 19 rows has exactly one approver and at least one performer.
- No row has the same party both performing and approving a security decision, as the SABER requires before assessment.
