> **Notional system.** KESTREL is fictional. This page stands in for the Configuration Control Board's decision log in KESTREL's self-hosted Jira. Its decisions are invented to show the record a live board keeps, and its dates follow the demo clock.

# KESTREL Configuration Control Board Decision Log

This log records every change and document the Configuration Control Board approved, rejected, or escalated, with its rationale and the process that brought it. The board's charter is [Section 4 of the Governance Program Charter](Governance-Program-Charter#4-configuration-control-board). The log runs from Phase 1, since the board approves the first guardrails, rule base, and plan sections.

**NIST Control Mapping:** CM-3 (partial), held through GV-1.5.

*Traces to GV-1.5.3.*

**How to read an entry.** Each decision has an ID, the meeting it was made at, the item and where it came from, the decision, and the reason. Conditions are tracked to closure in Jira. An escalation names who it went to. Entries are never edited after the meeting. A correction is a new entry that cites the one it corrects.

---

## Decisions

| ID | Meeting | Item | Source | Decision | Rationale and conditions |
|---|---|---|---|---|---|
| CCB-2027-001 | 2027-01-13 | The landing zone's policy baseline: the IL5 secure configuration and cryptographic baseline initiatives, assigned at the KESTREL management group | DI-3.1.3, through the infrastructure merge request | Approved | The guardrails match the CMP and KMP, and the plan rules and policy checks pass in the Validate infrastructure workflow. Required tags run in Audit for Phase 1. **Condition:** switch the tag effect to Deny at the start of Phase 2, through a new entry. |
| CCB-2027-002 | 2027-02-10 | The RHEL 9 STIG role, with no approved deviations, for the data center and alternate site servers | DI-3.1.2 | Approved | The role applied the STIG to a test host without failures, and its results are filed as evidence. Any future deviation comes back here before it enters the tailoring file. |
| CCB-2027-003 | 2027-02-10 | The CMP's Section 4 additions: the reference architecture, baselines as code, and fail-secure states | DI-3.1.1, DI-3.1.4, and DI-3.1.5 | Approved | The additions describe what the landing zone code builds. The two fleet fail-safe behaviors are accepted as deliberate exceptions. The whole plan still goes through its own review for approval (DI-6.1). |
| CCB-2027-004 | 2027-02-10 | The KMP's Section 1 additions: the module inventory and the enforcement of the algorithm baseline | DA-3.1.1 and DA-3.1.2 | Approved | The inventory's Level 3 check passes, and the enforcement matches the cryptographic baseline initiative. The whole plan still goes through its own review for approval (DA-3.13). |
| CCB-2027-005 | 2027-02-10 | The responsibility matrix in the SSP, and the annual review of roles and responsibilities | GV-1.2.2 and GV-1.2.3 | Recorded | The program manager approved the matrix, as its own row requires. The board records it here so the approval sits with the other governance decisions. The first review is due 2028-02-15. |
| CCB-2027-006 | 2027-03-10 | The Account Management Plan, version 0.6, for approval as version 1.0 | ID-5.1.2 | Approved | Reviewed by the PMO ISSE, the Platform Team's Tier 0 administrators, IT Operations, Fleet Operations, the PSO, and the CSSP. Their comments were resolved in versions 0.2 through 0.6. The plan names the products the Security Implementation Plan selects, so its procedures can be followed as written. Its annual review is first due 2028-03-10. |
| CCB-2027-007 | 2027-03-10 | The directory structure: the OU tree and the matching Entra ID administrative units, with account roles scoped to each | ID-1.3.2 | Approved | Tier 0 is administered only by the Tier 0 identity administrators, and the tests that prove it pass in the Validate infrastructure workflow. IT Operations holds no tenant-wide account administration. |
| CCB-2027-008 | 2027-04-14 | The spoke Key Vault module, and the KMP's Section 2 additions on vault infrastructure and the yearly tier review | DA-3.3.1 and DA-3.3.2 | Approved | The module builds the Premium tier the KMP selected in every spoke, and its tests pass in the Validate infrastructure workflow. The custom key administrator role keeps administration apart from key use, as KMP Section 5 requires. The whole plan still goes through its own review for approval (DA-3.13). The tier review is first due 2028-04-14. |
| CCB-2027-009 | 2027-05-05 | The HSM security world file, the HSM audit forwarding role, and the KMP's Section 3 additions on the security world, attestation, and HSM audit | DA-3.4.1, DA-3.4.2, and DA-3.4.3 | Approved | The world's rules match the KMP, and the check and its tests pass in the Validate infrastructure workflow. The ISSM approved the ceremony runbook on the same date. The ceremony may proceed once its change record is approved. |
| CCB-2027-010 | 2027-06-09 | The private DNS zones, the certificate profiles and AD CS templates with the KMP's Section 4 additions, the public network denial for four more services, and the circuit and routing design | NE-3.4.1, NE-3.4.2, DA-3.7.1, DA-3.7.2, NE-2.1.1, NE-2.1.2, NE-2.1.4, and NE-2.1.5 | Approved | Each change passes its check and tests in the Validate infrastructure workflow. The plan rule now treats an omitted public access setting as public, which closes a gap in the first guardrails. BGP's MD5 authentication is accepted because it only authenticates the peer inside a CNSA tunnel. |
| CCB-2027-011 | 2027-07-14 | The shared rule base, the segment plan, the cloud hub, and the CMP's Section 8 additions | NE-1.1.1 to NE-1.1.3, NE-1.4.1 to NE-1.4.4, and NE-2.4.1 to NE-2.4.7 | Approved | Every allow rule traces to a documented flow, and the rule base, segment plan, and hub pass their checks and tests in the Validate infrastructure workflow. The infrastructure checks move to OpenTofu 1.10.10, since 1.9.1 cannot test the PAN-OS provider. **Condition:** the inherited control check (GV-5.12) confirms the VM-Series offer and SKU in Azure Government before the hub is built. |
| CCB-2027-012 | 2027-07-21 | The condition on CCB-2027-011: the VM-Series offer and SKU in Azure Government | GV-5.12.1 | Recorded | The ISSM confirmed the offer and SKU on 2027-07-14, as the [Provider Authorization Register](Provider-Authorization-Register) records, so the condition is met and the hub may be built. |
| CCB-2027-013 | 2027-07-28 | The DMZ edge, the managed service integration register, seven rules added to the shared rule base, and flow F40 in the system description | NE-2.2.1 to NE-2.2.4 | Approved | The service integration check found nine connections the rule base did not yet allow, for flows F7 to F16 and F38, and the seven new rules allow each one for its documented flow. Users' sessions to the service desk had no documented flow, so F40 now records them. Each change passes its checks and tests in the Validate infrastructure workflow. |
| CCB-2027-014 | 2027-08-11 | The CMP's Section 1 additions: the asset inventory, subscriptions outside the landing zone, and the license register | DI-1.1.1, DI-1.1.2, DI-1.1.3, and DI-1.1.5 | Approved | The inventory's required attributes match the tags the spoke module and Azure Policy require, and every product in the Security Implementation Plan's catalog is accounted for in the license register. The checks and the reconciler's tests pass in the Validate infrastructure workflow. Packer is source-available rather than open source, and its terms are recorded. |

## Escalations

None so far. A change Security Impact Analysis finds significant goes to the SCA and the AO before it is built. A dispute the board cannot settle, or a change needing a risk acceptance above Low, goes to the steering committee.

## Open conditions

| From | Condition | Owner | Due |
|---|---|---|---|
| CCB-2027-001 | Switch the required tags policy from Audit to Deny | Platform Team | 2027-10-01, the start of Phase 2 |
