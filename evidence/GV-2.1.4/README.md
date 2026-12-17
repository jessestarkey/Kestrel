# GV-2.1.4: Policy Publication and Version Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.1](https://github.com/jessestarkey/Kestrel/issues/1374) |
| Issue | [#1378](https://github.com/jessestarkey/Kestrel/issues/1378) |
| Performed by | Marcus Oyelaran, ISSM, with the Platform Team for the publishing pipeline |
| Approved by | Program manager, for the charter's Section 1, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-1 (partial) |

## What Was Done

Every approved document is published in Confluence, whose page history is its version control, and every population the document binds reads it through a KESTREL account. Publishing is limited in two ways. A hand-written page may be published only by its owner and the ISSM, under the space's page restrictions. A generated page, such as the System Security Policy or the Rules of Behavior, is published only by the pipeline's service account. It comes from the reviewed main branch over transfer path T10, so no one edits it in place.

Every page in the document register carries its version, date, and approving authority in a Document Control table, and a version history whose last row is that version and date. The policy framework check reads all 17 published pages beneath the policy and fails when one lacks those fields, when its history disagrees with its version, or when it is dated after the clock. The ground segment is the control-system enclave, and no path carries documents into it. Its stations therefore hold printed copies of the documents that bind them. Each copy shows its version and date, and Fleet Operations' operations lead replaces it within 5 business days of a new version.

## Artifacts

| Artifact | Kind |
|---|---|
| [`framework.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/framework.yaml), its `lifecycle.publication` block | Real, in this repository |
| [The policy framework check](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/check.py), rule (7), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/policy/test_check.py) | Real, in this repository |
| [Transfer path T10](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/paths.yaml), which publishes generated pages | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 1, Publication | Real, in this repository |
| The Confluence space's page restrictions, and the printed copies at the stations | Notional |

## How It Was Verified

- The check passes on the 17 committed pages, each with a history that ends in its current version and date.
- Its test rejects a framework that provides no copy for the control-system enclave.
- The page restrictions on the Confluence space are a confirm item for a live system.
