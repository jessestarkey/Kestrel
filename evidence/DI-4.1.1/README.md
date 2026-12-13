# DI-4.1.1: Personally-Owned Device (BYOD) Posture Determination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-25, on the demo clock |
| Story | [DI-4.1](https://github.com/jessestarkey/Kestrel/issues/1612) |
| Issue | [#1613](https://github.com/jessestarkey/Kestrel/issues/1613) |
| Performed by | The PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board, through CMP version 0.21 and CCB-2027-082 |
| Controls supported | AC-20 (partial), AC-20(1) (partial), AC-20(2) (partial), AC-20(3) (partial) |

## What Was Done

CMP Section 5 records the determination: no device KESTREL does not own joins its network, and no AO exception allows one. Performer laptops reach KESTREL only through the identity-aware access proxy and the VDI brokers, after a posture check. Parent organization devices use the proxy alone (F38), and vendor devices use only the vendor host pool (F37).

The performer's and parent organization's interconnection security agreements hold the other side of the terms. Each puts its devices under KESTREL's posture check and makes the party responsible for keeping them compliant. Because the determination is a prohibition with no exception, AC-20(1) and AC-20(3) apply only if an exception is ever approved, and AC-20(2) is settled by the same prohibition on program portable storage.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP version 0.21](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#5-device-compliance), Section 5 | Real, in this repository |
| [The interconnection agreement register](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml), KESTREL-ISA-2027-03 and KESTREL-ISA-2027-04 | Real, in this repository |
| The signed agreements and the performer's CMMC Level 2 attestation | Notional, would exist in a live system |

## How It Was Verified

- [The device compliance check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_device_compliance.py) fails if CMP Section 5 stops prohibiting devices KESTREL does not own, allows an exception, or drops the F37 and F38 paths. It also fails if either agreement drops the posture check or the duty to keep devices compliant.
- The interconnection check ties each agreement to its flows and firewall rules. Both run in the Validate infrastructure workflow.
