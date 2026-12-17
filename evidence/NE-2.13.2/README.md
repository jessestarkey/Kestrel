# NE-2.13.2: Mission-Owner Boundary Security Stack

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.13](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(8) (partial) |

## What Was Done

The mission owner's stack at the access point's inner edge was built by earlier network work. This activity records it as one ordered stack, so a change to any layer shows up against the boundary it protects.

Inbound traffic meets Threat Prevention on the hub firewalls in blocking mode, then the DMZ's edge WAF policies. Outbound traffic meets URL filtering and named destinations on the hub firewalls, then Threat Prevention in blocking mode. Each layer names the register that sets it.

The stack's telemetry goes to Splunk through the management log rule, and on to the CSSP through the CSSP telemetry app. The check fails if a register named for a layer is missing, if inbound or outbound paths stop blocking in the threat prevention register, if URL filtering blocks nothing, or if the telemetry rule leaves the rule base.

Items to confirm on a live system:
- The deployed hub firewalls carry the strict profile group on every inbound and outbound rule. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_access_point.py), with its test | Real, in this repository |
| [The threat prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml) and [the WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml) | Real, in this repository |
| The hub firewalls' running security profiles | Notional |

## How It Was Verified

- The access point check passes, and its test rejects an inbound layer that only alerts and a telemetry rule that does not exist.
- The threat prevention and WAF checks pass on the registers the stack names.
