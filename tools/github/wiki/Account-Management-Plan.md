> **Notional system.** KESTREL is fictional. This page stands in for a governing plan in KESTREL's self-hosted Confluence. Its names, thresholds, and decisions are invented to show a completed Account Management Plan.

# KESTREL Account Management Plan (AMP)

This plan consolidates KESTREL's identity assurance levels, authentication and session rules, credential rotation, account lifecycle, access reviews, privileged access, emergency access, and vendor access into one governing document. It is the procedures half of the access control policy pairing, beneath the system security policy the program manager issues under Security Policy Framework (`GV-1.1`). It carries out the design decisions in the [Identity section of the SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/02-identity.md) and names the products that enforce them. The [Security Implementation Plan](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/02-identity.md) is the record of each product selection, and a substitution there revises this plan.

**NIST Control Mapping:** AC-1 (partial), held through ID-5.1. AMP Compliance Verification (ID-5.2) holds CA-7 (partial) for checking the running configuration against this plan.

---

## Document Control

| Field | Value |
|---|---|
| Program / System Name | KESTREL |
| AMP Version | 2.24.1 |
| Date | 2030-06-11 |
| Prepared By | KESTREL ISSM, with the Platform Team's Tier 0 administrators and IT Operations |
| Approved By | Configuration Control Board, chaired by the chief engineer |
| Source SADD Version | 0.4 |
| Source SIP Version | 0.2 |
| Classification / Handling | Notional, Unclassified |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 0.1 | 2026-11-11 | KESTREL ISSM | Initial draft for Configuration Control Board review |
| 0.2 | 2026-11-12 | KESTREL ISSM | Named the selected products, fixed station revocation timing, named the break-glass custodians, and moved privileged unlocks to Tier 0 |
| 0.3 | 2026-11-12 | KESTREL ISSM | Replaced temporary fallback keys with CAC PIN reset and reissue, and redesigned break-glass around method diversity in the cloud and console-only passwords for the directory and stations, under a tailored exception |
| 0.4 | 2026-11-12 | KESTREL ISSM | Added DSRM and workstation local administrators to the directory break-glass set, a local account per station, direct cloud alerting, automatic session end, AD-owned group membership, and Splunk-computed dormancy, and recorded the exception as CCSD tailoring action 6. Then scoped the seven-day revocation list to a dedicated break-glass CA, kept station sessions open while aircraft fly, and excluded break-glass from dormancy |
| 0.5 | 2026-11-20 | KESTREL ISSM | Added capability composition review, narrowing delegation, and expiring tool approvals for AI agents, under SABER v2.0, and registered the coding agent |
| 0.6 | 2027-03-01 | KESTREL ISSM | Added the directory structure to Section 1, from the identity platform's build |
| 1.0 | 2027-03-10 | KESTREL ISSM | Approved by the Configuration Control Board, decision CCB-2027-006 |
| 1.0.1 | 2027-03-15 | KESTREL ISSM | Editorial: split long sentences, with no change in substance |
| 1.1 | 2027-10-13 | KESTREL ISSM | Aligned Section 2's invalid attempt limits with the STIGs, and recorded the authentication policy as code, approved by the Configuration Control Board, decision CCB-2027-023 |
| 1.2 | 2027-10-14 | KESTREL ISSM | Added cloud workload identities to Section 4, approved by the Configuration Control Board, decision CCB-2027-024 |
| 1.3 | 2027-10-24 | KESTREL ISSM | Recorded privileged access as code in Section 10: the PIM windows and eligibility, the CyberArk safes, and dual control, approved by the Configuration Control Board, decision CCB-2027-027 |
| 1.4 | 2027-10-27 | KESTREL ISSM | Added workload identities' vault grants and Azure roles, and the pipeline runners' scopes, to Section 6's workload review, approved by the Configuration Control Board, decision CCB-2027-028 |
| 1.5 | 2027-11-01 | KESTREL ISSM | Added administrative origin and credential isolation to Section 10, approved by the Configuration Control Board, decision CCB-2027-030 |
| 1.6 | 2027-12-18 | KESTREL ISSM | Added the privileged role catalog to Section 5 and the Appendix, and split the HSM and PKI safes from the cloud's Tier 0 group, approved by the Configuration Control Board, decision CCB-2027-062 |
| 1.7 | 2027-12-28 | KESTREL ISSM | Excluded the logging servers from every other data center administration group in the Appendix catalog, approved by the Configuration Control Board, decision CCB-2027-069 |
| 1.8 | 2028-01-16 | KESTREL ISSM | Recorded the entitlement catalog and the Access Request workflow, with Entra access packages for the VDI host pools |
| 1.9 | 2028-01-17 | KESTREL ISSM | Added identity threat detection and risk-based sign-in to Section 7, and the SCuBA tenant hardening baseline to Section 2 |
| 2.0 | 2028-01-21 | KESTREL ISSM | Built the break-glass accounts from a register in Section 11 and recorded tailoring action 6 as approved. Replaced the alternate site's direct Azure Monitor alerting, which needs Azure Arc, with Splunk and a call to the Security Team |
| 2.1 | 2028-01-29 | KESTREL ISSM | Built the certificate trust store and certificate sign-in method from a register in Section 2, and added sponsored vendor accounts and their monthly review to Section 1 |
| 2.2 | 2028-01-30 | KESTREL ISSM | Named the non-person entity inventory in Section 4, for SABER v2.0's change to ID-3.2.1 |
| 2.3 | 2028-02-02 | KESTREL ISSM | Rewrote Section 3's Key Vault rows by secret class, since Key Vault rotation policies cover keys only, and added the secrets register, the secret rotator, owner replacement, and expiry alerts |
| 2.4 | 2028-03-01 | KESTREL ISSM | Moved the Veeam accounts to two Tier 0 safes under the new KESTREL Tier 0 Backup Operators group, and added Veeam's roles to the Appendix (RC-2.1.1) |
| 2.5 | 2028-03-27 | KESTREL ISSM | Built single sign-on from a register in Section 8, with AD FS for the data center and a hardened protocol profile. Rewrote Section 12 around per-case vendor approval levels, the vendor support safes, monitoring, and automatic end of engagement. Added the KESTREL Vendor Support Engineers group to the Appendix (ID-2.3, ID-4.7) |
| 2.6 | 2028-05-12 | KESTREL ISSM | Added card binding, revocation times, and degraded revocation checking to Section 2, and Tier 0 rotation to Section 3. Added the non-privileged baseline, the role catalog, service accounts, and unauthenticated actions to Sections 4 and 5. Set sign-in frequency, token, idle, and device lock limits in Section 7, named Gitleaks in Section 9, and added Tier 0 infrastructure hardening to Section 10 and application consent to Section 12. Corrected the cached revocation rule in Section 2 and the device-bound token claim in Section 7 |
| 2.7 | 2028-06-03 | KESTREL ISSM | Added each population's identity assurance level, sponsorship and verification, binding to the DoD ID number, provisioning on enrollment, and the notice of proofing to Section 1, with a sixth re-proofing trigger. Added the personnel feeds and departures on termination to Section 4, and rewrote the status marking convention as attributes |
| 2.8 | 2028-06-30 | KESTREL ISSM | Named the rules of behavior gate in Section 1, and added the enforcing control and the program office to Section 7's access decisions, with device posture from outside parties |
| 2.9 | 2028-07-18 | KESTREL ISSM | Added OT authentication to Section 2 and permissions management to Section 5, and rewrote the developer secrets workflow in Section 9 |
| 2.10 | 2028-08-05 | KESTREL ISSM | Added OT device credentials and the aircraft station certificate profile to Section 3, and the custom privileged roles to Section 5 |
| 2.11 | 2028-08-24 | KESTREL ISSM | Added exposed secret handling to Section 3, and the training platform access review to Section 6 |
| 2.12 | 2028-09-11 | KESTREL ISSM | Added physical access convergence to Section 4, tiering violation alerts to Section 10, and the backup approval role to the role catalog |
| 2.13 | 2028-10-18 | KESTREL ISSM | Corrected Sections 2, 6, and 10 to match the configuration, closing AMPV-2028-001 to 004, and rewrote the compliance verification cross-reference |
| 2.14 | 2028-11-06 | KESTREL ISSM | Added service authentication to Section 2, and the Defender XDR responder roles to the role catalog |
| 2.15 | 2028-11-24 | KESTREL ISSM | Added the access review scope, reviewers, setup, evaluations, outcome actions, and reminders to Section 6, and session risk, continuous access evaluation, token binding, and concurrent sessions to Section 7 |
| 2.16 | 2028-11-24 | KESTREL ISSM | Removed the expired IdenTrust ECA Component S23 authority from the Appendix's approved external certificate authorities |
| 2.17 | 2028-12-31 | KESTREL ISSM | Added dormant, orphaned, and duplicate account handling to Section 4, and identity threat monitoring to Section 7 |
| 2.18 | 2029-02-17 | KESTREL ISSM | Added partner identity provider federation to Section 2, and the equipment credential gateway and window rotation to Section 3 |
| 2.19 | 2029-02-17 | KESTREL ISSM | Added the WidePoint ORC ECA 9 issuing authority to the Appendix's approved external certificate authorities, as ECA 8's successor |
| 2.20 | 2029-04-05 | KESTREL ISSM | Added physical access removal and reconciliation to Section 4, and the badge correlation rules to Section 7 |
| 2.21 | 2029-05-22 | KESTREL ISSM | Added AI agent registration and the non-person entity inventory to Section 4, agent session suspension to Section 7, and OT maintenance windows to Section 10 |
| 2.22 | 2029-06-22 | KESTREL ISSM | Added SaaS discovery and posture management to Section 12 |
| 2.23 | 2029-09-24 | KESTREL ISSM | Added the identity posture score to Section 7 |
| 2.24 | 2029-12-28 | KESTREL ISSM | Updated Section 2's card binding and the appendix's certificate authorities for the trust anchor rollover |
| 2.24.1 | 2030-06-11 | KESTREL ISSM | Correction under CCB-2027-204. The board approved version 2.24 of 2029-12-28 after the fact, with no change to the text |

---

## Purpose and Scope

This AMP governs every identity inside KESTREL's authorization boundary, namely the people who use and run it, its workloads and service accounts, its AI agents, and its aircraft, stations, and launch equipment. It covers the IL5 cloud, the mission data center, the alternate site, and the UAS fleet. It does not govern the performer's laptops or the parent organization's devices, which their owners manage, though it sets the conditions those devices must meet to connect.

---

## 1. Identity Proofing and Population Management

*Traces to ID-1.1.1 to ID-1.1.7, ID-1.2.4, ID-1.2.5, and ID-1.2.6.*

Each population's Identity Assurance Level follows from what a proofing failure in that population would cost, as NIST SP 800-63-3's digital identity risk assessment directs. [`enrollment.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) holds the table below with the rest of this section, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_enrollment.py) holds the two together. The authenticator assurance level is set separately, in the Appendix's Assurance-Level-to-Resource-Sensitivity Mapping.

| Population | Identity Assurance Level | How proofing is met | Why this level |
|---|---|---|---|
| Government and performer staff, including analysts, developers, data scientists, IT Operations, the Security Team, and the Program Office | IAL3 | Bound to the in-person proofing behind each person's CAC | Every role reads CUI, and most can change what KESTREL fields |
| UAS operators and Tier 0 and Tier 1 administrators | IAL3, plus sponsor approval for the role | CAC binding, and the PSO confirms the investigation the role requires | They can command aircraft or change the boundary |
| CSSP analysts and penetration testers | IAL3 | CAC binding, with sponsorship tied to the service agreement or the engagement | They reach KESTREL from outside its parent organization |
| Coalition partner users | IAL2 | Partner PKI or External Certificate Authority credential, with a named KESTREL sponsor | They see only products released to their own nation |
| Vendor support engineers | IAL2 | External Certificate Authority credential, sponsored per support case | Their access is bound to one case and one maintenance window |

**Sponsorship and verification.** KESTREL proofs no one itself, and never remotely. A DoD ID card office proofs each CAC holder in person through RAPIDS, against the person's DEERS record, before issuing the card. The nomination KESTREL requires is the card's sponsorship. Government staff are sponsored by their own component, and performers by the program office's Trusted Agents in DMDC's Trusted Associate Sponsorship System. CSSP analysts and penetration testers are sponsored by their own organization under the service agreement or the engagement. KESTREL then verifies four pieces of evidence: the card's certificate, the DoD ID number it carries, the person's active record in their own organization's personnel extract, and an Account Enrollment request their team lead approves.

**Binding to the authoritative source.** Every CAC holder's account carries their DoD ID number in `employeeID`, written from their organization's personnel record, and Entra Connect Sync carries it to Entra ID. That number is the single anchor every credential and entitlement derives from. The `bind-cac.yml` playbook refuses a card whose principal name carries a different number, since a different number is a different identity record. CSSP analysts and penetration testers have no personnel feed, so their accounts are staged from the enrollment request with the values their agreement's roster gives.

**Provisioning on enrollment.** The daily personnel sync stages each new person's account disabled, in their team's Users OU, marked and anchored but holding no group. Once the team lead approves the enrollment request, one Ansible Automation Platform workflow binds the card and then runs [`enroll-person.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-person.yml). That playbook enables the account only if its card is bound and it still holds no group. The request must also carry the person's ISSO-validated signature of the current rules of behavior, under [`prerequisites.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.yaml) and Governance Program Charter Section 7. The new identity may then sign in and reach the training and rules of behavior pages, and every role comes later through Section 5.

