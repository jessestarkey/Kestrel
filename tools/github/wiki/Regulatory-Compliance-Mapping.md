> **Notional system.** KESTREL is fictional. This page stands in for KESTREL's regulatory requirement register in Confluence. The instruments are real. Their requirements are paraphrased with KESTREL's own identifiers, and the gaps are invented.

# KESTREL Regulatory Compliance Mapping

This page lists every obligation that binds KESTREL, breaks each into testable requirements, and maps each requirement to the SADD outcomes, the SCTM controls, or the provider that satisfies it. The [Compliance Program Plan, Section 1](Compliance-Program-Plan#1-regulatory-and-framework-requirement-mapping) sets the method. The AI rows are kept on the [AI Regulatory Mapping](AI-Regulatory-Mapping) page, which is the AI slice of this register.

*Traces to CO-1.1.1, CO-1.1.2, and CO-1.1.3.*

**How it is kept.** The page is generated from [`regulatory.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/regulatory.yaml) and the [AI slice](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/regulatory.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/compliance/check_regulatory.py) in the Validate infrastructure workflow holds every requirement to the SADD, the SCTM, the provider register, and the POA&M. A requirement is met only once every outcome behind it is Done on the board.

**The register.** 13 instruments and 29 general requirements, with 0 owned gap(s). The AI slice adds 26 requirements under 4 instruments. Each requirement's state is read from the project board when the check runs, with `--status`, so this page does not go stale as outcomes are built.

---

## What triggers each instrument

| Holding | Instruments it brings into scope |
|---|---|
| KESTREL is a national security system | CNSSI 1253, CNSSP 15 and CNSA 2.0 |
| KESTREL is a DoD information system authorized under the RMF | DoDI 8510.01, DoDI 8530.01, OMB M-21-31 |
| KESTREL runs a cloud segment at Impact Level 5 | The Cloud Computing SRG, at IL5 |
| KESTREL holds controlled unclassified information | DoDI 5200.48 |
| KESTREL collects and processes intelligence | EO 12333 and DoDM 5240.01 |
| KESTREL holds personal information | EO 12333 and DoDM 5240.01, The Privacy Act and DoDI 5400.11, DoDI 5400.16 |
| KESTREL has people in cyber workforce roles | DoDM 8140.03 |
| The performer holds covered defense information under its contract | DFARS 252.204-7012 |
| KESTREL builds and fields AI models and agents | The DoD AI Cybersecurity Risk Management Tailoring Guide |

## Instruments

| Instrument | Basis | Authority | Reaches |
|---|---|---|---|
| DoDI 8510.01 | Binding | KESTREL is a DoD system, so the RMF for DoD systems governs its authorization | The whole system |
| CNSSI 1253 | Binding | KESTREL is a national security system, so its categorization and baseline follow CNSSI 1253 | Control selection, through the CCSD |
| The Cloud Computing SRG, at IL5 | Binding | The DoD Cloud Computing SRG governs every DoD mission owner's use of commercial cloud | The cloud spokes and hub |
| DoDI 5200.48 | Binding | The DoD CUI program covers every DoD component and system holding CUI | Marking, handling, and release |
| EO 12333 and DoDM 5240.01 | Binding | KESTREL is a DoD intelligence capability, so the procedures for intelligence activities apply | Collection and retention of any U.S. person information |
| The Privacy Act and DoDI 5400.11 | Binding | KESTREL retrieves records about people by personal identifier | User records and imagery of people |
| DoDI 5400.16 | Binding | The DoD PIA guidance applies to every DoD system that collects personal information | The Privacy Impact Assessment |
| DoDI 8530.01 | Binding | Every DoD information system is aligned to a cybersecurity service provider | Its relationship with the CSSP |
| DoDM 8140.03 | Binding | The DoD cyber workforce qualification program covers every person in a coded cyber role | Qualifications for privileged and security roles |
| OMB M-21-31 | Binding | DoD adopted the memorandum's event logging tiers for its systems | Logging and log retention |
| DFARS 252.204-7012 | Contract | The performer's contract carries the clause, which flows down to every subcontractor holding covered defense information | The performer's laptops that hold source code |
| CNSSP 15 and CNSA 2.0 | Binding | National security systems protect information with the algorithms CNSSP 15 approves, on the CNSA 2.0 timeline | Cryptography and every new acquisition |
| The DoD AI Cybersecurity Risk Management Tailoring Guide | Binding | The government AO directs it, and its rows are held in the AI slice | KESTREL's models and agents |

These are tracked here but met outside the SADD:

| Obligation | Owner | Process |
|---|---|---|
| Airworthiness certification | The program's airworthiness and systems-safety authority | The program's airworthiness certification |
| Section 508 accessibility | Program manager | Acceptance testing of each user-facing application release |
| Foreign disclosure | Foreign disclosure officer | The program's disclosure authority |

## Requirements

| Requirement | Instrument | Satisfied by | Controls | Open POA&M item |
|---|---|---|---|---|
| RMF-1: The system is categorized, and its control set is selected and tailored, before it is built | DoDI 8510.01 | `GV-5.4`, `GV-5.5` | RA-2, PL-2 | None |
| RMF-2: The system holds a current authorization decision before it operates, and an interim one before it tests on live data | DoDI 8510.01 | `GV-5.7` | CA-6 | None |
| RMF-3: Controls are assessed by an independent assessor on a schedule the AO approves | DoDI 8510.01 | `CO-2.1`, `CO-2.2` | CA-2, CA-7 | None |
| RMF-4: Weaknesses are tracked in a plan of action and milestones until closed | DoDI 8510.01 | `RK-1.8` | CA-5 | None |
| CNSSI-1: Confidentiality, integrity, and availability are each categorized separately for every information type | CNSSI 1253 | `GV-5.5` | RA-2 | None |
| CNSSI-2: The Privacy Overlay is applied at the tier the categorization sets | CNSSI 1253 | `GV-5.4`, `CO-4.1` | PT-2, PT-3 | None |
| SRG-1: IL5 workloads run on infrastructure separated from non-DoD tenants | The Cloud Computing SRG, at IL5 | `DI-2.1`, inherited from azure | SC-7 | None |
| SRG-2: Every connection between the cloud and the DISN passes through a Boundary Cloud Access Point | The Cloud Computing SRG, at IL5 | `NE-2.13`, inherited from disa | SC-7(5) | None |
| SRG-3: The mission owner's cloud workloads are monitored by its aligned cyber defense service provider | The Cloud Computing SRG, at IL5 | `RS-1.7`, inherited from cssp | SI-4 | None |
| CUI-1: CUI is marked with its category and dissemination controls at creation | DoDI 5200.48 | `DA-1.1` | MP-3 | None |
| CUI-2: CUI is encrypted at rest and in transit with validated cryptography | DoDI 5200.48 | `DA-2.2`, `DA-2.4`, `DA-3.1` | SC-8(1), SC-28(1), SC-13 | None |
| CUI-3: CUI is released outside the program only after a releasability review | DoDI 5200.48 | `DA-1.7`, `NE-2.10` | AC-4, AC-21 | None |
| IO-1: U.S. person information collected incidentally is evaluated and kept no longer than the retention period the procedures allow | EO 12333 and DoDM 5240.01 | `DA-1.9` | SI-12 | None |
| IO-2: Questionable intelligence activity is reported through the intelligence oversight chain | EO 12333 and DoDM 5240.01 | inherited from parent | None | None |
| PRIV-1: Records retrieved by personal identifier are covered by a published system of records notice | The Privacy Act and DoDI 5400.11 | `CO-4.2`, inherited from privacy | PT-5 | None |
| PRIV-2: An individual may see the records held about them and request their correction | The Privacy Act and DoDI 5400.11 | `CO-4.1` | PM-22, SI-18 | None |
| PRIV-3: A named official is accountable for the program's privacy compliance | The Privacy Act and DoDI 5400.11 | `CO-4.1` | PM-19 | None |
| PIA-1: A PIA is completed on DD Form 2930 before personal information is collected, and reassessed on change | DoDI 5400.16 | `CO-4.2` | RA-8 | None |
| CSSP-1: The system is aligned to a certified cybersecurity service provider under a service agreement | DoDI 8530.01 | `RS-1.7`, inherited from cssp | IR-4 | None |
| CSSP-2: Security telemetry is shared with the aligned provider continuously | DoDI 8530.01 | `DE-3.1` | AU-6 | None |
| WF-1: Each person in a privileged or security role holds the qualification its work role requires before acting in it | DoDM 8140.03 | `GV-1.3`, `GV-2.3` | AT-3 | None |
| WF-2: Every cyber workforce position is coded to its work role, and each holder's qualification status is tracked | DoDM 8140.03 | `GV-2.3` | AT-3 | None |
| LOG-1: The logging categories the memorandum names are collected from every system component | OMB M-21-31 | `DE-2.1`, `DE-2.5`, `DE-2.7` | AU-2, AU-12 | None |
| LOG-2: Logs are kept 12 months in active storage and 18 more in cold storage | OMB M-21-31 | `DE-3.2` | AU-11 | None |
| LOG-3: Logs are protected from change and deletion | OMB M-21-31 | `DE-3.3` | AU-9 | None |
| DFARS-1: The performer protects covered defense information to NIST SP 800-171 on its own systems | DFARS 252.204-7012 | `GV-3.2` | SA-9 | None |
| DFARS-2: The performer reports a cyber incident affecting covered defense information to DC3 within 72 hours | DFARS 252.204-7012 | `RS-1.6` | IR-6 | None |
| CNSA-1: Only approved algorithms in validated modules protect KESTREL's information | CNSSP 15 and CNSA 2.0 | `DA-3.1` | SC-13 | None |
| CNSA-2: Each new acquisition supports CNSA 2.0, and an inventory of quantum-vulnerable cryptography is kept for the transition | CNSSP 15 and CNSA 2.0 | `DA-3.2` | SA-4, SC-12 | None |

## Owned gaps

| Gap | Owner | Route to closure | Target |
|---|---|---|---|

## The watch

The PMO ISSE, Jordan Ellery, holds the watch each quarter in the same sitting as the AI regulatory watch. The supply chain lead reports each contract modification as it happens. A sitting checks these sources:

- DoD CIO and DoD component issuances
- CNSS issuances
- OMB memoranda
- DISA's Cloud Computing SRG releases
- The performer's contract file and every modification to it
- The subcontract terms Contract Security Requirements maintains

The inventory and the gap analysis are re-run, as a diff against this register, when:

- An instrument the program is bound by is revised
- A contract modification adds or changes a clause
- KESTREL takes on a holding or a mission the holdings list lacks
- A holding ends, which may take an instrument out of scope

| Sitting | Found | Re-run |
|---|---|---|
| 2028-12-30 | The first sitting set the baseline of 13 instruments and 29 general requirements, alongside the AI slice. No contract modification since award adds a clause, and the subcontract terms flow down only DFARS 252.204-7012. DoDM 8140.03's position coding has no owning outcome yet, so it was entered as a gap owned by the ISSM. | Yes |
| 2029-03-27 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported no contract modification since the last sitting, so no clause changed. None of these is a trigger, so the mapping was not re-run. | No |
| 2029-07-10 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported contract C19's award to Contrast Security, which carries the base and software clause sets, so no new clause reaches KESTREL. The gap workforce-coding closed on 2029-06-27, when GV-2.3 began recording each work role code and qualification date, so WF-2 now names that outcome. | No |
| 2029-10-10 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported contract C17's award to Acalvio, which carries the base and software clause sets, so no new clause reaches KESTREL. None of these is a trigger, so the mapping was not re-run. | No |
| 2030-01-10 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported contract C18's award to AttackIQ on 2029-12-03, which carries the base and software clause sets, so no new clause reaches KESTREL. None of these is a trigger, so the mapping was not re-run. | No |
| 2030-04-10 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported no award and no contract modification since the last sitting, so no clause changed. None of these is a trigger, so the mapping was not re-run. | No |
| 2030-07-10 | No instrument KESTREL is bound by was revised in the quarter, and no new instrument reaches the program. The supply chain lead reported no award and no contract modification since the last sitting, so no clause changed. The AO's deferral of the ATO on 2030-05-31 is a decision under the existing instruments, not a new one, so none of these is a trigger and the mapping was not re-run. | No |
