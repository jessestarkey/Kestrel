# NE-2.13.4: Access Point Registration and Connection Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.13](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7(4) (partial) |

## What Was Done

DISA approved KESTREL's connection behind the Boundary Cloud Access Point at IL5 (see [the delivery record](delivery-disa-connection.md)). The approval covers the DMZ's edge and its VDI broker endpoints, on HTTPS alone, and the PPSM entries KESTREL registered.

The access point register records the approval and what it covers. The check fails if the rule base exposes any address or application inbound that the registration does not cover, or if an inbound rule has no PPSM entry. It also fails if the registration is anything but approved, since the enclave accepts traffic only after approval.

The register names the changes that update the registration before they accept traffic: a new exposed address, a new boundary service or port, a new impact level, or a new interconnection. CMP Section 10 now says the Security Impact Analysis flags each one, and the Security Team reviews the registration each year with the interconnection agreements.

Items to confirm on a live system:
- DISA's approval record matches the two exposed address blocks and the PPSM entries. Security Team (ISSM), by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The access point register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/access-point.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_access_point.py), with its test | Real, in this repository |
| [The PPSM baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml) | Real, in this repository |
| [CMP Section 10](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| [DISA's connection approval](delivery-disa-connection.md) | Notional |

## How It Was Verified

- The access point check passes, and its test rejects a registration missing an exposed address, one on the wrong applications, and an enclave accepting traffic before approval.
- The PPSM check passes on the same rule base.
