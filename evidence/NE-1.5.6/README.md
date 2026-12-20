# NE-1.5.6: Segmentation Enforcement Validation and Exfiltration Testing

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it validates the AC-4 and SC-7(5) enforcement other activities hold |

## What Was Done

Twice a year the Platform Team and the Security Team place a probe in each source group and try every path that must stay closed. The plan covers the vendor split in both directions, every dev/test spoke against each production mission and ML spoke, and egress to an outside listener from every spoke and mission data segment.

A path counts as refused only when the connection times out, since a host that refuses the connection proves the path is open. The check confirms the rule base allows none of the paths, so any path that opens is a defect and becomes a POA&M item.

Items to confirm on a live system:
- The first cycle's probe runs and their record, with the testing provider's outside listener for that cycle.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segmentation test plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segments.yaml), in its validation section, and [the probe](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/segmentation_probe.py), with its test | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8 | Real, in this repository |
| The first semi-annual test record | Notional |
