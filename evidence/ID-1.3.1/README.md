# ID-1.3.1: Identity Platform Adoption

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-03-15, on the demo clock |
| Story | [ID-1.3](https://github.com/jessestarkey/Kestrel/issues/18) |
| Issue | [#19](https://github.com/jessestarkey/Kestrel/issues/19) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, through the AMP |
| Controls supported | IA-2 (full), AC-2 (partial) |

## What Was Done

Active Directory in the mission data center is the authoritative system of record for every KESTREL identity, with a warm standby at the alternate site. Entra Connect Sync copies it into Entra ID, which handles federation and access policy for cloud sign-in. If the cloud is unreachable, directory logon, the stations’ local CAC checks, and break-glass keep working.

KESTREL was built new, so there were no older identity stores to consolidate. Every system that consumes identity is built against this platform from the start.

## Artifacts

| Artifact | Kind |
|---|---|
| [AMP, Section 1, Directory structure](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#1-identity-proofing-and-population-management) | Real, in this repository |
| [The selection in the Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/02-identity.md#id-13-centralized-identity-platform) | Real, in this repository |
| [The directory structure as code](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/ad_structure) and [the Entra ID administrative units](https://github.com/jessestarkey/Kestrel/tree/main/infra/identity/entra) | Real, in this repository |
| [Decision CCB-2027-006](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The domain controllers’ build records, and Entra Connect Sync’s configuration export and sync status | Notional, would exist in a live system |

## How It Was Verified

- The platform matches the SIP’s selection and the AMP’s description, and the approved AMP names it.