**Notice of proofing.** Every KESTREL proofing is in person, so the program sends a notice of proofing to the address of record rather than a registration code. For CAC holders, the address is the organizational email address in the person's personnel record or sponsor agreement. The enrollment playbook opens a task, and the Program Office sends the notice from the parent organization's enterprise email, a channel separate from the enrollment. The sponsor sends a vendor's notice to the support contact in its support agreement, and from Phase 3 a partner's goes to the point of contact in its nation's memorandum of agreement. If the government AO ever approves remote proofing, a registration code would replace the notice and remain valid for 72 hours.

An identity is re-proofed when any of the following occurs:

- The person moves into an operator role or a Tier 0 or Tier 1 role.
- The person's CAC, partner credential, or ECA credential is reissued, rather than renewed on the same identity record.
- The person returns after more than 12 months without a KESTREL account.
- A partner nation's agreement is renewed, which re-proofs every user from that nation.
- The person's name or citizenship record changes.
- The person's affiliation or personnel category changes.

A trigger the personnel sync detects disables the account and flags it in `extensionAttribute5` until the person is bound again through the same enrollment workflow. A role change or an agreement renewal is caught by its own request and re-proofs the person before the change takes effect.

**External users.** Every partner and vendor account has a named KESTREL sponsor, and [`external-trust.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) records each population's terms. A vendor engineer's account is created only when Fleet Operations' operations lead approves the vendor's request for one support case. The account names the sponsor as its manager, expires with the case after at most 30 days, and is bound to the one ECA certificate the vendor presented. It may hold only the vendor VDI pool and that case's CyberArk session. Each month the sponsor re-attests every vendor account, and access no one re-attests is removed. Partner users follow the same terms from Phase 3, under each nation's memorandum of agreement.

*Traces to ID-1.3.1 and ID-1.3.2.*

**Directory structure.** Active Directory in the mission data center is the system of record for every identity, with a warm standby at the alternate site. Entra Connect Sync copies it into Entra ID, which handles federation and access policy for cloud sign-in. KESTREL was built new, so there were no older identity stores to consolidate.

The directory is divided so that no administrator reaches further than their job requires:

- **Tier 0** sits in its own OU directly under the KESTREL OU, holding the Tier 0 administrators, the directory break-glass account, the privileged access workstations, and the Tier 0 servers. Its Entra ID administrative unit hides its membership and is administered only by the Tier 0 identity administrators.
- **Each team** has its own OU, with child OUs for its users, role groups, and service accounts, mirrored in Entra ID as its own administrative unit. IT Operations administers these accounts through roles scoped to each unit, so it never holds tenant-wide account administration.
- **Outside parties** sit apart again, with coalition partners in one OU and vendors, the CSSP, and penetration testers in another.
- **Departed accounts** move to a Disabled OU for the retention period before removal.

The structure is held as code. The OU tree is the [`ad_structure`](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/ad_structure) Ansible role, and the administrative units and scoped roles are the [`identity/entra`](https://github.com/jessestarkey/Kestrel/tree/main/infra/identity/entra) OpenTofu root. The Validate infrastructure workflow tests both, including that only the Tier 0 administrators can manage Tier 0.

---

## 2. Authentication Policy

*Traces to ID-1.2.1, ID-1.2.2, ID-1.4.2, ID-2.1.1, ID-2.1.4, ID-2.1.5, ID-2.1.6, ID-2.1.8, ID-2.2.1 to ID-2.2.4, and ID-3.4.1 to ID-3.4.3.*

**Primary authenticators.** Every person authenticates with a hardware certificate, namely the CAC for DoD staff, performers, the CSSP, and penetration testers, and a partner PKI or ECA certificate for partners and vendors. Cloud sign-in uses Microsoft Entra certificate-based authentication, and data center sign-in uses Active Directory smart card logon. No user role has a password path. SMS, voice, email, and Microsoft Authenticator are disabled in the tenant, so no weaker method can stand in for the certificate. FIPS 140-3 validated hardware keys, namely YubiKey 5 FIPS Series keys, are used only for the cloud break-glass accounts under Section 11.

**Trusted certificate authorities.** Entra ID accepts a certificate only from an authority in its trust store, which [`external-trust.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) lists with each authority's CRL and the group allowed to use it. DoD PKI authorities serve every user, ECA authorities serve only vendors, and the break-glass CA serves only the break-glass accounts. Entra ID checks each certificate against its authority's CRL and refuses an authority without one. The offline break-glass CA is the one exemption, because a recovery may have lost the server that publishes its CRL. A CAC finds its account by the principal name in the certificate, and an ECA certificate by its subject key identifier. Each vendor certificate therefore signs in one account only.

**Partner identity providers.** *Traces to ID-1.2.3.* A partner nation whose memorandum of agreement names its own identity provider, rather than its PKI, federates it with Entra ID for guest users over SAML. The [external trust register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) pins each provider's issuer, sign-in address, metadata address, and signing certificate, all inside the nation's own domains. KESTREL reads only two claims, a persistent NameID and the email address. Every other claim is dropped, roles and groups included, so a partner cannot grant access by asserting a role. Roles come only from the access package the user's KESTREL sponsor approves, and the affiliation and nation come from the sponsor record and the agreement. Entra ID renews the signing certificate from the metadata address 30 days before it expires, and a check fails 60 days before expiry, so IT Operations and the nation's KESTREL sponsor confirm the renewal first. A federation is created only after its agreement is signed, by an [IT Operations script](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/federation_request.py) that refuses an unsigned one. Partner Nation B's provider is staged on these terms. Its agreement requires the provider to sign users in with the nation's PKI card, which Entra ID cannot itself confirm from the assertion.

**Step-up.** A fresh certificate authentication is required for four actions. Two are activating any Tier 0 or Tier 1 role and approving a release to a partner nation. The others are approving an AI agent's action that affects a flight and approving a change in the Configuration Control Board's queue.

**When a CAC fails.** A locked CAC is unlocked at a CAC PIN reset workstation at the data center or an operating site. The workstation is run by IT Operations staff appointed as CAC PIN reset trusted agents, who verify the person in person first. A lost or broken CAC is reissued by a DoD ID card office, and the user has no KESTREL access until it is. KESTREL issues no alternate credential, so an operator without a working CAC hands the station to another operator.

**Card binding.** KESTREL issues no person credential. The program office's Trusted Agents sponsor each performer's CAC in DMDC's Trusted Associate Sponsorship System, and a DoD ID card office issues it. IT Operations then reads the card's identity certificate and binds it to the person's account with the [`bind-cac.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/bind-cac.yml) playbook. The playbook refuses a certificate that does not chain to DOD ID CA-74 or CA-75, assert a DoD Medium Hardware policy, and pass its revocation check. It writes the card's issuer and serial number, the strong mapping the domain controllers require, and its principal name, on which Entra ID binds. An account holds one current card, so a reissued card replaces the binding of the card before it. Only DoD's identity authorities sit in the directory's NTAuth store, so no program PKI certificate can log on to the domain. [`credentials.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/credentials.yaml) holds these rules and records what waits on DoD PKI and DMDC.

**Revocation and renewal.** KESTREL cannot revoke a DoD certificate, so it stops trusting the card itself. The [`revoke-cac-binding.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/revoke-cac-binding.yml) playbook removes the binding and ends the account's Entra ID sessions and refresh tokens. It runs within one hour of a reported loss or a suspected compromise, and within 24 hours of a departure. The program office then asks DoD to revoke the card the same day. A card's expiry is DoD's to manage, and a renewed card is bound again before the old binding is removed.

**Degraded revocation checking.** Entra ID checks each DoD PKI and ECA authority's CRL at cloud sign-in, and refuses an authority without one. The domain controllers check DoD's OCSP responders, then its CRLs, through the revocation flow to crl.disa.mil and ocsp.disa.mil, and fail a logon whose status they cannot learn. Active Directory Certificate Services publishes revocation status for the program PKI. If a revocation service cannot be reached, each relying party uses its cached response or list until that data's own next update, and then denies. DoD sets those update periods for its own lists, while the program PKI's are set in the KMP. An outage longer than the cached data lasts falls to break-glass under Section 11. Ground control stations validate against a locally cached revocation list refreshed daily and before each flight, so a revoked credential stops working within 24 hours and revocation outages never block an operator in flight. A failure of DoD's own issuing infrastructure stops new performers from being onboarded, while existing cards keep working.

**OT and legacy systems.** Ground control stations authenticate operators with a local smart card check, because the enterprise sign-in flow cannot be relied on during flight. CCSD tailoring action 2 governs only their lock behavior in flight, so the CAC remains the authenticator. Some fleet equipment cannot take a phishing-resistant authenticator at all. That covers the launch and recovery equipment's maintenance interface, the aircraft's maintenance port, and the datalink key loader. It also covers the local accounts on the ground segment's network devices and site services, and the legacy payload processing workstation. For each of these, [`ot-authentication.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-authentication.yaml) records why, and names at least two compensating controls, one of them monitored. The controls come from five kinds:

- **Gateway.** The person signs in with a CAC to the site's maintenance console, or a vendor to the vendor VDI pool and its brokered session under Section 12, and reaches the equipment only from there.
- **Network.** The equipment's sign-in interface accepts only the site's maintenance console and CyberArk's session hosts, under the zone-and-conduit rules of IT/OT Zone and Conduit Segmentation.
- **Vaulted.** Every shared or local password sits in CyberArk's KESTREL-GroundSegment safe. Each checkout is exclusive, one-time, and given with a reason, the CPM changes the password at check-in, and Fleet Operations' operations lead approves it against the maintenance window's change record.
- **Monitored.** Splunk raises every checkout for the Security Team's weekly review, and a checkout without a reason at once.
- **Physical.** Key loading and the aircraft's maintenance port need presence inside the operating site's controlled area, with two-person integrity for keys under the KMP.

A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_authentication.py) holds the file to the system description's OT components, the safe, and the detections. Fleet Operations reviews an entry whenever a maintenance window changes the equipment or its manufacturer adds a stronger sign-in.

**Invalid attempts.**

| Population | Limit | Counted over | Result |
|---|---|---|---|
| Server, workstation, and domain logons | 3 failed logons | 15 minutes | Locked as the STIGs set it: for 15 minutes on Windows, and on RHEL 9 until an administrator releases it |
| Privileged role activation | 3 failed attempts | 15 minutes | Locked until a Tier 0 administrator unlocks it after verifying the person |

The CAC itself locks after three incorrect PINs and is unlocked at a CAC PIN reset workstation, as above. Cloud sign-in has no password to guess, so the PIN lock on each person's card is the limit there, partners' cards included. Every sign-in screen masks the PIN, and every failure message says only that sign-in failed, never which factor was wrong.

