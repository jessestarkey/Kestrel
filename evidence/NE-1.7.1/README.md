# NE-1.7.1: 802.1X Port-Based Authentication Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations on the spares bench |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3 (partial) |

## What Was Done

The admission register now declares how Cisco ISE admits every wired device. EAP-TLS is the only method ISE's allowed protocols accept, so no password-based or tunneled method can admit a device. Certificates must come from the device 802.1X or aircraft and station profiles, pass the issuing authority's revocation check, and carry client authentication.

Enforcement covers every data center and alternate site segment, and every live zone on the spares bench, from Phase 2. The ACI leaf switches' host-facing ports, the alternate site switch, and the bench switch each run closed mode with one device per port. Out-of-band management ports and links between network devices sit outside 802.1X, each with its reason in the register.

Each site has its own policy service node, so a site cut off from the data center keeps admitting devices. The primary administration node sits in the data center and the secondary at the alternate site. A bench node joins the spares bench, registered in the OT device register, and each operating site gets its own node in Phase 3. ISE's records reach Splunk through a new network admission source, and a detection raises a node that stops reporting. CMP Section 9 now states the rules.

Items to confirm on a live system:
- The fabric's 802.1X port authentication policy on the ACI leaf switches, its host mode, and that the leaf models in service support it, confirmed on the APIC.
- The field names the Cisco ISE add-on extracts from each node's syslog, which the admission detections search.
- Each node's remote logging target and its timestamp format.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nac.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_nac.py), with its test | Real, in this repository |
| [The admission detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/network-admission.yaml) and the network admission source in [the source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml), with the bench policy service node | Real, in this repository |
| [The CMP, Section 9](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#9-network-access-control), admission | Real, in this repository |
| The ISE deployment, its nodes, and the switch port configuration | Notional, would exist in a live system |

## How It Was Verified

- The admission check confirms EAP-TLS is the only accepted method, every password-based method is refused, and each certificate profile exists with client authentication.
- It confirms every data center and alternate site segment is enforced or listed with a reason, every bench and site zone is enforced, and every point runs closed mode with one host per port.
- It confirms each site has a policy service node no later than its enforcement, and the source is configured in Splunk.
- Its test rejects 24 broken registers, among them PEAP accepted, an open-mode port, a site without a node, and a segment left out.
