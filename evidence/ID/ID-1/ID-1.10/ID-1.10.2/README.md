# ID-1.10.2: Physical Access Provisioning and Deprovisioning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [ID-1.10](https://github.com/jessestarkey/Kestrel/issues/49) |
| Issue | [#51](https://github.com/jessestarkey/Kestrel/issues/51) |
| Performed by | Security Team, with IT Operations and the PSO |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PE-2 (partial), AC-2 (partial) |

## What Was Done

A departure now removes the person's badge areas the same day. The personnel sync opens a Physical Access Removal request for every departed person, on the same decision that disables their accounts. This includes a person whose only remaining account is a Tier 0 account.

Each badge office removes the person's KESTREL areas within 4 hours of the request, and the PSO's security desk covers the hours the office is closed. The alternate site's facility agreed to the same terms for the KESTREL cage. A new grant still waits for the next daily roster, since a late badge costs nothing.

The request names every KESTREL site, because the sync does not hold the person's last roster. A site where the person held no area closes it with nothing to do.

## Artifacts

| Artifact | Kind |
|---|---|
| [The physical access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml), lifecycle section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_pacs.py), with its test | Real, in this repository |
| [The personnel sync](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml), removal task, and [its playbook test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/personnel-sync.yml) | Real, in this repository |
| [The PSO's same-day removal delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.10/ID-1.10.2/delivery-pso-same-day-removal.md) and [the alternate site's terms](https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-1/ID-1.10/ID-1.10.2/delivery-alternate-site-terms.md) | Notional, a record of an outside delivery |
| [AMP Section 4](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#4-account-lifecycle), physical access removal | Real, in this repository |

## How It Was Verified

- The check confirms the removal task loops over the sync's disable decisions and names the register's request, and that the 4 hours fall within the accounts' own 24-hour disable.
- The playbook test confirms every departure opens the removal, Tier 0 or not, and that the call keeps its token out of the log.
- The check's test proves a slower removal and a playbook that sends no removal are both rejected.
