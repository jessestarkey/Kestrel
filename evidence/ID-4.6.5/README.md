# ID-4.6.5: Emergency Account Testing and Maintenance Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-21, on the demo clock |
| Story | [ID-4.6](https://github.com/jessestarkey/Kestrel/issues/160) |
| Issue | [#165](https://github.com/jessestarkey/Kestrel/issues/165) |
| Performed by | Owen Pritchard and Lena Marsh, Tier 0 administrators, with the ISSM approving the runbook |
| Approved by | Configuration Control Board, through AMP version 2.0 |
| Controls supported | AC-2(2) (partial) |

## What Was Done

The Break-Glass Account Retrieval runbook is now version 1.0, approved by the ISSM. Each quarter, both custodians exercise the cloud and directory sets by a planned use of it. They confirm each Splunk finding and the direct alert arrive, confirm a directory session is logged off at four hours, then rotate and reseal every credential used. AMP Section 11 sets the quarterly cadence.

Each quarter's test is a cycle issue on the board under this activity, and closes only once its record is filed. The first cycle, 2028-Q1, is due 2028-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Break-Glass Account Retrieval runbook](https://github.com/jessestarkey/Kestrel/wiki/Break-Glass-Account-Retrieval), version 1.0 | Real, in this repository |
| [AMP version 2.0](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#11-emergency-access), Section 11 | Real, in this repository |
| [The quarterly cycle](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |
| Each quarter's test record and custody log entries | Notional, would exist in a live system |

## How It Was Verified

- [The break-glass check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_break_glass.py) fails if AMP Section 11 or the runbook stops linking the register, or the quarterly test stops being a recurring cycle.
- The board's pace check fails while any cycle is past due without its record.
- Both run in the Validate infrastructure workflow.
