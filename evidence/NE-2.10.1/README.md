# NE-2.10.1: CDS Product Selection and Baseline List Compliance

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since product selection is authorization evidence for the solution, kept in the traceability artifact |

## What Was Done

KESTREL does not select or own a cross domain product. It uses the enterprise solution a DoD cross domain service provider operates, and the provider chose the product from the NCDSMO Baseline List. KESTREL's part is to register its requirement early and to confirm that its configuration fits what was assessed.

The PMO ISSE registered KESTREL's two flows with the provider when the IL6 feedback requirement was identified, before the DMZ design was fixed. The register records the product, the Everfox Trusted Gateway System, with its Baseline List status, its Raise the Bar result, and its laboratory assessment. Everfox's public pages describe the product as Raise the Bar evaluated and NCDSMO listed, with two-person review, file sanitization, and malware scanning.

The Baseline List itself is not public, and NSA's pages refused automated reading. So the provider confirmed the entry and KESTREL's configuration from its own records, in a delivery record. The provider's assessor reviews KESTREL's flows as a configuration change before the first transfer in Phase 3.

Items to confirm on a live system:
- The product's Baseline List entry and version, re-read from the provider's records at each change, owned by the Program Office (PMO ISSE), by 2029-03-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| [The Baseline List delivery](delivery-baseline-list.md) | Notional |
| The provider's registration of KESTREL's requirement | Notional, would exist in a live system |

## How It Was Verified

- The cross domain check fails if the register names no product, Baseline List entry, Raise the Bar result, laboratory assessment, or registration.
- It fails if a fact only the provider can confirm has no delivery record, or if the provider is not current in the provider register.
- Everfox's product pages were read for the vendor's claims. They do not mention a dirty word search, which KESTREL relies on the provider to confirm.
