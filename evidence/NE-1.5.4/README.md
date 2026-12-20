# NE-1.5.4: Flow Logs Monitoring and Optimization

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it uses the SI-4 telemetry platform other outcomes hold |

## What Was Done

Splunk now compares the spokes' flow logs and the hub firewalls' traffic logs with every approved allow rule, which render.py writes into a lookup from the baseline. It raises traffic admitted by a rule the baseline does not hold, and flows denied more than 20 times in an hour between the same two subnets.

Each week it lists the allow rules that have carried no traffic for 90 days. The Platform Team asks each owning team whether the flow is still needed, and removes the rule through a change if not.

Items to confirm on a live system:
- That traffic analytics records the rule name in AclRule for VNet flow logs in Azure Government, and that the firewalls' traffic logs carry the rule name.

## Artifacts

| Artifact | Kind |
|---|---|
| [The segmentation flow detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/segmentation-flows.yaml) and the rule lookup [render.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) writes | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 8 | Real, in this repository |