**The policy as code.** This section's authenticators, assurance levels, and limits are held in [`authentication.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml). The Entra root builds a hardware certificate strength for each population from it, restricted to the certificate policy OIDs its PKI asserts. Each strength is required by a Conditional Access policy, together with acceptance of the DoD notice and consent banner, and legacy authentication is blocked. The break-glass accounts are excluded from every policy. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py) confirms the file still matches this section, including the table above.


**Service authentication.** Every KESTREL service presents a certificate and accepts nothing in plaintext, and two of KESTREL's own workloads talk only by mutual TLS. The `service_authentication` section of the [non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) names, for each class of service, the certificate it presents, how it authenticates callers, and the anchors it trusts. Its rules are as follows:

- **Inside the clusters.** Every workload namespace requires STRICT mutual TLS with a mesh certificate, issued under the program root, so the feedback endpoints that accept IL6 products authenticate their callers the same way.
- **In the data center and across the circuits.** Services present Keyfactor-issued program PKI certificates, and the forwarders and indexers require each other's certificates.
- **Trust.** Internal services trust the program root alone. The partner API will also trust the partner and ECA issuers on the trust list above, scoped to partner systems, when partners join in Phase 3.
- **Provider services.** Azure services authenticate KESTREL's callers by workload identity under Section 4's non-person rules, never by a stored secret.
- **The edge.** User-facing services present DoD PKI server certificates that browsers and partner systems already trust.

Two connections fall short of mutual TLS, and the rules record why and what stands in. The edge gateway re-encrypts to each spoke's internal ingress gateway without a client certificate, and network devices send syslog over TLS without one. A check fails if a namespace relaxes mutual TLS, an API authenticates by a method no class allows, or an exception loses its reason.

**Tenant hardening.** The Entra ID tenant is held to CISA's SCuBA secure configuration baseline for Microsoft Entra ID. [`tenant-baseline.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tenant-baseline.yaml) records how KESTREL meets each of its policies, why a policy does not apply, or which outcome will meet it. The Entra root builds the settings: phone and mailbox sign-in methods are disabled, only administrators register applications, and guests see only their own directory objects. ScubaGear reads the live tenant each quarter, and any difference from the file is a finding.

---

## 3. Credential and Secret Rotation

*Traces to ID-1.5.4, ID-3.5.1, ID-3.5.2, ID-3.6.2, ID-3.7.1, ID-3.7.2, ID-3.7.4, and ID-3.7.5.*

| Credential | Cadence | Also rotated |
|---|---|---|
| The Active Directory krbtgt account key | Every 180 days, twice in succession | At once after any suspected Tier 0 compromise |
| Local administrator passwords on servers and workstations | Every 30 days, by Windows LAPS | Within eight hours after every use |
| Service accounts of the directory, Entra Connect Sync, and the certificate authorities | Every 30 days as group Managed Service Accounts, or every 90 days through CyberArk where that account type is not possible | After any change in who administers them |
| Application database credentials in Key Vault | Every 30 days in production and 90 in dev/test, by the secret rotator | At once on suspected exposure |
| Tokens, keys, and licenses another system issues, held in Key Vault | Before the issuer's expiry, at most every 90 days for a token and yearly for a key or license, by the secret's owner | At once on suspected exposure |
| OpenTofu state passphrases, database server administrator passwords, and Dependency-Track's keyset | Yearly, by a Tier 0 administrator | At once on suspected exposure |

**Tier 0 rotation.** The [`rotate-krbtgt.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/rotate-krbtgt.yml) playbook resets the krbtgt key twice, at least ten hours apart, because the account keeps its previous key until a second reset. Each reset waits until every domain controller replicates, and the second waits until each holds the first. Windows LAPS gives each Windows host's built-in Administrator a unique 20-character password, encrypted in Active Directory and readable only by that tier's administrators. LAPS does not run on the domain controllers, whose restore mode passwords stay sealed under Section 11. The Entra Connect AD DS connector account cannot be a group Managed Service Account, so it sits in CyberArk's KESTREL-Directory safe, and Entra Connect authenticates to Entra ID with its own application certificate. [`tier0.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml) holds each cadence, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_tier0.py) holds this table to it.

**Vaulted secrets.** The secrets register, `infra/identity/secrets.yaml`, lists every secret a Key Vault holds, with its owner, its class, how it is rotated, and its longest life. Each spoke's vault holds only that spoke's secrets, and the Tier 0 roots' state passphrases are held in CyberArk's KESTREL-Tier0State safe. Every Key Vault secret carries an expiry date no later than its cadence allows. Key Vault rotation policies cover keys only, so secrets are rotated by KESTREL's own tooling or by their owners.

- **The secret rotator.** A daily job in Platform Prod's cluster rotates the application database credentials. Each application has two database roles, and the rotator changes the password of the one not in use once fewer than 7 days remain. It then writes that role's name and password to the vault and restarts the application, so the old role keeps working until the new pods are up. A Tier 0 administrator creates each pair of roles once per server, and adds the rotator to the server as an Entra principal that may change only those two roles' passwords.
- **Owner replacement.** A token, key, license, or certificate another system issues cannot be rotated on KESTREL's schedule. Its owner replaces it at the issuer and writes the new value with a new expiry date.
- **Yearly replacement.** A Tier 0 administrator replaces each state passphrase through OpenTofu's fallback key, so the state is re-encrypted without losing access. The same administrator replaces the database server administrator passwords, which nobody signs in with, and Dependency-Track's keyset together with the re-encryption of its stored secrets.
- **Expiry alerts.** A daily job on the key import host compares each vault's secret names and dates against the register, without reading any value. Splunk alerts a secret's owner 30 days before it expires. It raises a high finding for a secret that has expired, has no expiry date, outlives its cadence, was missed by the rotator, or is in the vault but not the register.

**Exposed secrets.** A secret can leak anywhere text is kept, so the [secret exposure register](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/surfaces.yaml) lists every such place and what scans it. None of the scanners needs an agent on the thing it scans:

- **Repositories and configuration.** Repositories are scanned at the four points of ASP Section 3. The daily CI variable audit fails on any masked, hidden, or credential-named variable.
- **Machines and storage.** Defender for Cloud CSPM reads each virtual machine's disk from a snapshot for plaintext secrets. Its sensitive data discovery samples storage accounts for credentials.
- **Logs, tickets, and pages.** A daily sweep reads every CI/CD job log, service desk ticket, and Confluence page changed in the last 26 hours with KESTREL's Gitleaks rules. Its report names each finding's rule, place, and line, and never the value.
- **Container images.** Trivy's secret scanner reads every layer of each release image before signing, and a finding fails the scan. The image is never signed, so it never reaches Certification to Field.

KESTREL runs no chat tool inside the boundary, so there is no chat surface to scan. Every finding raises a high alert in Splunk to the on-call analyst and is treated as a disclosure. The secret's owner rotates it first and removes it second, and the Security Team closes the finding once the old value no longer works. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_secret_surfaces.py) holds the register to the templates, the detections, and Defender's settings.

**OT and legacy devices.** The [OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) records how each class of fleet device proves what it is, and what replaced its vendor-default credentials. Every default is replaced with a credential unique to the device and vaulted in the ground segment safe, or else removed or disabled, before the device joins any network. Aircraft and ground control stations hold a certificate from the aircraft and station profile, under a constrained lifecycle. Each certificate is valid for two years, enrolled with the manufacturer's tool during a maintenance window, and renewed in the first window falling 90 days before expiry. That lead spans three monthly windows, so one missed window does not let a certificate lapse. Launch and recovery equipment, the ground segment's switches and firewall, and the site services hold no certificate, so they are identified by network signals. These are the registered hardware address, a switch port bound to it, the Guardian sensor's learned profile, and the zone the zone model assigns. A Splunk detection raises any device the register does not hold, and any registered device seen outside its zone. Datalink terminals prove themselves with the datalink keys, rotated as the KMP sets.

**Gateway for equipment that cannot authenticate.** *Traces to ID-3.7.3.* Launch and recovery controllers hold no credential of their own, so each is reachable only through its site's operational ground control station. The station proves itself with its program PKI certificate at every admission, and the ground segment firewall admits sessions into the launch zone only from the stations zone over conduit C2. For maintenance, the station's maintenance function presents the controller's vaulted password, which a maintainer checks out for one window after signing in with a CAC. A check fails if any other conduit rule reaches the launch zone.

**Rotation in maintenance windows.** *Traces to ID-3.7.5.* Fleet credentials rotate only inside Fleet Operations' weekly maintenance window, because a live change can interrupt a flight. CyberArk's CPM changes every vaulted ground segment password under the KESTREL-GroundSegment-Window platform, every 90 days and after every checkout. The platform allows changes only on Tuesdays from 02:00 to 06:00 UTC, the window the zone model defines, so no password is older than 97 days. Controller maintenance passwords, which the station gateway presents, rotate the same way. Constrained certificates renew by their 90-day lead above, and datalink keys follow the KMP. The [OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) holds the schedule, and a check holds the platform to the window.

---

## 4. Account Lifecycle

*Traces to ID-1.8.1 to ID-1.8.5, ID-1.10.1, ID-1.10.2, ID-1.10.4, ID-3.2.1, ID-3.3.1, and ID-2.4.1.*

**Dormancy.** An account with no sign-in for 35 days is disabled, and one dormant for 90 days is removed. Splunk computes dormancy daily from Active Directory and Entra ID sign-ins, including sign-ins at the stations, and an Ansible Automation Platform job disables or removes the account in Active Directory, which synchronizes to Entra ID. Break-glass accounts are excluded, since they sign in only at their quarterly tests. Privileged role eligibility lapses after 35 days without an activation.

The Account last sign-in report in Splunk keeps each account's latest sign-in at a domain controller or in Entra ID, merged each day into one record. Station sign-ins join that record when the ground segment's logs reach Splunk in Phase 3. At 07:00 daily, an hour after the personnel sync, [`account-hygiene.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/account-hygiene.yml) reads the record and every account in the KESTREL OU. [`account_hygiene.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/account_hygiene.py) decides, and the job stamps each account it disables or removes with the date and the reason. An account created recently counts from its creation date. A record more than 36 hours old would make every account look dormant, so the job stops and opens an issue instead. It also stops when it would disable more accounts than the personnel sync's guard allows. A Tier 0 account is never changed by the job, which opens a task for the Tier 0 administrators instead.

**Orphaned accounts.** An enabled account in a team OU that carries no DoD ID number, or one no source's latest full extract holds, has no owner and is disabled on the next run. The same holds for an account in a Service Accounts OU that the non-person entity inventory does not hold. This catches what deprovisioning on a recorded departure missed, whatever the account's recent activity.

