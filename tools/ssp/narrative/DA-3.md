KESTREL's cryptography will rest on hardware it controls. Keys and certificates rotate and renew automatically, key administration is separated from key use, and the program is preparing now for the move to CNSA 2.0.

Only FIPS 140-3 validated cryptographic modules are used. Every module KESTREL relies on is inventoried, with the level the KMP requires and the systems that depend on it. The HSMs, Key Vault Premium's HSM-backed keys, and the datalink crypto modules protect the key material in CCSD row 13, so they are held to Level 3.

As a national security system, KESTREL uses the CNSA algorithms CNSSP 15 requires, and the KMP lists the approved algorithms, key lengths, and protocols for each use. Azure Policy's cryptographic baseline denies storage and SQL below TLS 1.2, and Key Vault keys below RSA-3072 or on any curve but P-384. Conftest checks each OpenTofu plan against the same rules. From Phase 2, scans of code, configuration, and traffic will flag anything that slips past both. KESTREL protects no classified information, so NSA-approved Type 1 cryptography sits on the IL6 side, inherited from the cross domain service provider.

Keys sit in two tiers. The nShield HSMs in the data center generate and hold the most consequential ones. These are the root certificate authority, the program PKI, the fleet signing key, and the datalink key material. Their backups reach the standby HSM at the alternate site over F19, only as blobs wrapped under the HSMs' security world, which are useless outside an HSM. Outside the HSMs, these keys exist only inside a datalink crypto module or a key loader in transit, and each loader is zeroized after every fill. HSM administration needs two people, and every HSM operation is logged to Splunk.

Below them, cloud workloads in every spoke that holds mission data, ML Dev/Test included, draw keys only from Key Vault Premium. It also holds the pipeline's release and dev/test signing keys. One key policy covers both tiers, managed by the Tier 0 administrators.

Each spoke's Key Vault grants each workload identity only the secrets it needs. People hold no standing vault access. An administrator activates access just in time through Entra Privileged Identity Management, inside an administrative VDI session.

Every Key Vault is reached only through a private endpoint in its own spoke, with public network access disabled. Its firewall admits only that spoke's workloads, and Azure Policy denies any change that would open it. Soft delete and purge protection are on, so a deleted vault or key can be recovered within the retention window and no single person can purge one. Vault operations and Defender for Key Vault alerts go to Splunk.

Managing keys, using them, and auditing them are separate roles. The Tier 0 administrators manage keys. Workload identities and Fleet Operations' key loading staff use them, and the Security Team audits them. No identity holds two of these roles. Changing a key's access policy needs a second Tier 0 approver and alerts the Security Team, and a key operation by any other identity raises an alert too.

Keys that Key Vault generates rotate automatically on the KMP's cadence. Imported keys cannot rotate in place, so an approaching expiry triggers an nShield job that generates, wraps, and imports the replacement. Datalink keys rotate on Fleet Operations' schedule. Every cloud key is also available in the second IL5 region, so recovery never waits on one.

Keys whose loss would destroy data, such as backup keys, are escrowed in the alternate site's HSM under split knowledge. Recovering an escrowed key needs approval from both the ISSM and a Tier 0 administrator.

Certificates follow the same pattern. Active Directory Certificate Services issues KESTREL's device, workload, and code-signing certificates from issuing authorities under the root held in the HSMs, and Keyfactor Command distributes them. The PMO ISSE confirms the root's approval under DoDI 8520.02. User, partner, and edge server certificates come from DoD PKI and the External Certificate Authorities, whose trust anchors the identity provider holds.

cert-manager renews workload and service certificates ahead of expiry, through Keyfactor's issuer for Active Directory Certificate Services, and rebinds each one to its service without an operator. The Istio mesh's certificates come from istiod, with its plug-in CA kept in Key Vault. Aircraft and station certificates renew during maintenance windows. Keyfactor's inventory tracks every certificate KESTREL issues or trusts, and Splunk alerts on an approaching expiry or on issuance nobody requested. A Tier 0 administrator authorizes each revocation, and the revocation list and status responses publish within an hour.

An aircraft declared lost is the most serious case. Its device certificates are revoked at once, and the datalink keys it shared are superseded across the whole fleet, loaded from the nShield HSMs by key loader.

The move to CNSA 2.0 is already under way. CNSSP 15 requires it for new national security system acquisitions from 2027-01-01, so every KESTREL contract will require CNSA 2.0 support, or an NSA-approved exception or AO waiver. The cryptographic inventory starts in Phase 1. It records every place KESTREL relies on quantum-vulnerable public-key cryptography, beginning with the program PKI, the datalinks, and code signing.

The transition plan follows in Phase 2, on the CNSA 2.0 timelines. Code signing must use CNSA 2.0 exclusively by 2030, which affects the Key Vault signing keys and the fleet key. Every new design must let its algorithms change without a redesign.

The Key Management Plan (KMP) holds the specifics. The Tier 0 administrators will write it, with Fleet Operations writing the datalink key procedures. It requires RSA-3072 or larger for customer-managed and imported keys, under CNSA. The PMO ISSE adds the CNSA 2.0 transition section once the transition plan is complete. The Security Team reviews the plan, and the Configuration Control Board approves it. It is revised each year and whenever an algorithm, a key tier, or a post-quantum milestone changes.

However, until that transition is complete, KESTREL's program PKI, datalinks, and code signing rely on public-key algorithms a future quantum computer could break. Data recorded today could be decrypted later, and a signature could eventually be forged. The cryptographic inventory shows where each of those algorithms sits, and the transition plan replaces them on the CNSA 2.0 timelines.
