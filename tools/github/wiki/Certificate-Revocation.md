> **Notional system.** KESTREL is fictional. This page stands in for a runbook in KESTREL's self-hosted Confluence.

# Certificate Revocation

| Field | Value |
|---|---|
| Executes | DA-3.9: Certificate Lifecycle and Revocation, under the [Key Management Plan](Key-Management-Plan), Section 4 |
| Owner | Platform Team (Tier 0 administrators) |
| Reviewed by | ISSM |
| Version | 1.0.1, reviewed with no change on 2030-07-22, from 1.0, approved with the KMP |

### Version History

| Version | Date | Author | Description of Changes |
|---|---|---|---|
| 1.0 | 2028-03-01 | Platform Team (Tier 0 administrators) | First issue, approved by the Configuration Control Board with KMP 1.0 in CCB-2027-092 |
| 1.0.1 | 2030-07-28 | Platform Team (Tier 0 administrators), with the ISSM | The first review, of 2030-07-22 under POAM-2030-021, read against revocation.yaml and the revocations made under it, with no step needing change. Approved in CCB-2027-208 |

## Purpose

This runbook revokes a certificate KESTREL issued and makes the revocation reach relying parties within an hour. The cases, reason codes, deadlines, and publication settings are declared in [`infra/crypto/pki/revocation.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/revocation.yaml), and a check in the Validate infrastructure workflow keeps that file, the issuing authorities' settings, and the late-publication detection in step. A revocation that needs a different setting changes the file first, through a merge request.

## Roles

A revocation has two roles, and one person never holds both:

- **Requester.** The certificate's owning team, the Security Team, or the ISSM. The requester opens the revocation request in Keyfactor Command with the certificate's serial number, the case, and the reason.
- **Authorizer.** A Tier 0 administrator other than the requester. The authorizer approves the request in Keyfactor, which then revokes the certificate through its Certificate Manager role on the issuing authority.

## Cases

| Case | Reason code | Revoke within | Also |
|---|---|---|---|
| Key compromise | keyCompromise | 1 hour | The Security Team opens an incident, and the owner gets a replacement with a new key |
| Authority compromise | cACompromise | 1 hour | The root revokes the authority at a key ceremony, and the AO is told as a severity 1 incident |
| Decommissioning | cessationOfOperation | 24 hours | Retiring the asset in Assets raises the request |
| Role change | affiliationChanged | 24 hours | A person's role change under the AMP, or a workload moving spokes, raises the request |
| Superseded | superseded | 24 hours | A manual replacement of a code-signing, break-glass, or aircraft certificate revokes the old one |
| Lost aircraft | keyCompromise | 1 hour | Fleet Operations supersedes every datalink key the aircraft shared, fleet-wide |

Mesh workload identities are not revoked, since they last 24 hours. A compromised workload is removed from the mesh by its authorization policy.

## Steps

1. **Request.** The requester opens the request in Keyfactor with the serial number, case, and reason. For a key compromise or a lost aircraft, the requester also calls the on-call Tier 0 administrator.
2. **Authorize.** A Tier 0 administrator other than the requester confirms the certificate and the case, and approves the request. Keyfactor revokes the certificate with the case's reason code.
3. **Publish.** The authorizer checks out the CA administrator account from the KESTREL-PKI safe and runs `certutil -crl` on the issuing authority, which publishes a new base and delta revocation list at once.
4. **Refresh the responder.** The authorizer refreshes the Online Responder's revocation data, then runs `certutil -verify -urlfetch` on the certificate to confirm the responder answers revoked.
5. **Replace.** The owner replaces the certificate through Automated Certificate Renewal, with a new key for a compromise.
6. **Record.** Keyfactor's record holds the requester, the authorizer, the reason, and the time of each step. A compromise or lost aircraft is linked to its incident record.

Splunk raises a high finding if an authority revokes a certificate and publishes no revocation list within 60 minutes.

## A lost aircraft

Fleet Operations declares the aircraft lost and requests revocation of its device certificates at once, under the lost aircraft case. A Tier 0 administrator authorizes the revocation and publishes the list. Fleet Operations then generates new datalink traffic and key-encryption keys in the nShield HSMs under the datalink card set. It fills key loaders and loads every other aircraft and station at the next opportunity, which supersedes every key the lost aircraft held. Stations refresh their cached revocation list before each flight, so the lost aircraft's certificates fail at the next station check.

## Exercise

The Platform Team exercises this runbook once a year against a test certificate from each online issuing authority. The exercise times each step from request to responder, and its record goes in the evidence repository.
