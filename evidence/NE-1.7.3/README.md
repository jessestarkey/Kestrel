# NE-1.7.3: OT and Legacy Device Network Admission

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3 (partial) |

## What Was Done

Devices that cannot run a supplicant are now admitted by registered hardware address. The admission register names four classes from the OT device register: launch and recovery equipment, the ground data terminals, the operating site services appliances, and the payload processing workstation if it ever connects. The register's devices are the list ISE admits, written into one identity group at each change.

Each device is admitted only on its registered switch port and only into its class's zone. An unregistered address, or a registered one on another port or zone, is quarantined, and no class takes the default MAB result. Ground control stations and aircraft hold certificates and use EAP-TLS instead. The ground segment's own switches and firewalls are network devices and never authenticate to a port.

An address can be copied, so each zone these devices land in already assumes an impersonator, and the Guardian sensors watch its traffic. A ground segment quarantine raises a finding to the fleet operations watch, which the detection checks against the device register. The bench proves this in Phase 2, and each operating site takes it in Phase 3.

Items to confirm on a live system:
- Each bench device's admission on its registered port, and the quarantine of the same address on another port, on the spares bench.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nac.yaml), MAB block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_nac.py) | Real, in this repository |
| [The ground segment admission detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-admission.yaml) | Real, in this repository |
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) | Real, in this repository |
| The ISE identity group and the bench switch port bindings | Notional, would exist in a live system |

## How It Was Verified

- The admission check confirms every OT class without a certificate is admitted by MAB or is a network device, and that no class with a certificate is admitted by MAB.
- It confirms each MAB class identified by network signals binds its address and its port.
- Its test rejects a class left out, a certificate class admitted by MAB, and MAB without port binding.
