# NE-3.3.2: Managed DNS Firewall Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-3.3](https://github.com/jessestarkey/Kestrel/issues/450) |
| Issue | [#452](https://github.com/jessestarkey/Kestrel/issues/452) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since DNS Advanced Protection owns malicious-domain blocking and the network firewall holds SC-7(8) |

## What Was Done

The resolvers now answer only for the outside names KESTREL needs. Building the register showed that they had no permitted path for outside lookups at all. The hubs allowed DNS only to the resolvers, not from them. The resolvers now forward allow-listed outside zones to DoD's resolvers over a new rule, `f29-dns-forwarding`, and every other outside name gets no answer.

The register lists 20 forwarded zones, each tied to the rule base rule whose destinations live under it. The check traces every host name in the rule base to a forwarded zone, and fails on a zone with no destination under it. A new outside service therefore needs its zone in the same change as its rule.

The new rule is limited to DNS from the resolvers' address groups to a dynamic list of DoD's resolvers. Four new PPS baseline entries cover DNS over UDP and TCP on both circuits. The PPS baseline check now knows that DNS falls back to TCP, so it accepts both entries for the one application. The system description's F29 flow names the forwarding too.

A local response policy zone answers NXDOMAIN for seven public encrypted resolvers, such as `dns.google` and `cloudflare-dns.com`. That stops a host from resolving one to bypass the Grid, alongside the hubs' block on outbound DNS, DNS over HTTPS, and DNS over TLS. The Grid logs every response policy hit. Malicious-domain feeds belong to DNS Advanced Protection, not to this activity.

Items to confirm on a live system:
- DoD's resolver addresses for KESTREL's circuits, which the register holds as documentation addresses, and the dynamic list that publishes them.
- That the cleartext DNS the forwarding adds is accepted under the CSSP's service agreement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), `outside_names` and `policy_zone`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) and its test | Real, in this repository |
| [The shared rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), rule `f29-dns-forwarding` and dynamic list `dod-resolvers` | Real, in this repository |
| [The PPS baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml), PPS-10 to PPS-13, and [its wiki page](https://github.com/jessestarkey/Kestrel/wiki/Ports-Protocols-and-Services-Matrix) | Real, in this repository |
| [The `dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security) | Real, in this repository |

## How It Was Verified

- The check rejects a destination left unresolvable, a zone forwarded idly, a zone citing a rule that is gone, forwarding to the wrong list, and a private forward address. Its test confirms each.
- The rule base, flow, PPS baseline, and insecure protocol checks pass with the new rule, which the insecure protocol register records as permitted cleartext.
- The `zone_forward`, `zone_rp`, and `record:rpz:cname` objects, and the rule that an empty canonical name answers NXDOMAIN, were read from the Infoblox WAPI 2.13.7 reference.