**Duplicate identities.** The same daily run raises accounts that may belong to one person. The first rule finds two enabled accounts carrying one DoD ID number in the same tier. The others find a cloud-only Entra ID member whose email matches a synchronized account, and an unanchored account whose name and email match an anchored one. A person may hold one standard account and one administrative account for each tier they administer, so those never match. The job changes nothing for a candidate. It opens a reconciliation issue, and IT Operations decides whether the accounts are merged, the duplicate disabled, or the accounts distinct. The ISSM decides any candidate that holds a privileged account. Each decision is recorded in [`hygiene.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/hygiene.yaml), and IT Operations reviews every open candidate each quarter.

**Posture.** The Identity and Access Posture dashboard in Splunk shows dormant accounts against these thresholds, and the accounts the job disabled or removed and why. It also shows the accounts gaining the most groups, access review completion against each Section 6 campaign, and duplicate candidates by decision. The PMO ISSE and the program office read it before each steering committee meeting. It reports and remediates nothing.

**Authoritative sources.** The parent organization's personnel system is the authoritative source for government staff, and the performer's for performer staff. Each sends a signed full extract every day and a termination event within four hours of recording a separation, as each organization's delivery record sets. Every row carries the person's DoD ID number, name, team, affiliation, personnel category, citizenship, organizational email address, state, and separation date. Ansible Automation Platform runs [`sync-personnel.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/sync-personnel.yml) at 06:00 daily and on each event, and [`personnel_sync.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/personnel_sync.py) decides what changes. It stages new people, writes changed names, teams, email addresses, and marks, and disables any account whose change is a re-proofing trigger under Section 1. Active Directory is the system of record, so Entra Connect Sync carries every change to Entra ID.

A row that breaks the agreed format is never acted on, and it opens a service desk issue for IT Operations. A person missing from their organization's full extract is treated as departed, so access never outlives its record. Even so, a truncated file looks the same as a mass departure. A run that would disable more than 10 percent of a source's enabled accounts, or more than five, therefore holds those absences and opens an issue instead, while explicit separations still go ahead.

**Departures.** A departure disables every account carrying the person's DoD ID number within 24 hours, across every segment. The sync removes the card binding by the rule of `revoke-cac-binding.yml`, removes every group but Domain Users, and moves the account to the Disabled OU stamped with the date and reason. It then revokes the person's Entra ID sessions and removes their access package assignments. A Tier 0 account is disabled by the Tier 0 administrators, from a task the sync opens, within the same 24 hours. Ground control stations enforce the departure at their daily revocation refresh and before each flight. CSSP analysts and penetration testers leave with their agreement or engagement, and partner accounts end with their sponsor's agreement.

**Cloud workloads.** Every cloud workload uses the platform's own identity and holds no secret. Pods on AKS use AKS workload identity, with a managed identity federated to one cluster for one namespace's service account. Azure ML compute, Container Instances groups, and virtual machines use an attached managed identity. Each is registered in [`workloads.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml) with its owning team before the spoke root builds it, and it gets no role until the outcome that needs one grants it.

**Service accounts.** A service account is created only for a data center or alternate site service that has no native identity. It starts as a Service Account Request in the KESTREL Service Desk, naming its owner, purpose, scope, sites, and kind, and the Platform Team lead and an ISSO both approve it. The account then joins the non-person entity inventory, and an Ansible role builds it in its owner's Service Accounts OU from that entry. Each account takes the strongest credential its service supports, in this order:

- **Group Managed Service Account.** The domain controllers change its password every 30 days, and only the hosts in its retrievers group may read it, so no person or file holds it. The AD FS farm runs this way.
- **Certificate.** A one-year program PKI certificate under the service account profile, mapped to the account through its security identifier and renewed by Keyfactor. The automation account that builds the CyberArk safes signs in to the PVWA this way.
- **Password.** Only where neither works, and the inventory records why. The password sits in a CyberArk safe of the account's own tier, the CPM changes it, and the service obtains it at run time. A Windows service receives it through a CPM usage, and automation retrieves it through the Central Credential Provider for each run. A password a device stores, such as an LDAP bind, changes in the same change as the apply that pushes it.

No code or configuration holds a service account's password. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_accounts.py) fails any account a file names that the inventory does not hold, and any password written into an inventory or role default. Every non-gMSA account joins a group the Windows baseline denies interactive, remote desktop, and batch sign-in.

**AI agents.** *Traces to ID-3.3.1 to ID-3.3.7 and ID-3.3.9.* Once the AI/ML Governance Review Board approves its use case, an AI agent is registered as its own non-person identity, never a person or shared account. The [agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml) holds each registration, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_agents.py) holds it to the use case inventory, this inventory, the AI gateway, and the action contracts. A registration names the owning team, the use case, the model, and the base identity. It also names every task, tool, and data source, the people who may start a session, and a review date no more than a year out. The mission-planning agent and the coding agent run under AKS workload identities, and the alert triage assistant under its host's Azure Arc managed identity, since it calls no tool.

Registration works through six rules. First, a tool is admitted only from a provider whose entry an ISSO approved, inside the boundary, after reading its whole declared catalog for instruction text and other providers' tool names. Second, the approval records the catalog's hash, the planning tool gateway compares it each time it connects, and a difference or an expired approval holds every call until the catalog is re-reviewed. Third, each task runs on a credential the executor holds outside the model, such as the gateway's signature over one request, valid for 60 seconds, so the agent holds no standing grant. Fourth, every action is bound to the person who started the session, through a chain of two hops, the person and the agent, and to the task the console's signed record names. Fifth, an action that tasks an aircraft or merges a change waits for a UAS operator or a team developer, whose bundles carry the approval, and the agent's identity can never approve. Sixth, a review asks whether the scope combines untrusted input, sensitive data, and the ability to send data out or change state.

A scope holding all three is approved only when the legs are split, or when the government AO accepts it through the Risk Acceptance Process with enforcement outside the model. The mission-planning agent and the coding agent both hold all three, so both acceptances are requested of the government AO. Each day, [`agent_scope.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agent_scope.py) proposes removing any registered tool an agent has not called in 90 days, and the owning team decides within 30 days. Right-sizing only removes reach, and any growth returns through registration and the Configuration Control Board.

**Non-person entity inventory.** Workload identities, AI agents, and service accounts share one inventory, [`workloads.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), with each entry's owning team and purpose. Agents and service accounts are listed there as their own kinds, and each agent names the base identity it authenticates with. Recertification under ID-3.2.6 reviews every entry, and disables any non-person account the inventory does not hold.

**Baseline access.** A new identity receives only the right to sign in and to reach the training and rules of behavior pages. Everything else comes from a role in Section 5, after training and the rules of behavior acknowledgment are complete. Each platform's defaults are narrowed to match, and [`non-privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml) records them. In Entra ID, a member may register no application, create no security group or tenant, read no BitLocker key, and use no self-service sign-up or password reset. A member still reads the directory, since Microsoft warns that turning it off breaks the people pickers every application uses. In Active Directory, no user may join a computer to the domain. Azure grants no role by default, and GitLab takes no sign-up, allows no public project, and gives a new user no group or project of their own.

**Physical access.** *Traces to ID-1.10.1.* KESTREL runs no physical access control system. The PSO runs the ones at the data center and each operating site, and the parent organization's facility runs the one at the alternate site. Each badge authorization still derives from the same identity record and role as the person's logical access. A daily job after the personnel sync builds one roster per site from the directory, under [`pacs.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs.yaml). A person appears when an enabled account carrying their DoD ID number holds a bundle or tier that grants an area at that site. Each row carries the DoD ID number, display name, team, and areas, and nothing else. The job attaches each roster, with its SHA-384 hash, to the standing Physical Access Roster request in the service desk. Each badge office reads it from the parent organization's managed devices through the access proxy and imports it. The badge office links each CAC to its row by the DoD ID number, and a person absent from the roster loses every area at the next import.

**Physical access removal.** *Traces to ID-1.10.2.* A departure cannot wait for the next import, which can fall three days later over a weekend. The personnel sync therefore opens a Physical Access Removal request for every departed person, on the same decision that disables their accounts. Each badge office removes the person's KESTREL areas within 4 hours of the request, and the PSO's security desk covers the hours the badge office is closed. The request names every KESTREL site, since the sync does not hold the person's last roster. A new grant still waits for the next daily roster.

**Physical access reconciliation.** *Traces to ID-1.10.4.* Each quarter, every badge office exports the badges holding a KESTREL area, keyed by DoD ID number. The Security Team runs [`pacs_reconcile.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/pacs_reconcile.py) over each export and the roster the directory gives that day. It finds three kinds of badge: one whose DoD ID number no KESTREL account holds, one whose person no longer earns a roster row, and one holding an area the row does not name. Each finding opens a Physical Access Removal request, which closes within 10 days, and the run is recorded in the physical access register. A roster area missing from a badge is listed for the record only, since the badge office cannot match a card the person has not brought in.

---

## 5. Role-Based Access Control (RBAC/GBAC) Model

*Traces to ID-2.4.2 to ID-2.4.5 and ID-4.1.1 to ID-4.1.3, for the policy these activities embed. The role lists they produce are in the Appendix.*

KESTREL uses group-based access control. Permissions are granted to Active Directory groups, which own membership and synchronize to Entra ID, and a person or workload gains access only through group membership, never through a one-off grant. IT Operations changes membership through the Jira Service Management Access Request, which records each approval. The bundle's approver decides, and IT Operations provisions, so no one approves and provisions the same access. Entra ID Governance access packages are used only for cloud-only resources, today the VDI host pools, and last 180 days with a quarterly review. Each bundle, its approver, and the request workflow are held in [`entitlements.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_entitlements.py) confirms it matches the system description's roles and the Entra root. Approving an AI agent's actions is itself an entitlement: UAS operators approve the mission-planning agent's drafts, and each team's developers approve the coding agent's merge requests. Every role is built to the least privilege its function needs, whether the platform ships it or KESTREL defines it.

Team membership is part of every role, so a role never spans two mission teams' payload vendor data.

**Permissions management.** Granted access that goes unused is taken back. Defender for Cloud's entitlement management is not available in Azure Government, so KESTREL runs its own analysis, [`right_size.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/right_size.py), each day. It reads each bundle membership's last sign-in and each Azure role assignment's last action from Splunk. A grant unused for 90 days, or never used 120 days after it was granted, is proposed for removal to the bundle's approver, or to the owning team lead for a cloud role. The approver decides within 14 days, and IT Operations removes the grant when the approver says so or when no decision arrives. A grant the approver keeps is not proposed again for 90 days. Privileged roles are held just in time under Section 10, and break-glass accounts are never proposed. The terms are held in the entitlement catalog's `permissions_management` block.

**Non-privileged roles.** Each platform's built-in non-privileged roles are adopted first, and a role is refused when it grants more than a user needs. Azure's Key Vault Secrets User, for example, is refused because the Key Vault role separation policy lets only a workload hold it. Each bundle in the entitlement catalog reaches its roles only through its own group, at the scope [`non-privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml) names. A team's bundle reaches only its own GitLab group, Jira project, and Confluence space. The exceptions are the shared mission reports, the service desk portal, and read access to the pipeline templates. Desktop users hold Desktop Virtualization User and Virtual Machine User Login on their own host pool only, never the administrator login. Partners reach only the partner API. The analyst portal, the workbench, and the partner API define their own application roles in Phase 2, under Custom Non-Privileged Roles. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py) holds the file to the entitlement catalog, the privileged catalog, and the Key Vault policy.

**Unauthenticated actions.** Only seven kinds of action need no credential, and [`unauthenticated.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/unauthenticated.yaml) lists each with its justification. These are the banner, the Entra ID and AD FS sign-in pages, the access proxy's redirect to sign-in, the identity providers' published signing keys, certificate revocation data, and the edge applications' health paths. KESTREL has no unauthenticated emergency function. The anonymous paths the platforms ship are held off, and the file names the setting that holds each one off. The ISSM reviews the list each year, and whenever an application reaches the edge.

**Privileged roles.** Each administrative surface has its own privileged groups. These surfaces are the cloud tenant, the hub, each spoke, each spoke's cluster, the data center, the alternate site, the PKI and HSMs, the vault, the security monitoring platform, and the ground segment. In the cloud, a team holds administrative roles only on spokes it owns, and only once it runs its own production spoke. The Data Team runs no spoke, so it holds no cloud role. On premises, each owning team holds the roles for the systems it runs, such as Fleet Operations for the ground segment. Tier 0 roles go only to the named Tier 0 administrators, Owen Pritchard and Lena Marsh of the Platform Team.

The Security Team and the CSSP hold read and audit roles. The Security Team's exceptions are the endpoint responder role, the logging administrator role, and the detection content role, which reaches only the project whose pipeline deploys detection rules. Containment playbooks are the fourth exception, run from one group for the Security Team and one for the CSSP. No group spans the HSMs and the cloud tenants: the Tier 0 Key Custodians use the HSM and PKI safes, and a separate Tier 0 group holds the tenant's roles. One person may belong to both.

