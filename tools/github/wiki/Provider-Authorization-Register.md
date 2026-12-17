> **Notional system.** KESTREL is fictional. This page stands in for the provider authorization register in KESTREL's self-hosted Confluence. Its authorizations, dates, and decisions are invented to show what a live register holds.

# KESTREL Provider Authorization Register

This register records every provider KESTREL inherits a control from, the authorization that makes the inheritance valid, and when the ISSM last confirmed it. It also tracks what KESTREL's design needs a provider to confirm beyond its authorization.

**NIST Control Mapping:** SA-9 (partial), CA-6(2) (partial), held through GV-5.12.

*Traces to GV-5.12.1, GV-5.12.2, and GV-5.12.3.*

**How it is kept.** The register is generated from [`providers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/check.py) in the Validate infrastructure workflow confirms four things. Every provider the SCTM cites is here, and every authorization is current and verified within the last quarter. Every cloud service and service provider has its customer responsibility matrix integrated into the SCTM, and every open item has an owner and a date it is needed by. An item past that date must record a follow-up within the next quarter, what KESTREL does meanwhile, and a fallback if the provider says no. The ISSM re-verifies each provider every quarter, through a recurring issue on the board.

---

## Providers

| Provider | Authorization | Granted | Expires | Last verified | Responsibility matrix | Controls inherited |
|---|---|---|---|---|---|---|
| Azure Government | DoD IL5 provisional authorization from DISA, in US Gov Virginia and US Gov Arizona | 2024-03-18 | Continuous monitoring | 2028-04-07 | Version 2027.2, integrated 2027-07-14 | MA-2, MA-4, MA-5, MA-6, MP-6, PE, SC-4 |
| Microsoft 365 DoD tenant | DoD IL5 provisional authorization from DISA | 2023-11-02 | Continuous monitoring | 2028-04-07 | Version 2027.1, integrated 2027-07-14 | None yet |
| DISA | The Boundary Cloud Access Point's and DISN's authorizations to operate, under DISA's AO | 2025-09-30 | 2028-09-30 | 2028-04-07 | Version 2025.3, integrated 2027-07-10 | CP-8, SC-5, SC-7, SC-7(4) |
| DoD PKI | DoD PKI's authorization to operate, under DISA's AO | 2028-04-03 | 2031-04-03 | 2028-04-07 | Not applicable | IA-12(4), IA-5(2), SC-17 |
| The CSSP | CSSP certification under DoDI 8530.01, and KESTREL's service agreement | 2026-05-01 | 2029-05-01 | 2028-04-07 | Version 2026.1, integrated 2027-07-12 | AU-6, IR-4, IR-6, IR-7, SI-4 |
| The cross domain service provider | The enterprise cross domain solution's accreditation, and its entry on the NCDSMO Baseline List | 2026-02-20 | 2029-02-20 | 2028-04-07 | Version 2026.2, integrated 2027-07-12 | AC-4(12), AC-4(15), AC-4(17), AC-4(26), AC-4(31), AC-4(8) |
| The parent organization | The parent organization's enterprise security program, including the PSO and the alternate site facility's accreditation | 2026-01-10 | 2029-01-10 | 2028-04-07 | Not applicable | PE, PM-3, PS |
| DoD enterprise services | Relied on by DoD issuance, not by a system authorization | Not applicable | Not applicable | 2028-04-07 | Not applicable | AT-2, AT-3, PM-13, PM-8 |
| The DoD component privacy office | The component privacy program and its DoD-wide systems of records notices | Not applicable | Not applicable | 2028-04-07 | Not applicable | IR-2(3), PM-20, PM-20(1), PM-21, PM-24, PM-25, PM-26, PM-27, PT-4, PT-6, PT-6(1), PT-6(2) |

## Items Providers Must Confirm

| Item | Provider | What KESTREL needs | Blocks | Status | Result or owner |
|---|---|---|---|---|---|
| `abac-delegation` | Azure Government | Role assignment conditions on Role Based Access Control Administrator in Azure Government, which limit the landing zone pipeline to its three delegate roles | DI-2.1 | Overdue | Platform Team (Tier 0 administrators), needed by 2028-03-01. Chased 2028-05-31, follow-up 2028-08-31. Meanwhile: The management root writes the delegate condition in code, and its OpenTofu test holds the condition to the three delegate roles. Until Microsoft confirms that Azure Government enforces role assignment conditions, the root is not applied, and a Tier 0 administrator makes each delegate role assignment by hand through Privileged Identity Management. Microsoft gave no date when the Platform Team chased on 2028-03-01 or again on 2028-05-31. Fallback: Keep the delegate role assignments as a Tier 0 manual step under Privileged Identity Management, recorded in each change, and take the lost automation through Risk Acceptance Process (RK-1.4). |
| `acns-security` | Azure Government | Advanced Container Networking Services' security features, for FQDN network policy on AKS, in both US Gov regions | ID-3.1 | Overdue | Platform Team, needed by 2027-12-15. Chased 2028-05-12, follow-up 2028-06-30. Meanwhile: Workload egress already passes the hub firewall, which filters it by FQDN. The pod-level FQDN policies are a second layer, and the clusters run without them until this is confirmed. Microsoft had not confirmed the features by the second chase on 2028-01-29, or by the third on 2028-05-12, which ran two weeks after its follow-up date. The next follow-up falls before Phase 2 opens on 2028-07-01. Fallback: Enforce FQDN egress only at the hub firewall, and take the lost pod-level layer through Risk Acceptance Process (RK-1.4). |
| `appgw-tls13-suites` | Azure Government | Configurable TLS 1.3 cipher suites and key exchange groups on Application Gateway, so the edge can offer only AES-256 and P-384 or ML-KEM-1024 | DA-3.2 | Overdue | Platform Team, needed by 2028-02-01. Chased 2028-05-12, follow-up 2028-06-30. Meanwhile: The edge negotiates TLS 1.3 everywhere but the partner API, and Application Gateway always offers TLS_AES_128_GCM_SHA256 there. The KMP and the cryptographic inventory record the gap, and every TLS 1.2 listener takes only CNSA suites on P-384. Microsoft gave no date for configurable TLS 1.3 suites when the Platform Team chased on the due date, and still gave none when it chased again on 2028-05-12, two weeks after its follow-up date. The next follow-up falls before Phase 2 opens on 2028-07-01. Fallback: Accept the AES-128 suite at the edge through Risk Acceptance Process (RK-1.4) until Microsoft adds it, since AES-128 is still approved outside CNSA 2.0's 2030 deadline, and revisit at the PQC migration's next milestone. |
| `avd-dedicated-hosts` | Azure Government | Azure Virtual Desktop session hosts on dedicated hosts, as IL5 requires in the US Gov regions | DI-3.2 | Overdue | Platform Team, with the ISSM, needed by 2027-12-15. Chased 2028-05-12, follow-up 2028-06-30. Meanwhile: No virtual desktop host pool is deployed, and the first one waits for this answer. Microsoft's IL5 guidance names dedicated hosts or isolated sizes for every virtual machine, but no Azure Virtual Desktop page confirms dedicated hosts, so the Platform Team chased again on 2028-01-29. Microsoft had still not answered when the Platform Team chased a third time on 2028-05-12, two weeks after its follow-up date. The next follow-up falls before Phase 2 opens on 2028-07-01. Fallback: Run the session hosts on isolated virtual machine sizes, which Microsoft accepts for IL5 in place of dedicated hosts, under a CCB decision. |
| `content-filtering` | Azure Government | Microsoft's approval of modified content filtering for the ISR use cases | AI-8.9 | Open | PMO ISSE, needed by 2028-10-01 |
| `defender-ai` | Azure Government | Defender for AI Services at IL5, working with the abuse monitoring exemption | DE-1.1 | Open | Security Team, needed by 2028-10-01 |
| `dod-pki-cnsa2` | DoD PKI | DoD PKI's schedule for CNSA 2.0 credentials and server certificates, replacing RSA-2048 CAC certificates | DA-3.2 | Open | Platform Team (Tier 0 administrators), needed by 2028-06-30 |
| `gpu-quota` | Azure Government | How the Azure Machine Learning GPU training clusters meet IL5 isolation in the US Gov regions, since the dedicated host SKUs include no NC or ND training family, and their quota in both regions | AI-4.1 | Open | ML Team, with the ISSM, needed by 2028-07-01 |
| `keyvault-pqc-signing` | Azure Government | ML-DSA-87 or LMS signing keys in Key Vault Premium, for the release and dev/test signing keys before 2030 | DA-3.2 | Open | Platform Team, needed by 2028-12-31 |
| `abuse-monitoring` | Azure Government | The exemption from abuse monitoring for the Azure OpenAI deployments, so prompts are not stored | AI-8.3 | Confirmed 2027-06-30 | Microsoft approved the exemption. The approval is filed as the baseline's evidence and confirmed each year. |
| `alt-site-backup-capacity` | the parent organization | Rack space, power, and a port in the alternate site's backup segment for StorageGRID storage nodes that hold the data center's object-locked backup copy | RC-2.3 | Confirmed 2028-05-22 | The parent organization amended the facility agreement to host three StorageGRID storage nodes in KESTREL's cage at the alternate site, on the alt-backup segment |
| `appgw-private` | Azure Government | Application Gateway's private deployment, with no public IP, in Azure Government | NE-2.2 | Confirmed 2027-07-14 | Available in both US Gov regions within the IL5 audit scope |
| `avd-image` | Azure Government | The Windows 11 Enterprise multi-session image's current offer and SKU in the Azure Government Marketplace, which vdi-image.json names | DI-3.2 | Confirmed 2028-01-29 | The Windows 11 Enterprise multi-session images are listed in the Azure Government Marketplace. KESTREL takes version 25H2, win11-25h2-avd, because 24H2's Enterprise servicing ended 2027-10-12 |
| `dedicated-hosts` | Azure Government | Dedicated host quota for the DSv5-Type1 hosts in every KESTREL subscription, in both US Gov regions | DI-3.2 | Confirmed 2028-01-29 | Azure Government support raised the DSv5-Type1 host quota in every KESTREL subscription, in both US Gov regions |
| `immutable-blob-attestation` | Azure Government | Confirmation that version-level immutability and locked time-based retention in US Gov Arizona sit inside the IL5 authorization, with Microsoft's WORM attestation letter | RC-2.3 | Confirmed 2028-05-22 | Microsoft confirmed both features inside the IL5 audit scope in US Gov Arizona and supplied its WORM attestation letter, which the Platform Team filed with the backup store's evidence |
| `istio-addon` | Azure Government | The AKS Istio add-on in Azure Government | DA-2.2 | Confirmed 2027-07-14 | Available in both US Gov regions |
| `trusted-launch-dedicated-hosts` | Azure Government | Trusted Launch, with Secure Boot and a vTPM, on virtual machines placed on Azure Dedicated Host in the US Gov regions | DI-5.4 | Confirmed 2028-05-22 | Azure Government support confirmed that Trusted Launch is supported on dedicated hosts in both US Gov regions, and a pilot session host on the VDI spoke's hosts booted with Secure Boot and a vTPM. Boot attestation alerts still need Defender for Cloud |
| `vmseries-offer` | Azure Government | The VM-Series flex BYOL offer and SKU in the Azure Government Marketplace | NE-2.4 | Confirmed 2027-07-14 | The offer and SKU are listed in Azure Government, which meets decision CCB-2027-011's condition |
| `vmseries-size` | Azure Government | VM-Series support for Standard_D16s_v5, the size the hub's dedicated hosts run | NE-2.4 | Confirmed 2028-01-29 | Palo Alto lists Standard_D16s_v5 for the VM-700 model. The VM must run the Standard security type, as the hub's firewall resource already does, because Trusted Launch is not supported |

## Evidence

- **Azure Government:** The provisional authorization letter and the IL5 audit scope list, from the provider's compliance portal.
- **Microsoft 365 DoD tenant:** The provisional authorization letter, from the provider's compliance portal.
- **DISA:** DISA's authorization status in eMASS, and the BCAP connection approval.
- **DoD PKI:** DoD PKI's authorization status in eMASS.
- **The CSSP:** The CSSP's certification letter, the signed service agreement, and its KESTREL annex, recorded in tools/cssp/agreement.yaml.
- **The cross domain service provider:** The solution's accreditation letter and its Baseline List entry.
- **The parent organization:** The facility accreditation for the alternate site, and the PSO's appointment.
- **DoD enterprise services:** The DoD issuances the SCTM cites for each control.
- **The DoD component privacy office:** The component's privacy program page and the cited SORNs.
