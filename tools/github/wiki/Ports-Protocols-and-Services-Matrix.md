> **Notional system.** KESTREL is fictional. This page stands in for the approved ports, protocols, and services baseline in KESTREL's self-hosted Confluence, and for its registration in the DoD PPSM Registry. The registry record and the Category Assurance List entries are notional.

# KESTREL Ports, Protocols, and Services Matrix (PPSM)

This matrix lists every port, protocol, and service that crosses a KESTREL boundary, with its justification, its Category Assurance List category, and its approver. It is the approved baseline the Configuration Management Plan names, and the record of what KESTREL registered in the DoD PPSM Registry under DoDI 8551.01.

**NIST Control Mapping:** CM-7(3) (partial) and SI-4(22) (partial), held through NE-2.12.

*Traces to NE-2.12.1, NE-2.12.2, NE-2.12.3, and NE-2.12.4.*

---

## Document Control

| Field | Value |
|---|---|
| Baseline Version | 1.1 |
| Approved By | Configuration Control Board, with the ISSM's concurrence, decision CCB-2027-127 |
| Registered | 2028-03-01, in the NIPRNet PPSM Registry, by Priya Raman, ISSO, for the Security Team |
| Classification / Handling | Notional, Unclassified |

**How it is kept.** The page is generated from [`ppsm.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml). A [check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ppsm.py) in the Validate infrastructure workflow ties it to the firewall rule base and the circuits on every change. Every allow rule that reaches outside KESTREL needs an entry for each service it allows, at each boundary it crosses, and an entry whose rule is gone fails the check. A service the Category Assurance List restricts or bans cannot be approved. A new crossing is registered in the PPSM Registry before its rule merges, through the same merge request.

**What is deployed and what is reachable.** Two further comparisons catch a crossing the repository does not show. First, the nightly [network drift job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/network-drift.gitlab-ci.yml) reads the rule base as Panorama returns it, and [a validator](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm_validate.py) fails the job on any deployed rule that crosses a boundary with a service no entry registers. Second, a [Splunk detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ppsm-reachability.yaml) raises any session the hubs allowed across a boundary on a direction, transport, and port this matrix does not list. Its lookup is generated from this baseline, so the two never disagree. From outside, the attack surface service reports any service on KESTREL's public addresses that the matrix does not register inbound.

---

## Matrix

### Boundary Cloud Access Point

| Entry | Service | Protocol / Port | Direction | Flows | CAL category | Mitigation | Justification | Owner |
|---|---|---|---|---|---|---|---|---|
| PPS-01 | HTTPS | TCP 443 | Inbound | F7, F14, F15, F17, F37, F38, F40, F44 | Permitted with mitigation | TLS 1.2 or 1.3 under the KMP's TLS baseline, terminated at the DMZ edge and its WAF, never at a workload | Every user session reaches KESTREL only through the DMZ's edge services and VDI brokers, with CAC, ECA, or partner PKI credentials | Platform Team |
| PPS-03 | HTTPS | TCP 443 | Outbound | F12, F13, F29, F30 | Permitted with mitigation | Only to named URL categories or the owners' published address lists, with Threat Prevention and URL filtering at the cloud hub | Package and advisory pulls, exposure monitoring findings, the Microsoft 365 DoD tenant, the DNS threat feed, and the cross domain gateway's sessions with the enterprise solution | Platform Team |
| PPS-04 | HTTP, for certificate revocation | TCP 80 | Outbound | F29 | Permitted with mitigation | Only to crl.disa.mil and ocsp.disa.mil, whose responses are signed, with no other content allowed | DoD PKI publishes its CRLs and OCSP responses over HTTP, and the cloud's services check revocation against them | Platform Team |
| PPS-10 | DNS | UDP 53 | Outbound | F29 | Permitted with mitigation | Only from the resolvers to DISA's published DoD resolvers, only for the allow-listed names in infra/network/dns.yaml, with DNSSEC validation at every resolver | The cloud's resolvers forward the outside names KESTREL needs, such as its package sources and revocation servers, to DoD's resolvers | Platform Team |
| PPS-11 | DNS, TCP fallback | TCP 53 | Outbound | F29 | Permitted with mitigation | Only from the resolvers to DISA's published DoD resolvers, only for the allow-listed names, with DNSSEC validation at every resolver | Signed responses too large for UDP fall back to TCP | Platform Team |

### DISA's internet access points

| Entry | Service | Protocol / Port | Direction | Flows | CAL category | Mitigation | Justification | Owner |
|---|---|---|---|---|---|---|---|---|
| PPS-02 | HTTPS | TCP 443 | Inbound | F7, F14, F15, F17, F37, F38, F40, F44 | Permitted with mitigation | The same TLS baseline, and only the DMZ edge and VDI broker listeners are exposed | Partners, the performer, vendors, and the parent organization reach the DMZ from the internet, so the same listener is registered at DISA's internet access points | Platform Team |

### Data center hub's egress to DISN

| Entry | Service | Protocol / Port | Direction | Flows | CAL category | Mitigation | Justification | Owner |
|---|---|---|---|---|---|---|---|---|
| PPS-05 | HTTPS | TCP 443 | Outbound | F11, F29, F31 | Permitted with mitigation | Only to the owners' published address lists, with TLS under the KMP's baseline and inspection at the data center hub | Telemetry and incident reports to the CSSP and its indicators back, the Microsoft 365 DoD tenant, the DNS threat feed, and paging | Security Team |
| PPS-14 | Splunk forwarding over TLS | TCP 9997 | Outbound | F11 | Permitted with mitigation | Only from the security monitoring segment to the CSSP's published addresses, with TLS under the KMP's baseline and the receiver's certificate verified | Every indexer forwards a copy of every index to the CSSP's receiver, which keeps it under the service agreement | Security Team |
| PPS-06 | HTTP, for certificate revocation | TCP 80 | Outbound | F29 | Permitted with mitigation | Only to crl.disa.mil and ocsp.disa.mil, whose responses are signed, with no other content allowed | The data center's services and the PKI check revocation against DoD PKI's CRLs and OCSP responders | Platform Team |
| PPS-07 | NTP | UDP 123 | Outbound | F29 | Permitted with mitigation | Only from the time segment to the two named DoD servers, never from any other host | The data center's time servers take time from the two DoD stratum 1 servers, and every other KESTREL host takes time from them | Platform Team |
| PPS-12 | DNS | UDP 53 | Outbound | F29 | Permitted with mitigation | Only from the resolvers to DISA's published DoD resolvers, only for the allow-listed names, with DNSSEC validation at every resolver | The data center's resolvers forward the outside names KESTREL needs to DoD's resolvers | Platform Team |
| PPS-13 | DNS, TCP fallback | TCP 53 | Outbound | F29 | Permitted with mitigation | Only from the resolvers to DISA's published DoD resolvers, only for the allow-listed names, with DNSSEC validation at every resolver | Signed responses too large for UDP fall back to TCP | Platform Team |

### Dedicated circuits over DISN

| Entry | Service | Protocol / Port | Direction | Flows | CAL category | Mitigation | Justification | Owner |
|---|---|---|---|---|---|---|---|---|
| PPS-08 | IKEv2 | UDP 500 | Both | Circuits dc-a, dc-b, alt-a | Permitted | None needed | Each circuit carries an IPsec tunnel between the firewalls, since ExpressRoute private peering is not encrypted | Platform Team |
| PPS-09 | IPsec ESP | IP 50 | Both | Circuits dc-a, dc-b, alt-a | Permitted | None needed | Every flow between the sites and the cloud rides these tunnels, under the CNSA tunnel profile in hybrid-connectivity.yaml | Platform Team |

## Crossings With Nothing to Register

| Flow | Why |
|---|---|
| F28 | Government media carried by hand to the data center's media intake station, with no network connection |

## Pending Registrations

| Flow | What is needed | Owner | Needed by |
|---|---|---|---|
| F33 | Each operating site's backhaul to the IT/OT DMZ, an encrypted tunnel over a DISN transport using IKE and ESP under the circuits' CNSA profile, as ot-zones.yaml names them. It is registered with each site's DISN transport before the first conduit carries traffic. | Fleet Operations | 2030-09-30 |

## Periodic Review

The Security Team recertifies every entry each year with its owning team's stakeholder. For each entry, the stakeholder confirms three things: the service is still required, it still meets its CAL category's mitigation, and its approval is current. An entry that fails any of them is retired from the baseline, with its rule, in the same merge request as the cycle's record. Each record is a file in [`ppsm-recertification/`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm-recertification), and the check fails on an entry kept without all three confirmations or retired but still present. The last recertification point is 2030-02-25, and the next cycle is due by 2031-02-25. A new, changed, or retired crossing still updates the registration and this baseline when it happens.
