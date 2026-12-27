# GV-5.4.2: Provisional Impact Value Assignment per Information Type

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.4](https://github.com/jessestarkey/Kestrel/issues/1459) |
| Issue | [#1461](https://github.com/jessestarkey/Kestrel/issues/1461) |
| Performed by | PMO ISSE |
| Approved by | AO, after SCA review |
| Controls supported | RA-2 (partial) |

## What Was Done

Section 3 assigns each type its confidentiality, integrity, and availability values under FIPS 199 as CNSSI 1253 qualifies it. Every departure from the catalog has a rationale, and so does every type with no catalog value.

The high-water mark is High confidentiality from row 13 alone, High integrity from rows 6, 8, 10, and 13, and Moderate availability. The AO concurred on 2026-08-28.

## Artifacts

| Artifact | Kind |
|---|---|
| [CCSD, Section 3, Provisional Impact Values](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#3-provisional-impact-values) | Real, in this repository |
| [CCSD, Section 4, System-Level Categorization](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#4-system-level-categorization-carried-in) | Real, in this repository |
| [The CCSD check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/check.py) and [its test of broken CCSDs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/test_check.py) | Real, in this repository |
| The CCSD versions as uploaded to eMASS, and the AO’s approval memorandum for version 1.0 | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every value is a valid level, every departure has a rationale, and nothing claims to match the catalog when it does not.
- It also confirms Section 4 is the high-water mark of Section 3, and that each High objective names the rows that set it. The check and its test run in the Validate infrastructure workflow whenever the CCSD or the SCTM changes.
