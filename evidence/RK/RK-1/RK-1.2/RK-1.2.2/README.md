# RK-1.2.2: Tolerance-to-Acceptance-Authority Tier Alignment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [RK-1.2](https://github.com/jessestarkey/Kestrel/issues/1508) |
| Issue | [#1510](https://github.com/jessestarkey/Kestrel/issues/1510) |
| Performed by | Program Office (program manager, Dana Whitfield), with the ISSM |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-28 (partial) |

## What Was Done

The charter, the SIP, and the SSP all said the AO's standing delegation to the PMO ISSE was recorded in the interim authorization to test. The authorization record held no delegation. The AO added it on approving the appetite statement, as an amendment to the record, with a ceiling for each column of the ladder. The PMO ISSE may accept Very Low risk to the flight safety and keys rows, and Low risk elsewhere. The ATO decision carries the delegation forward.

The acceptance ladder is written once, in the appetite statement, and the charter's appendix table is generated from it. The Risk Acceptance Process, Policy Exception Management, the AI/ML Governance Review Board, and the AI/ML Vendor/Model Risk Assessment read it by name. The check holds the ladder to five rules:
1. A rating is "Never carried" in a column when, and only when, it is in that tier's never band.
2. Every acceptor is a defined role, and no role names a person in the appointment register.
3. The highest rating each column accepts goes to the AO.
4. The PMO ISSE accepts nothing above the delegation's ceiling, and the delegation must exist in the authorization record.
5. Only the AO stands in for an unavailable PMO ISSE, and a request the AO cannot reach waits.

## Artifacts

| Artifact | Kind |
|---|---|
| [The appetite statement's ladder and roles](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/appetite.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_appetite.py) | Real, in this repository |
| [The delegation in the authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) | Real, in this repository |
| [The charter's appendix table](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#appendix-reference-data-and-live-registers) | Real, in this repository |
| The amended authorization decision in eMASS | Notional |
