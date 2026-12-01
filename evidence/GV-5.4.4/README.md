# GV-5.4.4: Control Selection and Tailoring Draft

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.4](https://github.com/jessestarkey/Kestrel/issues/1459) |
| Issue | [#1463](https://github.com/jessestarkey/Kestrel/issues/1463) |
| Performed by | PMO ISSE |
| Approved by | AO, after SCA review |
| Controls supported | PL-11 (partial) |

## What Was Done

Section 5 selects the CNSSI 1253 columns for High confidentiality, High integrity, and Moderate availability, rather than one collapsed High baseline. Section 6 applies each overlay and the IL5 requirements, and Section 7 records six tailoring actions.

Each tailoring action carries its rationale, the SABER outcomes it affects, the SCA’s comment, and the AO’s decision. Actions 1 to 5 are decided, and action 6 awaits SCA review of version 1.1.

## Artifacts

| Artifact | Kind |
|---|---|
| [CCSD, Section 5, Baseline Selection](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#5-baseline-selection) | Real, in this repository |
| [CCSD, Section 7, Tailoring Actions](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md#7-tailoring-actions) | Real, in this repository |
| [The CCSD check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/check.py) and [its test of broken CCSDs](https://github.com/jessestarkey/Kestrel/blob/main/tools/ccsd/test_check.py) | Real, in this repository |
| [The SCTM](https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md), which reflects each tailoring action | Real, in this repository |
| The CCSD versions as uploaded to eMASS, and the AO’s approval memorandum for version 1.0 | Notional, would exist in a live system |

## How It Was Verified

- The check confirms Section 5’s columns match the categorization, and every tailoring action has its four parts.
- It also confirms the SCTM agrees with each action. SI-8 and SI-8(2) are marked Removed, and the scoped, added, and compensated controls are in the matrix. The check and its test run in the Validate infrastructure workflow whenever the CCSD or the SCTM changes.
