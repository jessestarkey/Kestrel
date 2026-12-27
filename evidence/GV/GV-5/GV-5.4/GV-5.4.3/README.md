# GV-5.4.3: CCSD Periodic Update

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.4](https://github.com/jessestarkey/Kestrel/issues/1459) |
| Issue | [#1462](https://github.com/jessestarkey/Kestrel/issues/1462) |
| Performed by | PMO ISSE |
| Approved by | AO, after SCA review |
| Controls supported | RA-2 (partial) |

## What Was Done

The CCSD is revised whenever KESTREL takes on a new data source, mission, interconnection, or user population, or retires a type. Version 1.1 is the first revision.

Version 1.1 added the alternate site, service desk records as row 18, and the performer, Microsoft 365 DoD tenant, vendor, and parent organization device interconnections. It also proposed tailoring action 6 and the contingent recast of action 3, and it is in SCA review.

Each revision must pass the CCSD check before it merges, so a new type or a changed value cannot leave the categorization or the SCTM behind.

## Artifacts

| Artifact | Kind |
|---|---|
| [CCSD, Version History](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#version-history) | Real, in this repository |
| [The CCSD check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/check.py) and [its test of broken CCSDs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/test_check.py) | Real, in this repository |
| The SCA’s review of version 1.1, in progress | Notional, would exist in a live system |

## How It Was Verified

- Version 1.1 passes the check. The check and its test run in the Validate infrastructure workflow whenever the CCSD or the SCTM changes.
