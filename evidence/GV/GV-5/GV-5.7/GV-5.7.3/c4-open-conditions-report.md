# GV-5.7.3 Condition C4: The Report of Conditions Open on 2030-03-31

> **Notional system.** KESTREL is fictional. This record shows how the program met the reporting step of condition C4 of the government AO's decision on IATT-2028-EXT.

| Field | Value |
|---|---|
| Condition | C4 of [the decision on IATT-2028-EXT](../GV-5.7.4/decision-iatt-2028-ext.md), plan step 2, due 2030-04-07 |
| Sent | 2030-04-07, on the demo clock |
| Prepared by | Marcus Oyelaran, ISSM, with Ruth Castellanos, chief engineer |
| Sent to | The government AO, through eMASS (Notional) |
| Also answers | R-3 of [RAR-2029-01](../../../../RK/RK-1/RK-1.7/RK-1.7.1/delivery-rar.md), the ranking and the POA&M items for open live confirmations |

## What Was Sent

The report is the [open board conditions register](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/board-conditions.yaml) as it stood on 2030-03-31, shown in full on the [Open Board Conditions](https://github.com/jessestarkey/Kestrel/wiki/Open-Board-Conditions) page. It is the same register the C6 list of 2030-01-31 came from, so the AO can compare the two entry by entry.

All 229 conditions open on 2030-01-31 were still open on 2030-03-31. No live confirmation closed in between.

| Test traffic standing | Conditions |
|---|---|
| A record shows the component carries test traffic | 0 |
| A record shows the component carries none | 197 |
| No record shows the standing | 0 |
| No component to carry traffic | 32 |

The data call of 2030-03-14 established the 193 standings the C6 list could not show. Its [record](c4-test-traffic-data-call.md) gives each team's answer.

## The Ranking Under R-3

The SCA's R-3 asked the program to close the live confirmations for every component that will carry production traffic by 2030-03-31, or rank the rest by mission criticality and give each one a POA&M item. None closed, so the chief engineer and the ISSM ranked the 197 component conditions on 2030-03-31. They used the risk appetite's tiers, which the CCSD rows already set.

| Tier | Conditions | POA&M item |
|---|---|---|
| Flight safety and keys | 26 | POAM-2030-005, completion 2030-10-31 |
| Mission data | 167 | POAM-2030-006, completion 2030-12-18 |
| Never carries production traffic | 4 | None needed |

The flight safety and keys tier covers command and control, the models, signed releases, and key material. The risk appetite never carries a High risk there, so its item completes first. The register's check fails a confirm or build condition with no tier, or with a tier whose POA&M item is missing or complete.

## What Follows

C4 stays open to 2030-05-31. Its stop and report term continues, and each monthly summary reads the same register. The ISSM will send the AO the register again whenever a live confirmation closes, or a component's standing changes to carrying test traffic.
