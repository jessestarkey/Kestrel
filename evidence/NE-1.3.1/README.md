# NE-1.3.1: Insecure Protocol Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-1.3](https://github.com/jessestarkey/Kestrel/issues/332) |
| Issue | [#333](https://github.com/jessestarkey/Kestrel/issues/333) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(1) (partial) |

## What Was Done

KESTREL now keeps an insecure protocol register, and three methods search for the protocols it prohibits from Phase 1. The register names ten prohibited protocols, from Telnet, FTP, and TFTP to SMBv1, unsigned LDAP, and TLS below 1.2. Each row records the App-IDs the firewalls know it by, its secure replacement, and the methods that find it.

The three Phase 1 methods work from different sides. First, a Splunk detection searches the hubs' traffic logs each hour for every prohibited App-ID. It raises a finding whether the session was allowed or denied, since a denied session still shows a host trying to speak the protocol. Second, ACAS's credentialed scans report listening cleartext services and legacy TLS versions. Third, the register reviews every application the shared rule base allows, and a check repeats that review on every change.

Two protocols cannot be found from the network. The firewalls see signed and unsigned LDAP as one application, so the domain controllers' unsigned bind events find unsigned LDAP. That row names the domain controllers' baseline under the Identity focus area as its owner. SMBv1 is found by ACAS and the Windows host baseline until the Security Team confirms whether App-ID separates SMB versions.

The first review found one insecure protocol in the rule base. The F10 and F43 log forwarding rules allowed the `syslog` App-ID alongside `ssl`, although every sender uses TLS. Cleartext syslog could therefore have reached the forwarders' TLS ports. The register records it as finding IP-001, which NE-1.3.2 closed.

Later methods are recorded with their phases. Corelight sensors join in Phase 2, the hubs' decryption logs record TLS versions once decryption policy rules govern the traffic, and the Guardian sensors watch the ground segment passively from Phase 3.

Items to confirm on a live system:
- Each App-ID name the register and the detection use, on Panorama's application browser, since Applipedia could not be read when the register was written.
- Whether App-ID carries SMB versions as sub-applications of `ms-ds-smb`. If it does, the SMBv1 row gains its App-ID and the scanning rules name only the newer versions.
- The `app`, `rule`, and `dvc_name` fields in `pan:traffic` records from the Palo Alto add-on.

## Artifacts

| Artifact | Kind |
|---|---|
| [The insecure protocol register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_insecure_protocols.py) and its test | Real, in this repository |
| [The insecure protocol detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/insecure-protocols.yaml) | Real, in this repository |
| [CMP, Section 6, Service Restriction and Least Functionality](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#6-service-restriction-and-least-functionality) | Real, in this repository |
| The first ACAS scan's service and TLS version results, and the detection's first week of findings | Notional |

## How It Was Verified

- The check confirms every prohibited protocol has a replacement and a defined method, that a protocol with no App-ID is found some other way, and that the detection searches for every prohibited App-ID. Its test rejects 20 broken copies of the register.
- The Splunk check confirms the detection's severity, security domain, suppression, and drilldown.
- Palo Alto's decryption documentation was read to confirm that decryption logs record the TLS version, and that sessions under a no-decrypt rule are logged only when a decryption policy rule governs them. That is why TLS version discovery from the hubs waits for Phase 2.
