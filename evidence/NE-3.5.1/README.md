# NE-3.5.1: Managed DNS Threat Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Every KESTREL resolver now refuses domains Infoblox Threat Defense classifies as malicious, suspicious, or newly observed. The DNS register lists six policy zones in the order the resolvers apply them:

1. A release zone, which lets a released domain resolve.
2. The CSSP's domain indicators, a local zone.
3. Infoblox's base feed of known malicious and compromised domains.
4. Its high and medium risk feeds, which carry suspicious, lookalike, and newly observed domains.
5. Its informational feed of newly observed emergent domains.

The data center and cloud members pull each feed by zone transfer with TSIG over the existing `f29-dns-threat-feed` rule, and the Grid serves it to every recursive member. No query data goes back to Infoblox. Every blocking zone substitutes the sinkhole name, which resolves to an address in the security monitoring segment, so the host that asked stays attributable. The `dns_security` role creates each zone, keeps its policy to the register, and writes and removes releases.

Splunk raises every blocked lookup at high severity and any connection to the sinkhole address as critical. A third detection flags feeds that have stopped updating. A release expires within 30 days, and one on a Tier 0 or DMZ asset needs the ISSM.

Items to confirm on a live system:
- The policy zones' order is applied in Grid Manager, which the WAPI cannot set, owned by the Platform Team, by 2028-11-30.
- Infoblox's base feed covers algorithmically generated domains, since its documentation maps the retired DGA feed to it only for migration, owned by the Security Team, by 2028-11-30.
- The subscription tier includes the high, medium, and informational feeds, owned by the Program Office, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DNS register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/dns.yaml), `threat_defense`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_dns.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_dns.py) | Real, in this repository |
| [The `dns_security` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/dns_security) and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/dns-security-settings.yml) | Real, in this repository |
| [The DNS threat detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/dns-threats.yaml) | Real, in this repository |
| [CMP, Section 12, DNS and Email Authentication Architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#12-dns-and-email-authentication-architecture) | Real, in this repository |
| The feed subscription, its TSIG key, and the Grid's policy zones | Notional, would exist in a live system |

## How It Was Verified

- The DNS check confirms the release zone comes first, every other zone substitutes the sinkhole, every feed is a current Infoblox feed, the sinkhole sits in the monitoring segment, and only members on the feed rule pull feeds. It also checks each release's ticket, length, expiry, and approver.
- Its test proves nine new broken registers are rejected, among them a blocking zone answering NXDOMAIN, a deprecated feed, a lapsed release, and a Tier 0 release without the ISSM.
- The settings test confirms the role's zone structures. The views check confirms the sinkhole detection watches the register's address.
- The WAPI 2.13.7 reference confirms zone_rp's FEED type, SUBSTITUTE policy, substitute_name, external_primaries, and grid_secondaries, and that rpz_priority is read-only. Infoblox's feed pages confirm the current feed names, that the older base, antimalware, ransomware, and DGA feeds no longer sync, and that feeds use TSIG.
