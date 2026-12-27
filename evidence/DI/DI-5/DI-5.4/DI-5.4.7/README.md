# DI-5.4.7: EDR Passive/Audit Mode

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-07, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#300](https://github.com/jessestarkey/Kestrel/issues/300) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SI-4 (partial), SI-4(2) (partial), SI-4(5) (partial) |

## What Was Done

Every Defender for Endpoint sensor runs in audit mode for Phase 1. It reports every detection to the Microsoft 365 DoD tenant, whose alerts reach Splunk Enterprise Security and the CSSP, and EDR in block mode stays off in the tenant until DI-5.4.6 turns it on. The antivirus engine runs in real time on every host, as the Defender Antivirus STIG requires.

Hosts running payload vendor software carry kestrel_payload_vendor in the inventory, and their engine runs passive, reporting but never blocking or removing. They stay passive until the vendor software is profiled and its exclusions are recorded in the CMP. Passive mode on Windows would turn off the real-time protection the STIG requires, so the role refuses it there without a recorded deviation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The defender_endpoint role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_endpoint) | Real, in this repository |
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml), its tenant settings and each class's mode | Real, in this repository |
| The tenant's advanced features page, with EDR in block mode off | Notional, would exist in a live system |

## How It Was Verified

- The endpoint coverage check fails if a class runs in any mode but audit or passive, or if a class other than the payload vendor hosts runs passive.
- It fails if EDR in block mode is turned on before DI-5.4.6 is done, or if Windows stops refusing passive mode.
- The quarterly configuration review confirms the tenant's settings against the baseline, since the portal holds them.
