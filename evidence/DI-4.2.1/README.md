# DI-4.2.1: Service Restriction Policy Framework

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-4.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7 (partial) |

## What Was Done

The CMP's least functionality rule now has one authoritative policy, `infra/network/service-restriction.yaml`. It denies every service by default and lists what each of twelve asset types may offer, from domain controllers to fleet devices. It takes the prohibited protocols from the insecure protocol list, so no asset type may offer one.

Three permitted services share a port with a prohibited one. These are SMB 3 and SMBv1 on 445, LDAP and unsigned LDAP on 389, and SNMPv3 and SNMP v1 and v2c on 161. Each says how the two are told apart, such as SMBv1 removed from the image.

A new check fails a policy that is not default deny, a prohibited protocol offered, a shared port without its distinction, or a malformed port. Its test rejects 14 broken copies. CMP Section 6 now links the policy as the authoritative standard, and the CMP's baseline list records it.

Items to confirm on a live system:
- That each host firewall ruleset matches its asset type, which the host baselines enforce.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service restriction policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-restriction.yaml) | Real, in this repository |
| [The service restriction check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_service_restriction.py), with its test | Real, in this repository |
| [CMP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| [The insecure protocol list](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml) | Real, in this repository |
| [The CMP baseline list](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/baselines.yaml) | Real, in this repository |

## How It Was Verified

- The service restriction check confirms the policy denies by default, offers no prohibited protocol, and distinguishes each shared port.
- Its test rejects an allow-by-default policy, an offered Telnet, and a shared port with no distinction.
