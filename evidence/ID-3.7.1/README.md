# ID-3.7.1: Default Credential Remediation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5 (partial) |

## What Was Done

The new OT device register, `infra/identity/ot-devices.yaml`, has one entry for every class of equipment the system description deploys as OT. Each entry lists the vendor-default or well-known credentials the class ships with, and what was done with each. A default is replaced with a credential unique to the device, or it is removed or disabled. No class keeps a default in place. Replaced credentials sit in the KESTREL-GroundSegment safe, and each rotates in the device's next maintenance window.

The IT/OT DMZ is the one class left out, since its servers are ordinary hosts under the server baselines. The payload processing workstation is listed but never connected, so it has no bench device.

The register also lists the eight devices on the spares bench, where Phase 2 proves each control. Each device records the date its defaults were remediated, and a device without that date fails the check. Each operating site's devices join the register when the fleet integrates in Phase 3. No class has a default that cannot be changed today. One that could not would go behind the gateway Gateway-Based Credential Proxying builds.

A new check, `check_ot_devices.py`, fails a class the system description lacks or omits, a default left in place or without its method, a replacement not unique per device, a vault that privileged.yaml does not build, and a bench device without its remediation date. Its test rejects 20 broken copies.

Items to confirm on a live system:
- Each default credential as the manufacturers' documentation describes it, since the register's list is notional.
- The remediation date of each spares bench device, recorded by Fleet Operations when it is done.
- That each replaced credential is onboarded to the KESTREL-GroundSegment safe.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) | Real, in this repository |
| [The OT device check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_devices.py), with its test | Real, in this repository |
| [AMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-and-secret-rotation) | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), with the KESTREL-GroundSegment safe | Real, in this repository |
| Fleet Operations' remediation record for each bench device | Notional, would exist in a live system |

## How It Was Verified

- The OT device check confirms every OT class in the system description has an entry and every default is replaced, removed, or disabled, with its method.
- Its test rejects a class left out, a default left in place, a shared replacement password, an unbuilt vault, and a device with no remediation date.
