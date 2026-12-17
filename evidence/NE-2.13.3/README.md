# NE-2.13.3: Segregated Management Path

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.13](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(3) (partial), SC-2 (partial) |

## What Was Done

Administration reaches the enclave only from the privileged access workstations and the privileged access platform's session hosts. The access point register names those four sources and the administrative applications: SSH, RDP, VNC, Telnet, and firewall management.

The check fails any allow rule that carries an administrative application from another source, unless the register lists it with a reason. Three rules are listed: the release identity's SSH deployment and the two vulnerability scanners. Each is a machine identity with no interactive session.

The network devices' management interfaces already admitted only the session hosts. The check now fails if those sources and the register's differ. The administrative device filter in the privileged access register must also remain, since it blocks administrator sign-in from any other device.

The platform VDI pool reaches the session hosts' web portal through its own rule, so an administrator working remotely still goes through the privileged access platform. A Splunk detection raises any administrative session the hubs see from any other source.

Items to confirm on a live system:
- The first week of hub traffic logs shows no administrative session from outside the management sources. Security Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_access_point.py), with its test | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), rule `f52-platform-pool-to-privileged-access` | Real, in this repository |
| [The access point detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/access-point.yaml) | Real, in this repository |

## How It Was Verified

- The access point check passes, and its test rejects an administrative rule with no reason and management sources that differ from the session hosts.
- The rule base and device baseline checks pass with the new rule.
