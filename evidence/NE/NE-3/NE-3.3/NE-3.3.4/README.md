# NE-3.3.4: Secure DNS Deployment Guidelines

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-3.3](https://github.com/jessestarkey/Kestrel/issues/450) |
| Issue | [#454](https://github.com/jessestarkey/Kestrel/issues/454) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-21 (partial) |

## What Was Done

The CMP's Section 12 now sets KESTREL's secure DNS rules, and the register and role apply them. Every resolver validates DNSSEC, and no zone is exempt through a negative trust anchor. Hosts may use no resolver but the Grid. The hubs block outbound DNS, DNS over HTTPS, and DNS over TLS to anywhere else, and the response policy zone refuses public encrypted resolvers by name.

Resolver traffic across the circuits stays inside their IPsec tunnels, since NIOS offers no encrypted transport between resolvers. The lookups to DoD's resolvers are cleartext DNS protected by validation. The insecure protocol register records them as permitted cleartext with that reason.

The section also records the zone signing rules from NE-3.3.3 and the forwarding rules from NE-3.3.2. A new outside service must add its zone in the same change as its rule.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), `validation`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) | Real, in this repository |
| [The `dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security) | Real, in this repository |

## How It Was Verified

- The check rejects validation turned off and a zone exempted from it.
- The role's settings test confirms it enables validation and sends an empty negative trust anchor list.
- The `dnssec_validation_enabled` and `dnssec_negative_trust_anchors` fields were read from the Infoblox WAPI 2.13.7 reference.