Each platform's built-in privileged roles are adopted first, and a role is refused when it grants more than any function needs. Global Administrator, for example, is held only by the break-glass accounts in Section 11. The catalog, the baseline, and every refusal's reason are held in [`roles.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py) confirms the baseline still matches this section and what the landing zone builds. Where no built-in role fits, KESTREL builds a custom privileged role scoped to that one function, and the catalog names the broad permissions it leaves out. Two exist. The detection deployer role writes detection rules into the detections app alone, and only the detection project's protected deploy job holds it, so no person deploys a rule by hand. The containment operator role runs playbooks from the containment repository in Splunk SOAR, and it cannot edit, delete, or add one. A platform-shipped role that grants broader access than its tier warrants, such as the Azure Owner or Contributor role at the tenant root, is disabled for daily use rather than adopted.

---

## 6. Access Review

*Traces to ID-1.9.1 to ID-1.9.6 and AI-4.2.2.*

| Campaign | Covers | Cadence | Reviewer |
|---|---|---|---|
| Privileged | Tier 0 and Tier 1 eligibility, the platform operators' and IT Operations' bundles, and break-glass custodians | Quarterly | ISSM, with the Platform Team lead |
| Operators | Operator roles and approval rights for AI agent actions | Quarterly | Fleet Operations' operations lead |
| Partners | Every partner user | Quarterly | Each user's KESTREL sponsor |
| External parties | CSSP analysts, penetration testers, and vendor engineers | Quarterly | The sponsor named in each agreement or case |
| VDI host pools | Members of each pool's access package | Quarterly | The approver each pool's access package names |
| Team members | Analysts, developers, data scientists, data engineers, Security Team analysts, and program office staff, including developers' approval of the coding agent's merge requests | Semiannually | Each bundle's approver, the team's product owner or lead |
| Workloads and agents | Service accounts, workload identities and their vault grants and Azure roles, the pipeline runners' scopes, and AI agents | Semiannually | Each owning team lead, with the Platform Team for the pipelines |
| Training platform | Every group and identity reaching the training workspace, its compute, its snapshot and output stores, and the model registry's write permission, from the [training access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Semiannually | The ML Team lead, with the ISSO |

**Scope and objectives.** A completed review certifies that each person or workload still needs the access, holds the right role, and has had unused entitlements removed. Every entitlement bundle in the [entitlement catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml) is reviewed by one campaign and no other, and every privileged group is in the Privileged campaign. Operators, administrators, partners, and outside parties are reviewed each quarter, because their access carries more risk than a team member's. Partners join when their accounts arrive in Phase 3. The ISSM reviews this scope each year, and whenever a bundle, privileged group, or partner nation is added.

**Reviewers.** Each campaign's reviewer is the person best placed to judge the access, usually the bundle's approver or the account's sponsor. No one reviews their own access. A reviewer missing from the directory is replaced by the ISSM, and the [access review register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/access-reviews.yaml) names each reviewer group and its escalation contact.

**Setup.** Entra ID Governance runs every campaign except four. The vaulted privileged accounts are reviewed by the ISSM from the CyberArk Safe Members export the AMP reconciliation already takes, together with the Master Policy rules and the break-glass custodians. The VDI host pools use their access packages' own reviews, and Non-Person Entity Account Recertification covers workloads and agents. The training platform is reviewed from its own register. The Entra root builds one recurring review for each group a campaign covers, from the register, so a new bundle group joins its campaign in the same change.

**Evaluations.** Each instance stays open 14 days. A reviewer sees Entra ID's recommendation from the last 30 days of sign-ins and the decisions earlier reviewers made. An approval needs a written justification. Access a reviewer has not confirmed within 14 days, by the instance's close, is denied.

**Outcome actions.** Entra ID applies a decision only to a cloud group, so it removes denied members of the privileged groups itself. Every other group comes from Active Directory, so IT Operations removes each denied member there through the Access Request's removal, within five days of the close. A week later, the membership export shows whether each removal took effect. The instance's record, under [`access-reviews/`](https://github.com/jessestarkey/Kestrel/tree/main/infra/identity/access-reviews), keeps every decision, removal, ticket, and verification. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_access_reviews.py) fails any record with an unremoved denial, a missing justification, or a self-review.

**Reminders.** Entra ID reminds each reviewer halfway through an instance. Each morning, Ansible Automation Platform runs [`escalate-access-reviews.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/escalate-access-reviews.yml) for every reviewer with decisions still pending. It sends a service desk reminder on day 4, raises an issue to the reviewer's escalation contact on day 10, and raises one to the ISSM on day 13.

The training platform campaign reviews service accounts as closely as people, since a retired pipeline's identity keeps its grants. Each reviewer sees the last 180 days of workspace sign-ins and activity beside each grant, and a grant nobody used is revoked. Its findings, such as a subscription-wide role that should be scoped to one resource group, stay in the register with an owner and a due date until they are closed.

---

## 7. Session and Risk-Based Access

*Traces to ID-1.4.1, ID-1.10.3, ID-2.5.2, ID-2.6.1 to ID-2.6.8, and ID-3.3.8.*

**Access decisions.** Entra Conditional Access decides each sign-in from four signals: the user's identity, the device's posture, the network the request comes from, and Entra ID Protection's risk. The [adaptive access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/adaptive-access.yaml) holds the decisions, and the Entra root builds the policies from it. Pomerium signs each user in through Entra ID, so the same decisions govern the proxy and the desktops. Station sign-ins are checked locally, so the badge rules raise an alert in Splunk rather than a denial.

| Condition | Result | Enforced by |
|---|---|---|
| A performer laptop that is not reporting as compliant | Deny | KESTREL performer sessions only from the performer's managed egress |
| A program office device outside the parent organization's managed egress | Deny | KESTREL program office sessions only from the parent organization's managed egress |
| A partner session from outside that nation's expected networks | Step up, and deny if it persists | Phase 3 |
| High sign-in risk from identity threat detection | Deny, and alert the Security Team | KESTREL block high-risk sign-ins |
| A user rated high risk by identity threat detection | Deny until the Security Team dismisses or remediates the risk | KESTREL block high-risk users |
| Medium sign-in risk | A fresh certificate sign-in, every time | KESTREL reauthenticate risky sign-ins every time |
| A user rated medium risk by identity threat detection, including during a session | A fresh certificate sign-in, every time | KESTREL reauthenticate medium-risk users every time |
| Device code sign-in, which hands a session to another device | Deny | KESTREL block device code sign-in |
| An operator signed in at a station without a badge-in at that site | Alert the shift lead and the Security Team, which investigates at once | Splunk detection Station sign-in with no badge-in at that site |
| An account signed in at a data center privileged access workstation without a badge-in to the Tier 0 room | Alert the Security Team and a Tier 0 administrator, who treat the account as compromised until settled | Splunk detection Tier 0 workstation sign-in with no badge-in to the Tier 0 room |
| Medium sign-in risk on a privileged activation | Step up | KESTREL reauthenticate risky sign-ins every time |

**Device posture from outside parties.** KESTREL manages no performer laptop and no parent organization device, so Conditional Access cannot read their compliance itself. Each party therefore sends its managed devices' KESTREL traffic through an egress that admits a device only while the party's posture check passes. The check requires a managed device with an encrypted disk, a supported operating system patched within 30 days, and running, current endpoint protection. A device that fails leaves the egress within 15 minutes. Each party attests to this in its delivery record, and KESTREL refuses any sign-in from its people that arrives from elsewhere. The parties' egress ranges change only through the CMP's change process, with the party's written notice.

**Identity threat detection.** Entra ID Protection rates every cloud sign-in and user, and its risk policies are built from [`authentication.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml). Defender for Identity watches every domain controller at both sites, through the v3.x sensor activated on the Defender for Endpoint agent each one already runs. Both raise alerts in the Microsoft 365 DoD tenant, which Splunk pulls from the Graph security alerts API. A Defender for Identity alert or a high-risk user goes to the Security Team's on-call queue, and a Tier 0 administrator joins any investigation of the directory.

**Identity threat monitoring.** *Traces to DE-1.8.1 to DE-1.8.6.* The [identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml) lists the identity record classes detection reads, every path a credential can be used through, and the signals of a compromised account. Sign-ins, directory changes, entitlement grants, consents, PIM activations, and Entra ID Protection's risk detections all reach Splunk, and a detection raises any class that falls silent. The Security Team reviews each class's volume and failures every week. Blocked paths, such as legacy authentication and device code sign-in, are still watched, since an attempt on one is itself a signal. An account can show two kinds of compromise indication within a day, such as a risk detection and a breached credential. It is then disabled and its sessions revoked under the account row in IRP Section 5. Role assignments, application credentials, and federated credentials made by anyone but the landing zone pipeline are raised too, since a cloud identity compromise often shows no sign-in.

**Identity posture score.** *Traces to DE-1.8.7.* On the first of each month a Splunk report scores the month just ended across five components, listed in the [identity threat detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/identity-events.yaml)'s `posture_score` block. The five are multifactor coverage, the privileged account count, stale and orphaned accounts, legacy authentication use, and standing entitlements. Each component is scored from 0 to 100 between a worst and a target value, and weighted into one total. The report keeps every month's rows, so the identity posture dashboard shows the trend and each component's change from the month before. The score enforces nothing. Each component names the Identity outcome that remediates it, and the Security Team raises a falling component with that outcome's owner at the monthly ConMon review. The weights and values are set in the register, and a check fails when a component has no owning outcome or the weights do not sum to 100.

**Session risk.** Each session's risk score rises with impossible travel, a changed device or network, token reuse from another device, and access to another team's data. Entra ID Protection keeps the score, rating the sign-in at each token request and the user from its offline detections, so a session is rescored at least every hour. Access to another team's data is KESTREL's own Splunk detection, which raises the user's risk once the Security Team confirms the compromise. A medium score asks for a fresh certificate sign-in at the next token request, and the session then goes on. A high score blocks the user, ending the session and refusing its tokens, until the Security Team dismisses or remediates the risk. Each response is a policy in the decision table above.

**Continuous access evaluation.** Entra ID's continuous access evaluation runs in its standard mode, and no policy may turn it off. When an account is disabled, its tokens are revoked, or its user is rated high risk, Exchange Online refuses the user's token within minutes. In Microsoft 365 DoD it is the one service that takes the signal. Every other application learns of the change when its own token or session next renews. The identity-aware proxy refreshes the user's Entra ID token each hour and ends its session when the refresh fails, and its cookie lasts eight hours. The other applications keep their own sessions for at most their class's eight hours, and the administrative consoles keep none. Strict location enforcement stays off, since Entra ID and a service can see different addresses for one client.

**Lifetimes.**

| Session | Maximum | Idle timeout |
|---|---|---|
| User sessions, direct or through single sign-on | 8 hours | 15 minutes |
| VDI sessions | 8 hours | 15 minutes |
| Tier 1 activation | 4 hours | 15 minutes |
| Tier 0 activation | 1 hour | 10 minutes |

A user session's eight-hour maximum is a sign-in frequency on every population's Conditional Access policy. Once it passes, Entra ID asks for a fresh certificate sign-in, and the browser never keeps the session after it closes. Entra ID has no idle timeout of its own, so idle is enforced where a session runs. Microsoft 365's web apps sign a user out after 15 idle minutes. VDI session hosts disconnect an idle session at 15 minutes and end it 15 minutes later, and device lock covers every other session. Access tokens last one hour under the tenant's default token lifetime policy. A client that supports continuous access evaluation may hold a longer token, which Entra ID revokes on a critical event. [`sessions.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sessions.yaml) holds these values, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sessions.py) holds the table above to it.

**Token binding.** Token protection accepts only device-bound sign-in tokens from KESTREL's privileged access workstations and VDI session hosts, for Exchange Online, SharePoint Online, and Azure Virtual Desktop. A primary refresh token is bound to its device's TPM, and Credential Guard isolates it. Partner systems present their own certificates to the partner API over mutual TLS. Performer and parent organization laptops are not registered in KESTREL's tenant, so their sign-ins stay unbound, and their work runs on the VDI hosts the policy covers. The applications that keep a bearer session cookie, such as GitLab and Jira, are listed as unbound in the session register.

