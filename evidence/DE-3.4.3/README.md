# DE-3.4.3: Custom NTP Servers

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-03, on the demo clock |
| Story | [DE-3.4](https://github.com/jessestarkey/Kestrel/issues/1193) |
| Issue | [#1196](https://github.com/jessestarkey/Kestrel/issues/1196) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-109](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-45(1) (full), SC-45(2) (full) |

## What Was Done

KESTREL now runs its own stratum 1 time servers, one at each site. Both are SyncServer S650 appliances disciplined by GNSS, each with an oscillator that carries time through a loss of GNSS. The data center's server compares itself against the two DoD servers assigned in [the delivery record](delivery-dod-time.md). The alternate site's server compares itself against the data center's.

The two servers are the primary and the secondary. Because they sit at different sites, they share no power feed and no network path, which is the separation SC-45(2) asks of a secondary source. Every client names both.

Three network changes carry them. First, a new rule, f19-time-between-sites, carries NTP from both sites to both servers inside the site-to-site IPsec tunnels. Second, the system description's F19 now names time among its contents. Third, the insecure protocol register lists the new rule among those allowed to carry plain NTP, with the reason. The f29-time rule to DoD's servers, and its PPSM entry, were already in place.

The network devices, the management controllers, and the ground segment are not yet set. The register records each with its owner and when it joins, and the check fails an open class without them.

Items to confirm on a live system:
- Each appliance's settings, from its web interface, when it is installed.

## Artifacts

| Artifact | Kind |
|---|---|
| [The time register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/time.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_time.py) and its test | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), f19-time-between-sites and the alt-time address | Real, in this repository |
| [The insecure protocol register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml) | Real, in this repository |
| [The DoD time service delivery record](delivery-dod-time.md) | Notional |
| The appliances' configuration exports | Notional, would exist in a live system |

## How It Was Verified

- The time check confirms two GNSS servers at different sites, each inside its segment and address object, one compared against DoD's service through the f29-time rule alone, and the site-to-site rule reaching both.
- Its test rejects 16 broken registers, among them both servers at one site, a server outside its segment, a server with no GNSS reference, and no NTP between the sites.
- The rule base, segment, insecure protocol, and PPSM checks pass with the new rule.
