# NE-1.3.2: Insecure Services and Protocols Disabling

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-1.3](https://github.com/jessestarkey/Kestrel/issues/332) |
| Issue | [#334](https://github.com/jessestarkey/Kestrel/issues/334) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(1) (partial) |

## What Was Done

The one insecure protocol found so far is disabled, and the rule base can no longer carry any prohibited protocol. Finding IP-001 showed that the F10 and F43 log forwarding rules allowed the `syslog` App-ID as well as `ssl`. Every sender already uses syslog over TLS, which App-ID identifies as `ssl`, so no traffic had to move first. The `syslog` App-ID was removed from both rules and from the infrastructure exposure class in the intrusion prevention register.

Two checks now hold the change. The insecure protocol check fails on any allow rule that names a prohibited App-ID, unless a registered exception carries it on that rule. The rule base check now admits only `ssl` on the management networks' F43 rule, where it previously admitted `syslog` too.

The register also limits the cleartext the rule base still carries. Each permitted cleartext application names the only rules that may carry it and its reason:
1. HTTP and OCSP on the revocation rule, since DoD PKI publishes signed CRLs and OCSP responses over HTTP.
2. DNS between the resolvers and DoD's resolvers, and on the dev/test and VDI image build rules to the resolvers, since the resolvers support no encrypted transport and validate DNSSEC.
3. NTP to DoD's time servers, which offer no authenticated NTP.
4. ICMP echo from the vulnerability scanners only.

A finding moves to disabled only when its protocol is off and the method that found it no longer finds it. For a rule base finding, that method is the check itself.

The edge's HTTP listeners only redirect to HTTPS, and the hub's inbound rule admits only `ssl`, so plain HTTP from outside is already dropped at the hub. The redirects therefore apply only if a future rule admits port 80.

Items to confirm on a live system:
- That every syslog sender still reaches its forwarder listener after the change, by the log source health detection staying quiet through the first day after deployment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The shared rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), rules `f10-telemetry-to-monitoring` and `f43-management-logs-to-monitoring` | Real, in this repository |
| [The insecure protocol register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml), finding IP-001, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_insecure_protocols.py) | Real, in this repository |
| [The rule base check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_rulebase.py) and [the intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml) | Real, in this repository |
| The Panorama commit that pushed the narrowed rules | Notional |

## How It Was Verified

- The insecure protocol check passes with no prohibited App-ID in any allow rule, and its test rejects cleartext DNS on a rule its entry omits and revocation HTTP with no permitted rule.
- The rule base check and its test, the intrusion prevention check and its test, and the PPS baseline check pass with the narrowed rules.
