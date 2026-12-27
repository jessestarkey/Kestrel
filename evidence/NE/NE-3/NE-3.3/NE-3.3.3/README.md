# NE-3.3.3: Managed DNS Hosted Domains

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-3.3](https://github.com/jessestarkey/Kestrel/issues/450) |
| Issue | [#453](https://github.com/jessestarkey/Kestrel/issues/453) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-20 (partial) |

## What Was Done

KESTREL's public zone, `kestrel.mil`, is now defined and signed in code. The Grid Master holds it as a hidden primary in its own view, which answers no client. DISA's DoD secondaries will serve it publicly, and DoD publishes its delegation and DS records under the parent zone.

The zone holds only the edge applications' names, each pointing at the access point's published address. The check fails on a record at a private address, a record off the access point, or an internal host.

The zone is signed with ECDSA P-384 and SHA-384 for both keys, the CNSA curve. It uses NSEC3, so its names cannot be walked. The key signing key rolls over automatically each year, and the zone signing key every 30 days by pre-publication. Signatures last four days. The KMP governs the keys, which never leave the Grid Master.

Publication waits on NE-2.13. DISA's approval of the access point connection also registers the zone transfer path to its secondaries. Until then the zone is built and signed but not delegated.

Items to confirm on a live system:
- That DISA's secondaries accept a P-384 signed zone, and the DS record DoD publishes for it.
- The zone transfer path and its TSIG key, once the access point connection is approved.
- The WAPI's `dnssec_operation` call and the key parameter field names, on the role's first run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), `public_zone`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) and its test | Real, in this repository |
| [The `dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security), with its settings test | Real, in this repository |
| [The cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml), its DNSSEC row | Real, in this repository |
| The signed zone's DNSKEY and DS records | Notional |

## How It Was Verified

- The check rejects an RSA key signing key, plain NSEC, a zone signing key kept too long, no automatic rollover, and each bad record named above.
- The role's settings test confirms the algorithm, NSEC3, rollover periods, and signature lifetime it sends.
- The key parameter values were read from the Infoblox WAPI 2.13.7 reference, which lists ECDSAP384SHA384 among the algorithms, NSEC3 among the denial types, and the rollover mechanisms.
