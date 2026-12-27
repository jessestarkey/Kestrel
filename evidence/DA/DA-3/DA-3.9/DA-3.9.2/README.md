# DA-3.9.2: Certificate Inventory and Dashboard Maintenance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [DA-3.9](https://github.com/jessestarkey/Kestrel/issues/1055) |
| Issue | [#1057](https://github.com/jessestarkey/Kestrel/issues/1057) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-2027-122](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-17 (partial) |

## What Was Done

Keyfactor Command already held the inventory and routed expiry alerts on an Owner field, but nothing said which fields every certificate must carry or what the estate view shows. A file now declares both, and a check holds it to the certificate profiles, the four watches, and the tagging framework.

Every certificate carries five things. Keyfactor reads the issuing authority and expiry from the certificate itself. Owner, Purpose, and BindingLocation are required metadata, so Keyfactor's request workflow refuses an enrollment that leaves one empty. Owner takes the tagging framework's team values, and Purpose a profile or external anchor. A certificate is managed when every field is filled and it sits in a store Keyfactor manages or renews by autoenrollment or istiod.

The KESTREL Certificate Estate dashboard has five panels, each backed by a Keyfactor collection. The unmanaged count leads, since it measures the gap between what KESTREL manages and what it runs. The others show coverage by profile and site, certificates inside their alert lead time by owner, certificates outside the baseline, and missing metadata. The outside-baseline panel uses the same collection the third watch alerts on, so the two cannot disagree. The on-duty Tier 0 administrator reviews the dashboard each week and assigns an owner to each unmanaged certificate.

The dashboard stays off the Pages site. Its counts come from Keyfactor's live inventory, which the repository cannot build.

Items to confirm on a live system:
- That Keyfactor Command 25.4's request workflow can require the three metadata fields on every enrollment path, cert-manager's issuer included.
- Each collection's query, and the first week's unmanaged count.

## Artifacts

| Artifact | Kind |
|---|---|
| [The certificate inventory and dashboard file](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/inventory.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/check_estate.py) and its test | Real, in this repository |
| [KMP, Section 4, Certificate Management](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#4-certificate-management), Inventory and dashboard | Real, in this repository |
| The dashboard, its collections, and the metadata in Keyfactor | Notional |

## How It Was Verified

- The check passes on the committed file.
- Its test rejects 13 broken copies. These include an optional owner, no binding location, alerts routed on a field the inventory lacks, and the unmanaged count moved from first. They also include a view with no panel, a non-compliant panel apart from the watch, and a dashboard nobody reviews.
