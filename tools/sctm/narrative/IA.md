# IA: Identification and Authentication

## IA-1

The program manager has issued the identification and authentication policy as part of KESTREL's system security policy, version 1.0. The Account Management Plan (AMP) holds the procedures that carry it out, covering authenticators, assurance levels, and sessions. The Configuration Control Board approves the procedures, and the policy and the procedures are each reviewed at least once a year.

## IA-2

Every person is uniquely identified and authenticated before reaching anything in KESTREL. Active Directory in the mission data center holds each user's account, and Entra ID authenticates cloud sign-in against a synchronized copy of it. Group or shared accounts are not used for everyday access.

## IA-2(1)

Privileged accounts authenticate with a CAC, which combines the card with its PIN. Administrators sign in with the card first, through Entra certificate-based authentication or Active Directory smart card logon. Only then does CyberArk or Entra Privileged Identity Management grant a privileged role. The directory and station break-glass accounts are the one exception. They use console-only passwords under a compensating control, held by two custodians and changed after every use.

## IA-2(2)

Non-privileged accounts authenticate with a smart card as well, in every location. DoD users and performers use their CAC, vendors an ECA credential, and partners a certificate from their own nation's PKI.

## IA-2(5)

Built-in administrative accounts on appliances, hypervisors, and the HSMs are reachable only through CyberArk. An administrator must first authenticate to CyberArk as an individual with a CAC. CyberArk then injects the shared credential into a recorded session, so the administrator never sees it and every use is tied to a person.

## IA-2(8)

Certificate-based authentication is used for every network sign-in, and it resists replay because each logon proves possession of the card's private key against a fresh challenge. The break-glass passwords are the only authenticators that would not resist replay. They are limited to named local consoles and never cross a network.

## IA-2(12)

KESTREL accepts DoD CACs as PIV credentials. Entra certificate-based authentication accepts them in the cloud, and Active Directory smart card logon on premises. Each card's certificate is validated against DoD PKI and checked for revocation.

## IA-3

Devices are authenticated before they connect. In the data center and at the alternate site, Cisco ISE requires 802.1X with EAP-TLS on every wired port, using device certificates from the program PKI. The operating sites followed in Phase 3. Each aircraft and ground control station authenticates on the datalinks with its own program PKI device identity. Equipment that cannot hold a certificate is admitted by its registered hardware address, and only to its own zone.

## IA-4

Each person's identifier is assigned at enrollment and bound to their CAC record, or to their sponsor's record for partners and vendors. IT Operations assigns identifiers through Jira Service Management and Entra ID Governance. Each new account is checked against existing ones, so no person holds two identities and no identifier is assigned to a second person.

## IA-4(4)

Each identifier shows the user's status. CAC affiliation marks contractors, and a nationality attribute marks partners and other foreign nationals. Roles and access policies can then tell these populations apart.

## IA-5

KESTREL manages every authenticator it uses through a defined lifecycle. DoD issues and revokes the CACs. The program PKI issues, renews, and revokes device and workload certificates, with its keys in the nShield HSMs and its certificates tracked in Keyfactor Command. Windows LAPS and group Managed Service Accounts rotate local administrator and service passwords. Vendor-default credentials are replaced before any server controller or fleet device is fielded. After a confirmed compromise, every affected authenticator is reset.

## IA-5(1)

Passwords remain only on the break-glass accounts. Each password is split between two custodians, sealed, and changed after every use. The AMP sets its length and composition.

## IA-5(2)

Certificate validation builds a path to an approved trust anchor and checks revocation at each session. DoD PKI, the External Certificate Authorities, and approved partner PKIs supply the anchors. Services accept a cached revocation response for up to 24 hours, and the ground control stations check a local list refreshed daily and before each flight. Private keys stay on the CAC or in the HSMs, and service accounts authenticate with certificates wherever they can.

## IA-5(6)

Authenticators are kept out of code, images, and settings. Each cloud spoke's Key Vault holds that spoke's secrets, and CyberArk vaults administrative credentials and injects them only into recorded sessions. Pipeline jobs receive short-lived tokens through workload identity or GitLab's per-job ID tokens rather than stored credentials, and read any remaining secret from Key Vault at run time. No CI/CD variable holds a credential, and a daily audit reports any that does. Training jobs receive short-lived tokens through workload identity in the same way. The foundation model is reached by workload identity with key-based access disabled, so no API key exists to protect.

## IA-6

Sign-in pages and consoles hide what a user types and do not say which part of a failed logon was wrong. Failed attempts are limited as the AMP sets. A ground control station whose aircraft is airborne delays the next prompt and alert instead of locking the account.

## IA-7

Operators of the nShield HSMs authenticate with smart cards from the HSMs' own card sets, and sensitive key operations need a quorum of those cards. Software cryptographic modules authenticate their callers through the identity platform.

## IA-8

People outside the organization are identified and authenticated before reaching their part of KESTREL. Vendor support engineers sign in with ECA Medium Hardware credentials through Entra certificate-based authentication. Partner systems authenticate to the partner API with mutual TLS, using certificates from their own nation's PKI or an ECA.

## IA-8(1)

PIV credentials issued by other federal agencies are accepted through the same certificate-based authentication, provided their issuers are on KESTREL's trust list.

## IA-8(2)

Only external authenticators from issuers on KESTREL's trust list are accepted. The list names the External Certificate Authorities and each partner nation's issuing authorities, and adding a partner nation requires a CCSD revision.

## IA-8(4)

Partner connections follow defined profiles. Partner systems use X.509 certificates over mutual TLS. Partner identity providers federate using SAML or OIDC profiles agreed with each partner.

## IA-11

Users are asked to authenticate again when risk or context changes. Administrative consoles always require fresh authentication, and activating a privileged role requires it too. Cloud and VDI sessions end and require sign-in again when the AMP's session limits are reached, or sooner if continuous access evaluation finds the risk severe.

## IA-12

Every person is proofed before KESTREL issues an account, at the assurance level the AMP sets for their population. DoD users and performers are proofed through their CAC issuance, and KESTREL binds each account to that record. Partners and vendors are proofed through a KESTREL sponsor's attestation.

## IA-12(2)

The evidence behind each enrollment is recorded in Jira Service Management. For DoD users and performers, that is the CAC record. For partners and vendors, it is the sponsor's attestation and the documents it relies on.

## IA-12(3)

IT Operations validates the evidence at enrollment. Each CAC is checked against DoD PKI, and each sponsor's attestation against that sponsor's agreement with KESTREL.

## IA-12(4)

A DoD ID card office validates each person's identity evidence in person when it issues their CAC, and KESTREL relies on that step rather than repeating it. KESTREL's part is to accept only those cards. It proofs no one remotely, and a person without a CAC holds no KESTREL account.

## IA-12(5)

For DoD users and performers, CAC issuance confirms the address of record. For partners and vendors, a registration code or notice of proofing is sent out of band to the address their sponsor records.
