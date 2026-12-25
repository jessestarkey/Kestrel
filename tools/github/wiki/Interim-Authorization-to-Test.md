> **Notional system.** KESTREL is fictional. This page stands in for the AO's decision in eMASS. The [authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) holds its terms, and a check in the Validate infrastructure workflow holds the record to them.

# KESTREL Interim Authorization to Test

| Field | Value |
|---|---|
| Decision | Interim authorization to test |
| Authorizing official | The government AO |
| Requested | 2028-02-03, by Marcus Oyelaran, ISSM |
| Granted | 2028-02-04 |
| Ends | The ATO decision on 2029-06-30, or sooner if the AO gives notice that a condition has lapsed |
| Extension | Requested 2029-06-18 by Marcus Oyelaran, ISSM, to 2030-06-30 with the scope and conditions unchanged, because the ATO submission slipped. Under review by the government AO, with no decision recorded |
| Basis | CCSD 1.1, SADD 1.0, SSP 0.91, SCTM 0.81, the interim Continuous Monitoring Plan, the interim Incident Response Plan, and the POA&M |
| Recorded by the board | [CCB-2027-089](Configuration-Control-Board-Decision-Log) |

---

## Scope

KESTREL may build its cloud, data center, and pipeline, and run integration tests with spare aircraft and the simulator. The test never touches a fielded aircraft, flies a live mission, or releases a product to a partner or the IL6 enclave.

The flows that reach an aircraft or a ground control station, F1, F2, F3, F6, and F34, run only with the spare aircraft and the simulator.

## Connections

| Flow | Purpose |
|---|---|
| F11 | Security telemetry and incident reports to the CSSP |
| F31 | Threat indicators and directives from the CSSP |
| F14 | Performer source code pushes and pulls through the access point |
| F15 | Performer remote desktop sessions through the access point |
| F38 | Program Office approvals through the access point |
| F40 | Service desk tickets and access requests through the access point |
| F44 | Documentation platform sessions through the access point |
| F28 | Government-furnished prior collection admitted for training |

| Excluded flow | Why |
|---|---|
| F7 | No analyst or partner sessions before the ATO |
| F13 | Nothing is received from the IL6 enclave before the ATO |
| F17 | The CSSP's VDI access waits for its host pool to be built. Its own subnet, under condition C1, is in place |

## Data

The test uses the government-furnished prior collection the AO admits over F28, recorded with its provenance, and synthetic data built for testing. No operational mission data enters before the ATO.

## Delegation

The AO added a standing delegation of risk acceptance to this decision on 2028-03-01, on approving the risk appetite statement. The PMO ISSE may accept residual risk on the AO's behalf, up to Very Low for CCSD rows 6, 8, 10, and 13 and up to Low elsewhere. The [Risk Management Program Charter](Risk-Management-Program-Charter), Section 2, sets how it is used, and the ATO decision carries it forward.

## Conditions

| ID | Condition | Owner | Due | POA&M item | Status |
|---|---|---|---|---|---|
| C1 | Give the CSSP's VDI pool its own subnet and firewall rule before its analysts get interactive access | Platform Team | 2028-06-30 | POAM-2028-001 | Closed on 2028-06-30 |
| C2 | Put the rebuild prerequisites in US Gov Arizona and show a spoke can be rebuilt there before the ATO package is submitted | Platform Team | 2029-02-28, moved from 2028-12-31 by the AO on 2028-12-11 | POAM-2028-002 | Open |
| C3 | Name a validated module for every use in the cryptographic inventory before the ATO package is submitted | Security Team | 2029-02-28, moved from 2028-12-31 by the AO on 2028-12-18 | POAM-2028-003 | Open |
| C4 | Close each of the board's open conditions to confirm a design on a live system before that component carries test traffic | Security Team | 2029-06-30 | None | Open |
| C5 | Send the AO the monthly continuous monitoring report, with the POA&M and these conditions, while the authorization stands | Security Team | 2029-06-30 | None | Open |

**Tracking.** The monthly POA&M review checks every condition. An item whose slip would reach its condition's due date goes to the AO before the date, since a lapsed condition ends the authorization. The check fails any open condition past its due date on the demo clock.

**Amendment.** On 2028-12-11 the AO moved condition C2 to 2029-02-28, accepting the steering committee's recommendation GOV-2028-015. POAM-2028-002's failover exercise had slipped to 2029-02-09, after the original date. The AO will grant no further move, and each monthly report shows the item's milestones against the new date until the exercise is done.

On 2028-12-18 the AO moved condition C3 to 2029-02-28 on the same terms, accepting the steering committee's recommendation GOV-2028-018. POAM-2028-003's replacement milestone had slipped to 2029-02-15, after the original date.