**AI agent sessions.** Each agent task runs in a session lasting no more than 30 minutes. A task that calls a tool outside its registered scope, or that tries to reach anything able to task an aircraft, is suspended at once and an ISSO is alerted. The same happens when three of a session's actions are denied, before the kill switch's own signal at five. The planning tool gateway and the coding agent's analyzer enforce these limits outside the model, from the [agent register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/agents.yaml), whatever credential the session holds. A timed-out session resumes only when its own operator or developer authorizes it again, and a suspended one only when an ISSO does. Each suspension and each resumption is an agent record naming the person and the time, and Splunk raises every suspension to the ISSO on duty. The limits are reviewed each year and after each red team finding on an agent.

**Device lock and concurrent sessions.** Every KESTREL device locks after 15 minutes of inactivity, except a ground control station whose aircraft is airborne, as CCSD tailoring action 2 records. A privileged access workstation locks after 10 minutes, the Tier 0 idle timeout. Each device also locks on request and when its smart card is removed, hides the screen while locked, and asks for the card again to unlock. The STIG roles set the lock, so a user cannot lengthen it. A user may hold three concurrent sessions, and a privileged role one. Entra ID and Active Directory set no such limit, so it is enforced where sessions are brokered and detected everywhere else. The VDI broker returns a user to an existing session in a pool rather than opening a second, and CyberArk's exclusive access lets one person hold a vaulted account at a time. Splunk alerts the Security Team when an account holds more Entra ID sessions than its limit, or an administrator account logs on from two devices at once.

---

## 8. SSO and Federation

*Traces to ID-2.3.1, ID-2.3.2, and ID-2.3.3.*

KESTREL federates its applications using OIDC, and uses SAML only for COTS products that support nothing else. Cloud applications federate with Entra ID. Data center applications federate with AD FS on the on-premises directory, whose farm has a node at the alternate site, so they keep working if the circuits to the cloud fail. Every application joins single sign-on at intake, before it is first deployed, and its entry in the [single sign-on register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sso.yaml) records its identity provider, protocol, session class, endpoints, consuming library, and the groups it admits. Partner systems never join single sign-on, since they reach only the partner API over mutual TLS (ID-3.4).

**Session scope.** One sign-on covers the mission applications, such as the analyst portal, the signals workbench, and the LLM analyst assistant, which sit behind the Pomerium identity-aware proxy. It also covers the user tools, such as GitLab, Jira, Confluence, Artifactory, Dependency-Track, and Splunk. That shared session lasts at most eight hours, as Section 7 sets. Administrative consoles never share it. The CyberArk PVWA, Panorama, Ansible Automation Platform, and Keyfactor Command federate with AD FS, which asks for a fresh certificate sign-in at every visit. Microsoft's own admin portals ask for a new sign-in every hour, as Microsoft advises for them, and PIM asks again at every activation.

**Onboarding.** An application is onboarded in three steps. First, the owning team adds its entry to the register at intake, and the [single sign-on check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sso.py) refuses an inventory application with no entry. Second, the Entra root or the `adfs_federation` Ansible role builds the federation from the entry. Third, the owning team configures the application's own library against the protocol profile below and records the negative tests in the application's onboarding record.

**Protocol profile.** Every federation is hardened the same way, and the identity provider and the consuming library each enforce their half:

- **OIDC.** Applications use the authorization code flow with S256 PKCE and never the implicit grant. Each redirect URI is registered as an exact match, over https, with no wildcard or localhost. An Entra application trusts only KESTREL's tenant, and a browser application registers single-page redirects, so Entra ID refuses its code exchange without PKCE. An AD FS client proves itself with a program PKI certificate rather than a shared secret. The library validates the token's signature against the issuer's published keys, its issuer, audience, nonce, and expiry, and accepts only RS256.
- **SAML.** AD FS signs both the response and the assertion with SHA-256, and no IdP-initiated sign-on page exists. The library validates the signature, audience, recipient, InResponseTo, and validity window on every assertion, and refuses an unsolicited one. A library that cannot resist signature wrapping is replaced.
- **Both.** Clock skew is at most five minutes, and only the groups an entry names receive a token or assertion.

---

## 9. Developer Secrets Workflow

*Traces to ID-3.6.3.*

The workflow keeps a secret out of code at three points, before it is written, before it is committed, and before it is pushed. A developer is never handed a secret to place in code, since nothing KESTREL builds reads one from code.

First, every repository carries the program's ignore baseline, [`gitignore-baseline`](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/gitignore-baseline), in its `.gitignore`. It keeps environment files, private keys, keystores, local variable files, and cloud and cluster sign-in caches from being staged, while an example environment file with placeholder values stays tracked. Second, every developer's laptop runs the Gitleaks pre-commit hook in [`pre-commit-config.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/secret-detection/pre-commit-config.yaml), which the performer agreement requires. Third, GitLab push protection refuses any push the hook would have caught, since a developer can skip the hook (ASP Section 3).

People hold no role that reads a vault secret, since the Key Vault role separation policy grants secret reading only to workload identities. A developer therefore never fetches a secret to a laptop. Code under test authenticates as the developer to the dev/test services that accept Entra ID, and tests anything needing a vaulted secret in the team's dev/test spoke, where the workload's own identity reads it. Deployed workloads read each secret from a file the Key Vault secret store mounts, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_developer_secrets.py) fails any Kubernetes manifest that sets a credential-named variable to a literal value. A secret that reaches code anyway is handled as a disclosure under ASP Section 3, and is rotated before it is removed.

---

## 10. Privileged Access Management

*Traces to ID-1.5.1 to ID-1.5.3, ID-4.2.1 to ID-4.2.4, ID-4.3.1 to ID-4.3.4, ID-4.4.1 to ID-4.4.4, and ID-4.5.1 to ID-4.5.7.*

**Tier model.**

| Tier | Covers |
|---|---|
| Tier 0 | The directory and identity provider, its cloud synchronization, the PKI and HSMs, the privileged access platform, the cloud tenant-owner roles, and the privileged access workstations themselves |
| Tier 1 | The cloud hub and spokes, every cluster, the data center and alternate site servers, the network fabric, and the security monitoring platform |
| Tier 2 | VDI desktops and ground control station workstations |

Tier 0 roles may be activated only by the Platform Team's named Tier 0 administrators, for up to one hour, and each activation is approved by a second Tier 0 administrator. Activation works only from the Windows 11 privileged access workstations in the data center and at the alternate site. Tier 1 roles may be activated by each team's named administrators for that team's own systems, from the platform Azure Virtual Desktop host pool, for up to four hours. Entra Privileged Identity Management activates cloud roles, and CyberArk Privileged Access Manager brokers, vaults, and records every on-premises and fleet session. No privilege is standing.

**Administrative origin and credential isolation.** Each tier's administrators hold a separate account for that tier. Conditional Access blocks a Tier 0 account's sign-in from any device but a privileged access workstation, and a Tier 1 account's from any device but the platform VDI pool. Each device must be compliant, joined the way its build joins it, and named with its build's prefix, which only the Tier 0 build process assigns. In Active Directory, an enforced authentication policy silo gives Tier 0 accounts a Kerberos ticket only on the PAWs, the Tier 0 servers, and the domain controllers, for at most four hours. Tier 0 accounts are also in Protected Users. The PAWs carry the Windows 11 STIG, no mail client or office suite, a browser limited to administrative sites, and outbound traffic limited to Tier 0 networks, the resolvers, and HTTPS.

**Tiering violations.** *Traces to ID-4.2.4.* Tier 0 account names begin with `t0-` and Tier 1 account names with `t1-`, so every sign-in and logon names its tier. Splunk Enterprise Security raises four findings from those names and the devices and hosts they reach. The first is a Tier 0 sign-in from any device but a privileged access workstation, and the second a Tier 1 sign-in from any device but the platform VDI pool. The third is a Tier 0 logon at a Windows host outside Tier 0, and the fourth a lower-tier interactive logon at a Tier 0 host. Conditional Access and the silo refuse most of these logons, but a refused attempt still put the credential on the wrong device. Each finding is therefore treated as a credential exposure, whether or not the logon succeeded. The account's sessions are revoked and its credential rotated before the finding closes, and only a Tier 0 administrator rotates a Tier 0 credential. The Tier 0 hosts the detections read are generated from the inventory groups that [`privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) names.

**Tier 0 infrastructure.** The directory, the certificate authorities, and the Entra Connect Sync servers carry identity-role settings on top of their STIG baselines, held in [`tier0.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tier0.yaml).

- **The directory.** Domain controllers require signed, channel-bound LDAP and a strong certificate mapping, and refuse LM, NTLMv1, DES, and RC4. Only domain controllers hold unconstrained delegation, and constrained delegation needs an approved SIA. No ordinary user joins computers, the print spooler is off, AdminSDHolder carries nothing beyond its built-in principals, and any future trust must filter SIDs.
- **The certificate authorities.** The root stays offline. The issuing authorities refuse a subject alternative name a request adds, require encrypted requests, and run no web enrollment. Each template takes its subject from the directory unless only Keyfactor Command enrolls in it, or a Tier 0 Key Custodian requests it with approval. No broad group enrolls in such a template, owns a template, or manages an authority.
- **The sync servers.** Entra Connect Sync runs at the data center, with a staging server at the alternate site, both in the Tier 0 silo. Its connector account may only read the directory and write the consistency GUID, and Entra ID refuses any synchronized object that tries to take over a cloud account.

Defender for Identity and Splunk alert on delegation granted to an account, a change to AdminSDHolder, a krbtgt reset, and a certificate issued with a requester-supplied name.

**The policy as code.** The windows, approvals, and safes are held in [`privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml).

- Entra PIM for Groups governs the role-assignable administrative groups, and PIM for Azure resources governs Owner, User Access Administrator, and Contributor at the KESTREL management group. Every activation needs a justification and a fresh certificate sign-in, and ends on its own when its window closes.
- Eligibility lasts at most 90 days, so an assignment the quarterly privileged access review does not renew lapses. An active assignment, made only by a Tier 0 administrator in an emergency, lasts at most 15 days.
- Each class of built-in account has its own CyberArk safe. Its users connect only through the session manager, which injects the credential and records the session, and they never see the password. The central policy manager rotates the account after each use.
- The HSM, PKI, directory, Tier 0 state, backup, logging, and vendor support safes need a second person: one of the safe's approvers, never one of its users, approves each request first. ISSOs can watch any privileged session live from the PVWA and end it.

CyberArk's Master Policy, which turns on dual control, exclusive one-time access, session isolation, and recording for the whole vault, is not reachable through its REST API. A Tier 0 administrator sets it in the console under a change record, and the quarterly privileged access review confirms each rule against the file. A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py) confirms the file still matches this section.

**OT maintenance windows.** *Traces to ID-4.5.1 to ID-4.5.7.* Fleet equipment cannot take a live privilege elevation, so maintenance access to it exists only inside a scheduled window. The [maintenance window register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/maintenance-windows.yaml) holds each rule below, and a check holds it to the zone model, the vault, and the window records.

- **Schedule.** Each operating site and the spares bench has one window a week, Tuesday from 02:00 to 06:00 UTC, the zone model's maintenance-window schedule. The ground segment firewall opens the brokered maintenance path and the launcher's maintenance commands only then. Each window opens against a change record the Configuration Control Board has approved. The site's shift lead records on it, at the window's start, that no aircraft under the site's stations is airborne. Device credential rotation (Section 3), fleet fixes, configuration exports, and certified model packages all ride the same window.
- **Requests.** Each person who works in a window has a Fleet Maintenance Access request for that window, site, and change record. It names the devices, the work, and every tool the person brings. A member of Fleet Operations' leads approves it before the window, and no one approves their own. A vendor engineer also needs an open Vendor Support Access request under Section 12.
- **Enablement.** The ground segment safe's maintainer group holds no one outside a window. At the window's start, the [window playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/ot-maintenance-window.yml) adds each person whose request is approved and whose tools passed inspection. At the window's end it empties the group and ends every live session on the safe's accounts, and the CPM changes each retrieved credential at check-in. The playbook also runs every hour, so anyone left in the group outside a window is removed within the hour.
- **Recording.** Every brokered session is recorded through the session manager, and an ISSO may watch it live and end it. The site's maintenance console logs every sign-in and command, and the firewall logs each launcher maintenance command by name. Splunk raises any credential use, group change, or device change outside the window's hours.
- **Extension.** Work that will run past the window stops at its end unless Fleet Operations' operations lead and an ISSO, two different people, approve an extension before then. An extension lasts at most two hours, to 08:00 UTC, and a window has at most one. The pipeline then opens that site's copy of the window's firewall rules on the extension schedule. Work that would run longer stops, the device returns to its state before the window, and the rest waits for the next window or an emergency change.
- **Review.** An ISSO reviews each window within one business day after it closes. The review confirms each session was by an approved person on an approved device inside the window, the group was empty at the close, and each retrieved credential changed. Each deviation opens a finding to Fleet Operations and feeds the next window's scheduling and approval.
- **Tools.** Every tool brought to fleet equipment is inspected at the site's tool inspection station before the window. Its case, seals, and software are checked for modification, and its media and diagnostic software are scanned for malicious code. A tool that fails stays out of the window, and each result is filed on the person's request.

