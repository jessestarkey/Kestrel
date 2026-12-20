# NE-1.5.3: Workload/Application-Based Security Grouping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it is the grouping the allow and deny rules are written against |

## What Was Done

Every segmentation rule now names a group rather than an address. The approved-flow baseline records a tier for every spoke subnet, such as presentation, application, or data, and the spoke tags give each group's environment, classification, and payload vendor.

The check fails a new subnet with no tier, a namespace missing its team, environment, app, or vendor label, and any rule or network policy that names an address no group resolves to.

## Artifacts

| Artifact | Kind |
|---|---|
| [The approved-flow baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml), with its grouping section | Real, in this repository |
| [The grouping check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_grouping.py), with its test | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8 | Real, in this repository |
