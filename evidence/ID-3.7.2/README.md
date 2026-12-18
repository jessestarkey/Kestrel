# ID-3.7.2: Network-Based Device Identity Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [ID-3.7](https://github.com/jessestarkey/Kestrel/issues/126) |
| Issue | [#128](https://github.com/jessestarkey/Kestrel/issues/128) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-126](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3 (partial) |

## What Was Done

Equipment that cannot hold a certificate is now identified by network signals. The OT device register defines four, namely the registered hardware address, a switch port bound to that address, the Guardian sensor's learned traffic profile, and the zone the zone model assigns. Each class must match at least three, including zone placement and one bound to the port or the address.

Five classes are identified this way. These are the launch and recovery equipment, the ground segment's switches and firewall, and the site services. Each anchors to its zone in `infra/network/ot-zones.yaml`. Datalink terminals prove themselves with the datalink keys instead.

`render.py` writes the bench devices into a new Splunk lookup, `kestrel_ot_devices`. A new High detection reads the Guardian sensor's asset records from the `ot` index. It raises any hardware address the register does not hold, and any registered device seen in a zone other than its class's.

The register records hardware addresses and switch ports, not IP addresses. The spares bench sits on 10.50.0.0/24, outside the operating sites' 10.40.0.0/16, and that open condition is not resolved here. Until the bench joins the segment plan, the detection names no zone there, so only the unregistered device case applies on the bench.

Items to confirm on a live system:
- The Guardian asset record field names the detection assumes, `mac` and `ip`, once the ground segment source is configured.
- That each bench switch port has port security learning only the registered address.
- Each device's real hardware address, which replaces the locally administered placeholder.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) | Real, in this repository |
| [The OT device check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_devices.py), with its test | Real, in this repository |
| [The device identity detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-device-identity.yaml), and the rendered `kestrel_ot_devices` lookup | Real, in this repository |
| [The OT zone model](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| [AMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-and-secret-rotation) | Real, in this repository |
| The detection's first run against the bench sensor | Notional, would exist in a live system |

## How It Was Verified

- The OT device check confirms each network-identified class has at least three known signals, with zone placement and a port or address binding. It also confirms each zone is one the zone model defines, and that the detection and lookup are in place.
- Its test rejects too few signals, no zone placement, an unknown signal, a zone the model lacks, duplicate addresses, and a missing detection.
- The render check confirms the committed lookup matches the register.