**Two-person actions.**

| Action | Second person |
|---|---|
| nShield HSM key generation, backup, and destruction, under the HSMs' card quorum | Present |
| Root and issuing certificate authority operations | Present |
| Retrieving break-glass credentials | Present, as the second custodian |
| Deleting audit records or shortening log retention | Approves, through CyberArk dual control on the Splunk administrator accounts |
| Deleting Veeam backups or changing backup retention | Approves, through CyberArk dual control on the Veeam Backup Administrator account |
| Expanding an AI agent's tool or data scope | Approves |

---

## 11. Emergency Access

*Traces to ID-4.6.1, ID-4.6.2, ID-4.6.3, ID-4.6.4, and ID-4.6.5.*

KESTREL keeps three sets of break-glass accounts:

| Account set | Authenticator | Where it is sealed | Custodians |
|---|---|---|---|
| Cloud tenant, two accounts | One FIDO2 key, and one certificate on a YubiKey's smart card applet from a dedicated break-glass issuing authority under the program PKI. That authority's revocation list alone is valid for seven days, so one method failing does not lock out both. A PKI outage longer than a week leaves only the FIDO2 account | The data center and the alternate site | A Platform Team Tier 0 administrator and an ISSO |
| Directory | Console-only passwords for a domain account, each domain controller's Directory Services Restore Mode, and a local administrator on each privileged access workstation kept outside Windows LAPS | The data center and the alternate site | A Platform Team Tier 0 administrator and an ISSO |
| Ground segment | A console-only local password for each station | Each station's operating site | The site's Fleet Operations lead and a named pool of senior operators, one of whom is on shift whenever aircraft fly |

Each custodian has a named alternate, recorded in the privileged access platform. The cloud accounts are excluded from Conditional Access, so a policy error cannot lock them out. If Active Directory or the PKI has failed, cloud recovery also opens the directory set, since a privileged access workstation is then reached through its local administrator. If Entra ID itself is down, the cloud set cannot help, and data center administration falls to the directory set, since Tier 1 normally runs through the cloud desktop pool and CyberArk's single sign-on. Every use alerts the Security Team and the CSSP through Splunk. The cloud accounts also alert directly through Azure Monitor, so losing the data center does not silence them. The alternate site's consoles cannot alert Azure Monitor directly, since on-premises hosts reach it only through Azure Arc, which KESTREL does not use. Their forwarders queue each logon until Splunk returns, so the custodians who open an alternate site seal also call the Security Team on-call and the CSSP before signing in. A scheduled task on each console logs directory break-glass sessions off after four hours, and station sessions after four hours or once no aircraft under that station is airborne, whichever is later. Cloud sessions end when the custodians revoke the account's sessions and refresh tokens and reset its credentials at the close of recovery. The directory and ground segment break-glass accounts use long random passwords rather than a second factor, because their recovery cannot depend on the PKI or the identity provider they may be recovering. This is an exception to IA-2(1), as the SABER's emergency account guidance (ID-4.6.2) applies it. Its compensating controls are physical presence at a console, logon restricted to named consoles, and a password split between two custodians. Any use also alerts the Security Team and the CSSP immediately, and the password is rotated after every use. The exception is CCSD tailoring action 6, which the AO approved on 2027-10-16 in CCSD version 1.1, and it is reviewed each year. Each set is exercised once a quarter by a planned use of the [Break-Glass Account Retrieval](Break-Glass-Account-Retrieval) runbook. Every credential is rotated after every real or test use, and each test's result is recorded.

**The accounts as code.** The accounts, their custodians and alternates, the consoles each may use, and the detection for each are held in [`break-glass.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/break-glass.yaml). The Entra root builds the two cloud accounts and their cloud-only group, which every Conditional Access policy excludes, and enables FIDO2 for the one FIDO2 account alone. Ansible builds the directory account and the workstation administrator with passwords it never keeps, and the custodians set the sealed passwords at the console. The cloud custodians are Owen Pritchard and Priya Raman, with Lena Marsh and Tomás Herrera as alternates. The directory custodians are Owen Pritchard and Tomás Herrera, with Lena Marsh and Priya Raman as alternates.

---

## 12. Third-Party and Vendor Access

*Traces to ID-1.6.1, ID-4.7.1, ID-4.7.2, ID-4.7.3, and ID-4.7.4.*

Vendor support access exists only for an open support case, recorded as a Vendor Support Access request in Jira Service Management. The lead of the team that owns the system approves the request and decides three things: whether the named engineer is eligible, which systems are in scope, and when access ends. The account behind the access is the sponsored vendor account in Section 1, which carries the case number and expires with the case. [`vendor-support.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/vendor-support.yaml) holds these rules, and a [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_vendor_support.py) holds the register to this section and to what is built.

**Approval levels.**

| Level | Approver | Longest engagement | Longest session | Systems |
|---|---|---|---|---|
| Team lead | The lead of the team that owns the system | 14 days | 8 hours | One team's systems |
| ISSM | The ISSM, after the owning team's lead | 30 days | 8 hours | More than one team's systems, or an engagement longer than 14 days |

A request beyond the ISSM's limits is refused. A request no one decides within one business day goes to the ISSO on call. When the lead is away and a mission service is down, that ISSO may approve it at the team lead's level, and the lead reviews the approval within one business day. Tier 0 systems get no vendor access. A Tier 0 administrator works the session while the vendor advises over a screen share from the vendor pool, so no vendor ever holds a Tier 0 credential. Fleet vendors connect only within a maintenance window, under Section 10.

**The path.** A vendor engineer signs in to the vendor VDI host pool with an ECA Medium Hardware certificate. The vendor's own device only displays that desktop, and Conditional Access blocks a vendor account from every other cloud resource. From the session host, the engineer requests an account in a vendor support safe in CyberArk, KESTREL-VendorPlatform or KESTREL-VendorFleet. Each safe holds vendor support accounts on one team's systems, never that team's own administrator accounts. Each request waits for the owning team's lead, who checks it against the open case and its window. PSM then brokers the session, injects the credential, and records it. A session lasts at most eight hours.

**Monitoring.** PSM records every vendor session, and an ISSO may watch any session live from the PVWA and end it. Splunk raises a finding for four conditions: a vendor sign-in outside the vendor desktop, a vendor session without an approval, a vendor session longer than its approved window, and an ended vendor account enabled again.

**Third-party applications.** No user, group owner, or team owner may consent to an application, so only an administrator grants one access to KESTREL's identities or data. A user who needs an application asks through Entra ID's admin consent workflow. The Tier 0 identity administrators review each request against the application's intake, and a request no one decides expires after 14 days. The only SaaS service admitted is KESTREL's own Microsoft 365 DoD tenant, and every application KESTREL registers itself sits in the single sign-on register. No application may add a password, and application passwords and certificates last at most 180 and 365 days. Splunk raises a finding for every consent, which the Security Team confirms against intake. [`tenant-baseline.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/tenant-baseline.yaml) holds these settings.

**SaaS discovery and posture.** *Traces to ID-1.6.2.* Defender for Cloud Apps in the Microsoft 365 DoD tenant finds every cloud application KESTREL reaches. Each day a Splunk export of each egress firewall's outbound traffic is uploaded through the Cloud Discovery API, under a Security Team managed identity holding only the discovery permission. The sanctioned list is the shared rule base's outside destinations, so an application found outside it means an allow rule is wider than its flow. Splunk raises a finding for it, and the Platform Team narrows the rule through a CMP change. Every admitted SaaS service is connected for posture management before it holds KESTREL data. The Microsoft 365 DoD tenant's recommendations come through Secure Score, since Microsoft Security Exposure Management is unavailable in the government clouds. The Tier 0 administrators triage each recommendation within 30 days, and remediate it in the tenant baseline or take it to risk acceptance. [`casb.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/casb/casb.yaml) holds the design, and a check ties it to the rule base and the tenant baseline.

**Ending an engagement.** An engagement ends when its case closes, its approved window ends, or its account expires, whichever comes first, without anyone having to remember. The service desk runs the [end-of-engagement playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/end-vendor-engagement.yml) when a case closes, and Ansible Automation Platform runs it every hour as a backstop. For each ended engagement, the playbook disables the account and removes its vendor groups in Active Directory. It also removes the vendor access package assignment, revokes the account's Entra ID sessions and refresh tokens, and ends its live PSM sessions. A returning engineer gets a new request and a new account, never a re-enabled one.

---

## Appendix: Reference Catalogs and Configuration Data

These are maintained as data in Entra ID, Active Directory, CyberArk, and Keyfactor, and the location of each export is given here rather than its contents.

**Status Taxonomy and Marking Convention** *(ID-1.1.4)*: Each identity is marked when it is bound to its authoritative record, in extension attributes Entra Connect Sync carries to Entra ID. Entra Connect Sync does not carry `employeeType`, so it is not used. [`enrollment.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/enrollment.yaml) holds the convention.

| Attribute | Mark | Values |
|---|---|---|
| `extensionAttribute1` | Affiliation | government, performer, cssp, penetration-tester, vendor, or partner. The last four are non-organizational users. |
| `extensionAttribute2` | Personnel category, from the person's DEERS record | military, civilian, contractor, or foreign |
| `extensionAttribute3` | Citizenship | An ISO 3166-1 alpha-3 code. Any code but USA marks a foreign national. |
| `extensionAttribute4` | Authoritative source | The personnel feed, or the enrollment request for a population with no feed |
| `extensionAttribute5` | Re-proofing flag | The trigger's reason, cleared when the person is bound again |

A display name reads "prefix surname, given name". The prefixes are CTR for performers, CSSP, PEN for penetration testers, VND for vendors, and PTR for partners, while government staff carry none. A foreign national's prefix is followed by the citizenship code, such as "PTR GBR".

**Approved External Certificate Authorities** *(ID-1.2.1)*: ECA Root CA 5, with the WidePoint ORC ECA 9 issuing authority, scoped to vendor engineers. ECA Root CA 5 replaced ECA Root CA 4, which left the list on 2029-12-28 before it expired on 2029-12-30. ECA 9 joined under CCB-2027-171 as ECA 8's successor, and ECA 8 left the list before it expired on 2029-03-02. IdenTrust ECA Component S23 left the list when it expired on 2028-11-14, and an IdenTrust successor joins only through the change process. Partner PKIs join from Phase 3, as each nation's memorandum of agreement names them. [`external-trust.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/external-trust.yaml) holds the list, and Entra ID's trust store is built from it.

**Assurance-Level-to-Resource-Sensitivity Mapping** *(ID-2.1.2)*:

| Resource sensitivity | Authenticator assurance |
|---|---|
| Key material and Tier 0 | AAL3 hardware certificate, fresh at activation, from a privileged access workstation |
| Mission data, releases, and Tier 1 | AAL3 hardware certificate |
| Shared reports and training content | AAL3 hardware certificate, or AAL2 for partners on released products only |

**Entitlement Catalog** *(ID-1.7.1)*: One Active Directory group per role in each team, with Entra access packages only for cloud-only resources, exported quarterly for the access reviews. It is held in [`entitlements.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entitlements.yaml).

**Non-Privileged Role Catalog / GBAC Baseline** *(ID-2.4.2 to ID-2.4.4)*: One group per role per team, such as imagery analyst for Mission Team 1 or signals analyst for Mission Team 2. The adopted and refused built-in roles, and each group's roles and scopes, are held in [`non-privileged.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml).

