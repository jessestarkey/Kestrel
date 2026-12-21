# NE-1.7.2: NAC Device Compliance/Posture Policy Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-1.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3 (partial) |

## What Was Done

The posture policy is now set in the admission register and stated in CMP Section 9. It applies to the privileged access workstations and to the data center and alternate site servers, and ISE reassesses each device every four hours. A device must meet three requirements: a valid device certificate, a running and reporting Defender for Endpoint sensor, and no operating system finding past its VPMP deadline.

Each requirement names the source of its threshold, namely the KMP's certificate profiles, the endpoint protection coverage register, and the VPMP's tier deadlines. A change to those sources changes admission without a change to the policy. A change to the requirements themselves goes through CMP Section 2 as an event-driven change. A device that fails is quarantined at once, with no grace period.

Ground segment devices take no posture agent, since their manufacturers' images cannot host one. They are held to their OT baselines and the Guardian sensors' learned behavior instead, as the register records.

Items to confirm on a live system:
- That the Secure Client posture module runs on the RHEL and Windows Server releases in service, and can test the Defender for Endpoint sensor service.
- How ISE reads the patch requirement from the vulnerability findings each day.

## Artifacts

| Artifact | Kind |
|---|---|
| [The admission register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/nac.yaml), posture block, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_nac.py) | Real, in this repository |
| [The CMP, Section 9](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#9-network-access-control), posture | Real, in this repository |
| The ISE posture policy and its conditions | Notional, would exist in a live system |

## How It Was Verified

- The admission check confirms the three requirements exist, each names its source, the grace period is zero, and CMP Section 9 states each one.
- Its test rejects a dropped requirement, a requirement with no source, and a grace period.
