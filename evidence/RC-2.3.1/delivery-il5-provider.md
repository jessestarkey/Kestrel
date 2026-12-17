# Delivery: Locked Blob Storage in the Second IL5 Region

> **Notional.** KESTREL is fictional. This record stands in for a provider's answer a live program would file. No support case or letter number is real.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, Azure Government support |
| Delivered | A written confirmation of IL5 scope, and Microsoft's WORM attestation letter for immutable Blob storage |
| Date | DATE-PENDING |
| Received by | Platform Team, with ISSM Marcus Oyelaran |
| Closes | The provider register's item `immutable-blob-attestation` |

## What Was Delivered

The immutable backup store in US Gov Arizona was built under RC-1.2.1, so the region and the store itself were not what RC-2.3.1 waited on. What it lacked was the provider's word on the lock. Specifically, KESTREL asked two things. First, whether version-level immutability and locked time-based retention in US Gov Arizona sit inside the IL5 provisional authorization's audit scope. Second, for Microsoft's letter attesting that a locked policy keeps data in a WORM state, which Microsoft's documentation says Azure Support provides on request.

Azure Government support confirmed both features inside the IL5 audit scope in US Gov Arizona, and it supplied the attestation letter. The Platform Team filed the letter with the backup store's evidence.

## What It Allows

The locked container policy on the shared home's copy counts as a compliance-mode lock in the immutability register. The Contingency Plan may state that no account, the provider's operators included, can shorten or remove it.

## Limits and Open Terms

- The letter covers locked policies only. Veeam writes unlocked per-version policies on its own container, so the Veeam copy in Arizona stays in governance mode, and the letter does not change that.
- Immutability is incompatible with point-in-time restore and last access tracking, and the store uses neither.
- The confirmation is re-checked with the provider's authorization at each quarterly provider review.
