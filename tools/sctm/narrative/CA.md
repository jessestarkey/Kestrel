# CA: Assessment, Authorization, and Monitoring

## CA-1

The program manager has issued the assessment, authorization, and monitoring policy as part of KESTREL's system security policy, version 1.0. The Continuous Monitoring Plan holds the procedures. The AO approves the Continuous Monitoring Plan, and both are reviewed at least once a year.

## CA-2

The SCA assesses KESTREL's controls under a Security Assessment Plan written from the SCTM, which the AO approved on 2028-12-18 before any fieldwork. Examination and interviews began on 2029-01-02, and testing runs from 2029-04-30 to 2029-05-31. The assessment covers the cloud, the data center, the alternate site, the fleet through spares and the simulator, and each model through its evidence annex. Inherited controls are assessed by reviewing each provider's package. The plan is re-approved each year and revised on retailoring, a reauthorization trigger, or a procedure that reached no determination. After authorization, controls are reassessed on the Continuous Monitoring Plan's calendar.

## CA-2(1)

Assessments are performed by the SCA, who is independent of the teams that build and run KESTREL.

## CA-2(2)

Specialized assessments add depth where it matters: penetration testing each year, AI red teaming of each new use case, and adversary emulation from Phase 4.

## CA-3

Each information exchange with an outside system rests on a signed agreement, stored in Confluence and recorded in eMASS. The CSSP and access point agreements were signed in Phase 1, and each partner nation agreement is signed before that partner's first release. Each is reviewed every year and whenever its connection changes.

## CA-3(6)

Each transfer across the cross domain solution is authorized. Low-to-high baselines need Certification to Field approval before they are staged, and high-to-low products need the IL6 enclave's release review. The interconnection agreements authorize each type of transfer.

## CA-5

POA&M items have lived in eMASS since Phase 1, covering the conditions of the interim authorization to test, assessment findings, missed remediation deadlines, and open STIG findings. Milestones are reviewed each month and reported to the AO each quarter, and an ISSO closes an item only after verifying the fix.

## CA-6

The AO granted an interim authorization to test on 2028-02-04. It covers integration testing with spare aircraft and the simulator, the access point and CSSP connections, and the prior collection, and its five conditions are tracked to closure through the POA&M. The ATO decision is due on 2029-06-30, on the full package the ISSM submits in eMASS. The ISSM and the AO have agreed the reauthorization triggers, each needing reauthorization, notification, or nothing more, and the change intake flags them on every merge request. The ISSM reports authorization status to the AO each quarter, first by 2028-03-31. The ATO decision carries both forward.

## CA-7

KESTREL is monitored continuously under the Continuous Monitoring Plan. Each check has a frequency and an owner, and its results reach the Splunk posture dashboard and eMASS. The checks range from account reconciliation, vulnerability and application findings, and backup health to model drift and re-testing. The ISSM reports to the AO each quarter.

## CA-7(1)

The SCA performs the independent portion of continuous monitoring, reassessing controls on the calendar the Continuous Monitoring Plan sets.

## CA-7(4)

Risk monitoring covers accepted risks as well as open findings. Accepted design risks and risk acceptances carry review dates, and the steering committee reviews the risk register each month.

## CA-8

Independent penetration testers test all of KESTREL each year, and the paths reachable from outside every six months, starting in Phase 2. They also test after a major change. Fleet systems are tested on spares or the simulator, and each finding becomes a POA&M item retested before it closes. The government AO's ATO decision of 2030-08-30 credits PT-2030-01 toward CA-8 in part for 2030, for internal paths TP-01 to TP-08 and flows F29 and F30. The perimeter block from an untrusted origin does not count, so PT-2030-02 completes the 2030 test under condition A9.

## CA-8(1)

The penetration testing provider is independent of the performer, under its own contract and rules of engagement. The ISSM scopes each test, so the people who designed a control do not scope its check. The government AO's ATO decision of 2030-08-30 credits PT-2030-01, run by Tern Point under the SCA's subcontract, toward CA-8(1).

## CA-9

Internal connections between KESTREL's components are documented and reviewed. Managed services connect only inside their spoke's subnets, through the hub's routes and inspection. Each quarter, the Platform Team removes any internal connection that no longer matches a documented flow.
