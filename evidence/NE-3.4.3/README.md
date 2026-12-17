# NE-3.4.3: Custom DNS for Restricted Resolution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-22 (partial) |

## What Was Done

Each operating site runs its own pair of Grid members, which answer only the site's own zone and the IT/OT DMZ's. The pair takes no recursive query, forwards nothing, and points its root hints only at itself.

Only the site's own clients may query the pair, and the Grid replicates both zones to it, so it keeps answering while the conduit is down. The pair is defined first for the spare stations' bench in Phase 2.

The DNS register sets each pair, and the dns_security role applies it through the Grid Master's WAPI.

Items to confirm on a live system:
- The bench's address range and zone names are reconciled with the IT/OT zones NE-1.6 sets, owned by the Platform Team with Fleet Operations, by 2028-09-30.
- The Grid accepts the custom root setting with the pair as its own root servers, owned by the Platform Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_dns.py) | Real, in this repository |
| [The dns_security role's site tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dns_security/tasks/site.yml) and [its defaults](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/dns_security/defaults/main.yml) | Real, in this repository |
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| The bench pair's configuration and a query log showing outside names refused | Notional, would exist in a live system |

## How It Was Verified

- The DNS check passes, and its test rejects a site with one resolver, clients inside the IT ranges, and a site holding the public or a forwarded zone. Ansible lint passes on the role.
