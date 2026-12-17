# NE-3.3.1: Managed DNS Service Selection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-3.3](https://github.com/jessestarkey/Kestrel/issues/450) |
| Issue | [#451](https://github.com/jessestarkey/Kestrel/issues/451) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-22 (partial) |

## What Was Done

The Security Implementation Plan selected Infoblox NIOS for every resolver and Azure DNS for the private zones only. This activity recorded the resulting architecture in a DNS register and made it testable. The register names each Grid member and its role:
1. Two NIOS appliances resolve for the data center, and one resolves for the alternate site.
2. Two NIOS virtual appliances in Platform Prod resolve for the cloud, one in each of two availability zones.
3. The Grid Master holds the public zone as a hidden primary and resolves for no client.

The cloud pair already serves the private zones, since the Platform Prod network is linked to them. KESTREL therefore runs no Azure DNS Private Resolver, and the plan does not depend on its availability in Azure Government.

Recursion answers only KESTREL's own address ranges, and recursive and authoritative roles never share a server. The new `dns_security` Ansible role sets the Grid's recursion, validation, forwarding, and response policy from the register through the Grid Master's WAPI, following the existing `dns_logging` and `nios_banner` roles.

Items to confirm on a live system:
- The role's first run against the Grid Master, including the object references it reads and the restart it requests.
- That every member answers from both availability zones and both sites after the restart.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) and its test | Real, in this repository |
| [The `dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security), its playbook, and its settings test | Real, in this repository |
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| The Grid's member list and DNS properties after the first run | Notional |

## How It Was Verified

- The check confirms that every site has a resolver, that the cloud pair spans two zones, that the hidden primary answers no client, and that recursion is limited to KESTREL's ranges. Its test rejects each of those broken in turn.
- The role's settings test confirms the recursion list and the forwarding members it derives from the register. Ansible-lint passes on the role and playbook.
- The `grid:dns` fields the role sets were read from the Infoblox WAPI 2.13.7 reference.
