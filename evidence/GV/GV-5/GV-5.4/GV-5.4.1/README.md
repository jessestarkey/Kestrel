# GV-5.4.1: Information Type Identification and Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.4](https://github.com/jessestarkey/Kestrel/issues/1459) |
| Issue | [#1460](https://github.com/jessestarkey/Kestrel/issues/1460) |
| Performed by | PMO ISSE |
| Approved by | AO, after SCA review |
| Controls supported | RA-2 (partial) |

## What Was Done

The CCSD inventories KESTREL’s 18 information types in Section 2. Each is mapped to NIST SP 800-60 or CNSSI 1253, with its source, its owner, and where it is held inside the boundary.

The mission types come from the Defense and National Security and the Intelligence Operations areas, which give no provisional values, so each of their values is reasoned in full.

## Artifacts

| Artifact | Kind |
|---|---|
| [CCSD, Section 2, Information Type Inventory](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#2-information-type-inventory) | Real, in this repository |
| [The CCSD check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/check.py) and [its test of broken CCSDs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/test_check.py) | Real, in this repository |
| The CCSD versions as uploaded to eMASS, and the AO’s approval memorandum for version 1.0 | Notional, would exist in a live system |

## How It Was Verified

- The check confirms Sections 2 and 3 list the same 18 types under the same numbers. The check and its test run in the Validate infrastructure workflow whenever the CCSD or the SCTM changes.
