# RS-3.2.1: Network Isolation Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RS-3.2](https://github.com/jessestarkey/Kestrel/issues/1257) |
| Issue | [#1258](https://github.com/jessestarkey/Kestrel/issues/1258) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-166](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial), IR-4(2) (full) |

## What Was Done

Network containment now acts at three points. The hub firewalls hold a quarantine dynamic group, whose deny rules precede every allow rule. The data center fabric gives each segment a quarantine endpoint group. The indicator feed carries an incident's adversary addresses and domains to the firewalls, DNS, and endpoints.

A contained host keeps its logs to security monitoring and its Defender sensor's channel, and it is administered out of band. Every action has a reversal behind the incident lead's release. This also closes a gap, since the existing workload quarantine named a Panorama group that no code built.

Network access control is left out, since it runs only at the operating sites. Traffic within one cloud subnet passes no point a playbook can change, so a quarantine application security group in each spoke is a follow-up.

Items to confirm on a live system:
- That Panorama propagates registered tags to the hub firewalls without a commit.
- That a bare-metal host moves into a microsegmented endpoint group by IP attribute on the leaf ports in use.
- That the APIC security domain and RBAC rules confine the SOAR user to the quarantine groups.

## Artifacts

| Artifact | Kind |
|---|---|
| [The isolation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/isolation.yaml), [its guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/isolation_guard.py), [the incident block](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/incident_block.py), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_isolation.py), with its test | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with the Panorama and ACI roots and their tests | Real, in this repository |
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), the isolation and release playbooks | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), network isolation | Real, in this repository |
| The quarantine group, endpoint groups, and SOAR identities on the live platforms | Notional, would exist in a live system |

## How It Was Verified

- The isolation check passes, and its test rejects 16 broken inputs and confirms 7 guard decisions.
- The incident block reaches the firewall list and the DNS zone in the test, and refuses KESTREL's own addresses and names.
- The Panorama and ACI OpenTofu tests pass, 13 and 8 runs, and the rule base, decryption, and PPSM checks pass.
