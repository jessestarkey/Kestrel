# ID-2.3.3: SSO Protocol Configuration Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-2.3](https://github.com/jessestarkey/Kestrel/issues/70) |
| Issue | [#73](https://github.com/jessestarkey/Kestrel/issues/73) |
| Performed by | Platform Team, with Tomás Herrera (ISSO) |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | SI-10 (partial), SI-10(5) (partial) |

## What Was Done

The register's protocol profile fixes how every federation is hardened, and the identity provider and each consuming library enforce their halves of it. OIDC applications use the authorization code flow with S256 PKCE and never the implicit grant. Each redirect URI is registered as an exact match over https, and tokens are signed with RS256. Entra applications trust only KESTREL's tenant, and Dependency-Track registers single-page redirects, so Entra ID refuses its code exchange without PKCE. AD FS clients prove themselves with a program PKI certificate rather than a shared secret.

AD FS signs every SAML response and assertion with SHA-256 and checks the chain of a signed request's certificate. Its sign-on page that the identity provider starts is off, along with persistent sessions, device code sign-in, and token replay. Each library validates the signature, issuer or audience, recipient, InResponseTo or nonce, and validity window, with at most five minutes of clock skew.

## Artifacts

| Artifact | Kind |
|---|---|
| [The protocol profile in the register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/sso.yaml) | Real, in this repository |
| [The AD FS farm settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/adfs_federation/defaults/main.yml) | Real, in this repository |
| [The Entra application settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/sso.tf) | Real, in this repository |
| Each application's negative tests: a tampered signature, a wrong audience, an unsolicited assertion, and a replayed code | Notional, would exist in a live system |

## How It Was Verified

- [The single sign-on check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_sso.py) fails if the profile allows the implicit grant, plain PKCE, SHA-1, an assertion-only signature, IdP-initiated sign-on, or a skew over five minutes. It also fails on a wildcard, localhost, or http endpoint, or if the AD FS role drifts from the profile.
- [The AD FS settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/adfs-federation-settings.yml) proves the farm settings turn those features off, and that no OIDC client uses a secret.
- [The single sign-on test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/sso.tftest.hcl) proves no Entra application allows the implicit grant or another tenant.
