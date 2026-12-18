# ID-1.10.1: PACS-to-Identity Platform Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [ID-1.10](https://github.com/jessestarkey/Kestrel/issues/49) |
| Issue | [#50](https://github.com/jessestarkey/Kestrel/issues/50) |
| Performed by | Security Team, with the PSO and IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-137](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PE-2 (partial), PE-3 (partial), AC-2 (partial) |

## What Was Done

Badge authorizations for KESTREL's controlled areas now derive from the same directory record and role as each person's logical access. KESTREL runs no physical access control system of its own. The PSO runs the systems at the data center and both operating sites, and the parent organization's facility runs the one at the alternate site.

- **The register.** [`pacs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml) lists each site's system, its operator, and the eight controlled areas KESTREL's roles reach. An area is granted by an entitlement bundle or a privileged tier, never by a person's name, so a change of role changes the badge.
- **The roster.** A daily job after the personnel sync runs [`pacs_roster.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs_roster.py) over the directory's anchored accounts. It writes one roster per site, keyed by DoD ID number, holding only that site's areas. A Tier 0 administrator's separate Tier 0 account adds the Tier 0 cage to the same person's row.
- **The handoff.** The job attaches each roster, with its SHA-384 hash, to the standing Physical Access Roster request. Each badge office reads it through the access proxy and imports it, linking each CAC to its row by the DoD ID number.
- **Removal.** A person absent from the roster loses every KESTREL area at the next import. A disabled account, or one in the Disabled OU, drops the person from the roster.

AMP Section 4 now states the integration, the roster's fields, and its daily run. Provisioning in step with each account change and the correlation of badge events with sign-ins follow in Phase 3.

## Artifacts

| Artifact | Kind |
|---|---|
| [The physical access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml), [the roster builder](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs_roster.py), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_pacs.py) | Real, in this repository |
| [AMP, Section 4, Account Lifecycle](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle) | Real, in this repository |
| [The PSO's delivery](delivery-pso-pacs.md) and [the alternate site facility's delivery](delivery-alternate-site-pacs.md) | Notional, would exist in a live system |
| The daily rosters on the Physical Access Roster request, and each badge office's import log | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every KESTREL site has a system run outside KESTREL with a delivery record. It confirms every area is granted by a real bundle or tier, and only Tier 0 grants a Tier 0 area.
- It also confirms the roster carries the DoD ID number and nothing beyond its four fields, and that AMP Section 4 names the roster and its daily run.
- Its test proves that the check rejects nine broken copies of the register. It also proves the roster joins a person's accounts, drops disabled accounts, and splits areas by site.