**Approved Client Application Certificates** *(ID-3.4.2)*: The program PKI's issuing authorities, and the workload certificates each service accepts, held in the certificate management service.

**Privileged Role Catalog / GBAC Baseline** *(ID-4.1.1 to ID-4.1.3)*: One group per tier and administrative surface, built from [`roles.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml). The table below is generated from it.

<!-- roles:start -->
| Group | Tier | Team | Surfaces | Activation | Roles |
|---|---|---|---|---|---|
| KESTREL Tier 0 Identity Administrators | Tier 0 | Tier 0 | tenant | PIM for Groups | entra: Privileged Role Administrator, entra: Privileged Authentication Administrator, entra: Conditional Access Administrator, entra: Hybrid Identity Administrator, entra: Security Administrator, entra: Application Administrator, entra: User Administrator, entra: Groups Administrator, entra: Authentication Administrator, azure: Owner, azure: User Access Administrator, defender: KESTREL Tier 0 Endpoint Responder |
| KESTREL Tier 0 Key Custodians | Tier 0 | Tier 0 | pki-hsm, vault, backup | CyberArk checkout | cyberark: Safe user, cyberark: Vault Admins, veeam: Veeam Security Administrator |
| KESTREL HSM Custodians | Tier 0 | Approvers | pki-hsm | Standing | cyberark: Safe approver |
| KESTREL PKI Officers | Tier 0 | Approvers | pki-hsm | Standing | cyberark: Safe approver |
| KESTREL Tier 0 Backup Operators | Tier 0 | Tier 0 | backup | CyberArk checkout | cyberark: Safe user, veeam: Veeam Backup Administrator, veeam: Veeam Backup Operator, veeam: Veeam Restore Operator |
| KESTREL Platform Cloud Administrators | Tier 1 | Platform | hub, spoke:plat-prod, spoke:plat-devtest, spoke:dmz, spoke:vdi | PIM for Azure resources | azure: Contributor |
| KESTREL Platform Cluster Administrators | Tier 1 | Platform | cluster:plat-prod, cluster:plat-devtest | PIM for Groups | aks: Azure Kubernetes Service RBAC Cluster Admin |
| KESTREL ML Cloud Administrators | Tier 1 | ML | spoke:ml-prod, spoke:ml-devtest | PIM for Azure resources | azure: Contributor |
| KESTREL ML Cluster Administrators | Tier 1 | ML | cluster:ml-prod, cluster:ml-devtest | PIM for Groups | aks: Azure Kubernetes Service RBAC Cluster Admin |
| KESTREL Mission Team 1 Cloud Administrators | Tier 1 | Mission Team 1 | spoke:mt1-prod, spoke:mt1-devtest | PIM for Azure resources | azure: Contributor |
| KESTREL Mission Team 1 Cluster Administrators | Tier 1 | Mission Team 1 | cluster:mt1-prod, cluster:mt1-devtest | PIM for Groups | aks: Azure Kubernetes Service RBAC Cluster Admin |
| KESTREL Mission Team 2 Cloud Administrators | Tier 1 | Mission Team 2 | spoke:mt2-prod, spoke:mt2-devtest | PIM for Azure resources | azure: Contributor |
| KESTREL Mission Team 2 Cluster Administrators | Tier 1 | Mission Team 2 | cluster:mt2-prod, cluster:mt2-devtest | PIM for Groups | aks: Azure Kubernetes Service RBAC Cluster Admin |
| KESTREL IT Operations Account Administrators | Tier 1 | IT Operations | tenant | PIM for Groups | entra: User Administrator, entra: Groups Administrator, entra: Authentication Administrator |
| KESTREL Platform Server Administrators | Tier 1 | Platform | datacenter, alternate-site, except security-platform | CyberArk checkout | cyberark: Safe user |
| KESTREL Platform Network Administrators | Tier 1 | Platform | datacenter, alternate-site, except security-platform | CyberArk checkout | cyberark: Safe user |
| KESTREL Platform Database Administrators | Tier 1 | Platform | datacenter, alternate-site, except security-platform | CyberArk checkout | cyberark: Safe user |
| KESTREL Fleet Operations Maintainers | Tier 1 | Fleet Operations | ground-segment | CyberArk checkout | cyberark: Safe user |
| KESTREL Vendor Support Engineers | Tier 1 | External Support | datacenter, alternate-site, ground-segment, except security-platform | CyberArk checkout | cyberark: Safe user |
| KESTREL Platform Team Leads | Tier 1 | Approvers | datacenter, alternate-site | Standing | cyberark: Safe approver |
| KESTREL ISSOs | Tier 1 | Approvers | datacenter, alternate-site | Standing | cyberark: Safe approver |
| KESTREL Fleet Operations Leads | Tier 1 | Approvers | ground-segment | Standing | cyberark: Safe approver |
| KESTREL Security Readers | Tier 1 | Security Team | tenant, vault, security-platform | Standing | entra: Global Reader, entra: Security Reader, entra: Reports Reader, azure: Reader, azure: Security Reader, azure: Log Analytics Reader, aks: Azure Kubernetes Service RBAC Reader, cyberark: Auditors, splunk: user |
| KESTREL CSSP Readers | Tier 1 | CSSP | tenant, security-platform | Standing | azure: Reader, azure: Security Reader, azure: Log Analytics Reader, splunk: user |
| KESTREL EDR Responders | Tier 1 | Security Team | tenant | PIM for Groups | defender: KESTREL Endpoint Responder |
| KESTREL Logging Administrators | Tier 1 | Security Team | security-platform | CyberArk checkout | splunk: admin, cyberark: Safe user |
| KESTREL Detection Engineers | Tier 1 | Security Team | security-platform | Standing | gitlab: Developer |
| KESTREL Containment Operators | Tier 1 | Security Team | security-platform | PIM for Groups | soar: KESTREL Containment Operator |
| KESTREL CSSP Containment Operators | Tier 1 | CSSP | security-platform | PIM for Groups | soar: KESTREL Containment Operator |

Custom privileged roles (ID-4.1.2):

| Platform | Role | Fills | Holds | Leaves out |
|---|---|---|---|---|
| Defender XDR | KESTREL Endpoint Responder | Take endpoint response actions in some device groups only | Security data basics (Read), Alerts (Manage), Response (Manage), Basic live response (Manage), Advanced live response (Manage), in KESTREL Production, KESTREL Non-Production only | Authorization (Manage), Core security settings (Manage), Detection tuning (Manage), System settings (Manage), File collection (Manage) |
| Defender XDR | KESTREL Tier 0 Endpoint Responder | Take endpoint response actions on Tier 0 hosts only from a privileged access workstation | Security data basics (Read), Alerts (Manage), Response (Manage), Basic live response (Manage), Advanced live response (Manage), in KESTREL Tier 0, Ungrouped devices (default) only | Authorization (Manage), Core security settings (Manage), Detection tuning (Manage), System settings (Manage), File collection (Manage) |
| Splunk | kestrel_detection_deployer | Deploy detection rules only through the pipeline | edit_correlationsearches, schedule_search, search, writing only to kestrel_detections | admin_all_objects, edit_roles, edit_user, change_authentication, delete_by_keyword, can_delete, rest_apps_management, edit_server, restart_splunkd, install_apps |
| Splunk SOAR | KESTREL Containment Operator | Run containment playbooks | Playbooks (View, Execute), Events (View, Edit), Cases (View, Edit), in kestrel-containment only | Playbooks Edit, Playbooks Edit Code, Playbooks Delete, Assets Edit, Assets Delete, Apps Edit, Administration |

Built-in roles not adopted:

| Platform | Role | Reason |
|---|---|---|
| Entra ID | Global Administrator | Held permanently only by the two break-glass accounts, AMP Section 11, and never by a group |
| Entra ID | Cloud Application Administrator | Application Administrator already covers app registrations, so a second overlapping role adds nothing |
| Entra ID | Helpdesk Administrator | KESTREL users sign in with certificates, so no one needs a password-reset role |
| Entra ID | Security Operator | A directory role reaches every Defender device group, Tier 0 included, so the endpoint responders hold Defender custom roles scoped to their device groups instead (DI-5.5) |
| Azure | Role Based Access Control Administrator | Granting Azure roles stays with Tier 0 through User Access Administrator |
| Azure | Security Admin | Owner, held only by the Tier 0 group, already covers Defender for Cloud settings, so a second write role is not needed |
| AKS | Azure Kubernetes Service Cluster Admin Role | It lists the cluster's local admin credential, and every cluster has local accounts disabled |
| Splunk | can_delete | Deleting audit records needs Configuration Control Board approval, AMP Section 10, so no standing role carries it |
| Veeam | Veeam Backup Viewer | The Security Team audits backups from Splunk, so no Tier 1 account signs in to the Tier 0 backup server |
| Veeam | Veeam Tape Operator | KESTREL runs no tape |
| Veeam | Incident API Operator | No tool reports malware events to Veeam's API in Phase 1 |
<!-- roles:end -->

---

## Compliance Verification Cross-Reference

*Traces to ID-5.2.1 and ID-5.2.2.*

AMP Compliance Verification (ID-5.2) holds each value this plan sets three ways: what the plan says, what the repository configures, and what the running systems export. The [determinations](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp-reconciliation.yaml) name each value, the sentence that states it here, the file that configures it, and the export that shows it running.

**On every change.** The [reconciliation](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp_reconcile.py) runs in the Validate infrastructure workflow. It fails when a sentence it relies on leaves this plan, or when this plan and the repository disagree with no open variance recording it.

**Each month.** A Tier 0 administrator runs it from a privileged access workstation against four exports. They are ScubaGear's provider settings for Entra ID, the entitlement management assignment policies from Microsoft Graph, the CyberArk safes and their members, and the domain password policy. It compares Conditional Access sessions, PIM activation, approval, and eligibility, the disabled methods, the Global Administrator holders, safe rotation and dual control, domain lockout, and access package reviews. The ground control stations' account settings join when the fleet integrates in Phase 3. The ISSM reads each month's variance report, which is attached to that month's cycle issue in Jira.

**AMP-to-Configuration Reconciliation record location:** Each month's variance report, attached to the ID-5.2 cycle issue in Jira.

**Open compliance findings tracker:** The [variance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp-variances.yaml). Each variance has a named owner and 30 days to close, by fixing the configuration or by revising this plan through the Configuration Control Board. One still open after 30 days is escalated to the ISSM, who carries it into the POA&M in eMASS or sends it to the Risk Acceptance Process (`RK-1.4`). A check fails on a variance past 30 days with neither.

---

## Approval

**Approved By:** The Configuration Control Board, chaired by the chief engineer, as version 1.0. Decision [CCB-2027-006](Configuration-Control-Board-Decision-Log). Later amendments each went back to the board: version 1.1 to Section 2 under [CCB-2027-023](Configuration-Control-Board-Decision-Log), and version 1.2 to Section 4 under [CCB-2027-024](Configuration-Control-Board-Decision-Log). Versions 1.3 and 1.5 to Section 10 came under [CCB-2027-027](Configuration-Control-Board-Decision-Log) and [CCB-2027-030](Configuration-Control-Board-Decision-Log), and version 1.4 to Section 6 under [CCB-2027-028](Configuration-Control-Board-Decision-Log). Version 1.6 to Section 5 and the Appendix came under [CCB-2027-062](Configuration-Control-Board-Decision-Log).

**Circulated To:** the Platform Team, IT Operations, Fleet Operations, every team lead, the PSO, and the CSSP.

**Approval Date:** 2027-03-10.

---

## Periodic Review and Revision

**Review Cadence:** Annually, as a floor.

**Revision Triggers:**
- A change to the identity provider, the privileged access platform, or the cloud tenant's identity settings
- A product substitution recorded in the Security Implementation Plan, for any product this document names
- A new identity population, such as a new partner nation, payload vendor, or AI agent
- A change to an account-management procedure
- A change to a governing requirement
- A material finding from AMP Compliance Verification (ID-5.2) that cannot close without changing this plan
