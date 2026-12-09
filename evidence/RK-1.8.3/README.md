# RK-1.8.3: POA&M Closure Verification and Evidence Collection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-02, on the demo clock |
| Story | [RK-1.8](https://github.com/jessestarkey/Kestrel/issues/1534) |
| Issue | [#1537](https://github.com/jessestarkey/Kestrel/issues/1537) |
| Performed by | KESTREL ISSM |
| Approved by | Configuration Control Board |
| Controls supported | CA-5 (partial) and PM-4 (partial) |

## What Was Done

An ISSO outside the owning team closes an item, after retesting by the method that found the weakness. The closure evidence is filed in the program evidence repository and linked from the item, and the SSP is updated where the fix changed an implementation.

The Governance Program Charter's appointment register still lists the ISSOs as to be appointed, so no item can close until they are. The decision records this.

## Artifacts

| Artifact | Kind |
|---|---|
| [The POA&M procedure](https://github.com/jessestarkey/Kestrel/wiki/Plan-of-Action-and-Milestones), version 1.0 | Real, in this repository |
| [The POA&M check](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/poam/test_check.py) | Real, in this repository |
| [The program evidence repository](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/evidence/main.tf), where closure evidence is filed | Real, in this repository |
| [Decision CCB-2027-052](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The POA&M check passes on the register. Its test builds a sound sample, an open item and a closed one, which passes, and fourteen broken versions, which each fail for their own reason. Both run in the Validate infrastructure workflow on every change.
- The check rejects a closure verified by the owning team, a closure by a different method, and one whose evidence is not in the repository.
