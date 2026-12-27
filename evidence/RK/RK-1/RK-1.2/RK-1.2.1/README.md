# RK-1.2.1: Risk Appetite/Tolerance Statement Development

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RK-1.2](https://github.com/jessestarkey/Kestrel/issues/1508) |
| Issue | [#1509](https://github.com/jessestarkey/Kestrel/issues/1509) |
| Performed by | Program Office (program manager, Dana Whitfield) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-28 (partial) and PM-9 (partial) |

## What Was Done

The program manager's draft in Section 2 of the Risk Management Program Charter set three tiers and their bands, but gave no reason for any of them. The draft now states each tier's priority and trade-off, and the AO approved it. Its three tiers are:
- **Flight safety and keys:** CCSD rows 6, 8, 10, and 13. Only Very Low is carried, and High and Very High are never carried.
- **Mission data:** every other CCSD row in production. Very Low and Low are carried, and Very High is never carried.
- **Analytic availability and development:** the dev/test spokes, experimentation, and analytic availability, with the same bands as mission data.

The approved statement is now a file, and the charter's tier table is generated from it. A check holds it to Section 1 and to the CCSD. Each tier must split Section 1's five ratings, in order, into its three bands. The lowest tier must cover the CCSD rows rated High and no others, so a CCSD revision that raises a row moves it there. Every other row must fall in one tier only. Its test proves fourteen broken statements are rejected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The appetite statement](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/appetite.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_appetite.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_appetite.py) | Real, in this repository |
| [The Risk Management Program Charter, version 0.7](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter), Section 2, and [its table build](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/wiki.py) | Real, in this repository |
| The AO's signed approval in eMASS | Notional |
