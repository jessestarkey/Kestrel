# RK-1.7.1: RAR Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-05-31, on the demo clock |
| Story | [RK-1.7](https://github.com/jessestarkey/Kestrel/issues/1530) |
| Issue | [#1531](https://github.com/jessestarkey/Kestrel/issues/1531) |
| Performed by | SCA, with the Security Team (ISSM) for intake into the risk register |
| Approved by | Configuration Control Board, [CCB-2027-201](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3 (partial) |

## What Was Done

The SCA wrote Risk Assessment Report RAR-2029-01 from SAR-2029-01 and the risk register, and delivered it on 2030-03-06. It scores each of the eleven findings and states three combined risks. AGG-1 joins four findings into one High risk in the flight safety and keys tier. AGG-2 joins two findings, an existing entry, and an observation. AGG-3 restates SAR-2030-004 against the mission data tier.

The ISSM entered the report's risks on 2030-03-10. A risk the register already held merged into its entry, so SAR-2030-005 joined RISK-2028-011 and AGG-3 joined RISK-2030-004. The rest became RISK-2030-001 to RISK-2030-012, each with the RAR's likelihood and impact, a named owner, and its POA&M items. The deliveries register maps every stated risk to its entry, and the intake check fails an entry whose score differs from the report's.

AGG-1 is High in a tier where the risk appetite never carries a High risk. RISK-2030-011 records the treatment as avoid. KESTREL enters no production operation until R-1 and R-3 bring it below High.

## Artifacts

| Artifact | Kind |
|---|---|
| [RAR-2029-01](delivery-rar.md), with [its data](delivery-rar.yaml) | Real, in this repository, as delivered |
| [The risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), RISK-2030-001 to RISK-2030-012 and RISK-2028-011 | Real, in this repository |
| [The deliveries register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/deliveries.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_intake.py) | Real, in this repository |

## How It Was Verified

`python tools/authorization/intake.py --check` traces every stated risk to a SAR finding, a register entry, or a SAR observation, and every finding to a stated risk. It also confirms each stated risk is entered with the RAR's score. `python tools/risk/links.py --check` holds each entry's POA&M items and controls.
