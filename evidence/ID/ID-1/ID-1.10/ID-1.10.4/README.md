# ID-1.10.4: Physical Access Reconciliation and Audit

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [ID-1.10](https://github.com/jessestarkey/Kestrel/issues/49) |
| Issue | [#53](https://github.com/jessestarkey/Kestrel/issues/53) |
| Performed by | Security Team, with the PSO |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PE-2 (partial), AC-2 (partial) |

## What Was Done

Each quarter, every badge office now exports the badges holding a KESTREL area, and a script reconciles them with the roster. The script finds three kinds of badge: one no KESTREL account holds, one whose person no longer earns a roster row, and one holding an area the row does not name. Each finding opens a Physical Access Removal request, which closes within 10 days.

A revoked, expired, or suspended card holds nothing, so it is skipped. A roster area missing from a badge is listed for the record only, since the badge office cannot match a card it has not registered.

The first quarterly run falls after this procedure's approval, and its record goes in the register's reconciliations list.

## Artifacts

| Artifact | Kind |
|---|---|
| [The reconciliation script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs_reconcile.py) and the register's reconciliation section in [`pacs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml) | Real, in this repository |
| [The physical access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_pacs.py), with its test | Real, in this repository |
| [The PSO's assignment export delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.10/ID-1.10.4/delivery-pso-assignment-export.md) and [the alternate site's terms](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.10/ID-1.10.2/delivery-alternate-site-terms.md) | Notional, a record of an outside delivery |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), physical access reconciliation | Real, in this repository |

## How It Was Verified

- The test runs the script over sample exports and confirms each finding kind, a skipped revoked card, and a pending area that is not a finding.
- The check confirms the register's finding kinds are the script's, and fails on a run with a finding left open past 10 days.
- It also confirms AMP Section 4 names the quarterly run and its script.
