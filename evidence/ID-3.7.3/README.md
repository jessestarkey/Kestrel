# ID-3.7.3: Gateway-Based Credential Proxying

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [ID-3.7](https://github.com/jessestarkey/Kestrel/issues/126) |
| Issue | [#129](https://github.com/jessestarkey/Kestrel/issues/129) |
| Performed by | IT Operations, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3 (partial), IA-3(1) (partial) |

## What Was Done

Launch and recovery equipment cannot authenticate itself, so the OT device register now names its gateway. The operational ground control station authenticates on its behalf with the station certificate, over conduit C2. A maintainer signs in at the station with the gateway credential, never at the launcher.

The device check now requires the gateway class to hold a certificate, and every conduit rule into the launch and recovery zone to come only from the station zone over C2. CyberArk privileged sessions were considered as the gateway and rejected, since the brokered maintenance conduit reaches only stations.

Items to confirm on a live system:
- That the launcher controllers accept commands only from the station on conduit C2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml), the launch and recovery class | Real, in this repository |
| [The OT device check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_devices.py), with its test | Real, in this repository |
| [AMP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-lifecycle), gateway for equipment that cannot authenticate | Real, in this repository |

## How It Was Verified

- The OT device check passes, and its test rejects 31 broken registers, including a gateway with no certificate and a rule that bypasses C2.
