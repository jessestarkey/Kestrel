# NE-3.2.3: IDPS Signature Rules Selection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-3.2](https://github.com/jessestarkey/Kestrel/issues/444) |
| Issue | [#447](https://github.com/jessestarkey/Kestrel/issues/447) |
| Performed by | Security Team (ISSO, Kendra Voss), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(1) (partial) |

## What Was Done

The Security Team scoped the signature rule sets to the traffic KESTREL actually carries. The rule base names every application it allows, so the team grouped those 14 applications into four exposure classes: web applications and the partner API over TLS, identity and directory services, infrastructure services, and SSH. Because App-ID matches each signature only to its own application, a firewall evaluates only the signatures for protocols the rule base admits.

Each rule set covers every severity once. The blocking set resets critical, high, and medium matches on both ends and leaves low and informational matches to the vendor's default action. That follows Palo Alto's best practice of cloning the strict profile. The alert set matches the same signatures and only logs them, so promoting a path changes its action and nothing else. The enabled set is recorded in `threat-prevention.yaml`, which is the detection content each boundary is held to.

The selection is event-driven. A check in the Validate infrastructure workflow fails whenever an allow rule names an application outside the four classes. A new protocol cannot reach a firewall until the Security Team decides which rule sets cover it.

Having said that, the classes scope by protocol and severity, not by operating system. PAN-OS profiles filter signatures by severity, category, host, CVE, and vendor ID, and narrowing by platform would mean listing CVEs by hand. The team judged App-ID's matching enough for Phase 1 and leaves narrower exceptions to Signature Fine-Tuning in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_threat_prevention.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_threat_prevention.py) | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf), which builds both rule sets | Real, in this repository |
| Each firewall's installed content version | Notional |

## How It Was Verified

- The check's test proves 13 broken registers are rejected, including an application in no class, a severity left uncovered, and a blocking set that only alerts.
- The rule actions and the profile fields were checked against the PAN-OS provider's schema, and the severity split against Palo Alto's best practice page for security profiles.
