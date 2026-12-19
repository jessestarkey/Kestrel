# DI-5.4.5: Custom Network Indicators

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(24) (partial) |

## What Was Done

The indicator register now holds network indicators beside the file ones: single public addresses, domains, and URLs from the CSSP, DC3, or the Security Team. They load into Defender for Endpoint with the same job and the same rules for source, approval, and expiry. A test address in TEST-NET-3 and a test domain under `.invalid` prove the path without pointing anywhere real.

The two operating systems treat a network indicator in different ways. On Windows, network protection in block mode and SmartScreen in Edge block the connection, which DI-5.2.3 turned on. On RHEL, Microsoft states that network protection does not yet block connections, so an indicator only raises an alert there. The hub firewalls' threat prevention and the DNS resolvers' filtering carry the block on the network, and the indicator detection tells the analyst to confirm it.

Microsoft's documentation sets three limits, and the indicator check enforces each of them. First, an address indicator is one address, with no CIDR block or range. Second, an internal address cannot be an indicator in Defender for Endpoint. Third, the tenant holds 15,000 indicators at most, across file and network indicators together. The detection raises a high finding in Splunk on every hit.

Items to confirm on a live system:
- That address, domain, and URL indicators are available in the DoD tenant, and that the test domain is blocked on a Windows host and alerted on a RHEL host.

## Artifacts

| Artifact | Kind |
|---|---|
| [The indicator register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/indicators.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_indicators.py), with its test | Real, in this repository |
| [The load playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/load-indicators.yml) | Real, in this repository |
| [The indicator detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-indicators.yaml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The network indicators in the tenant, and the first test block | Notional, would exist in a live system |

## How It Was Verified

- The indicator check rejects an internal address, an address range, a wildcard domain, a URL without http or https, and an indicator that allows a connection.
- Its test proves each of those, and an indicator from an unknown source or approved by anyone but the Security Team.
