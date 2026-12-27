# NE-3.2.4: IDPS Mode Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [NE-3.2](https://github.com/jessestarkey/Kestrel/issues/444) |
| Issue | [#448](https://github.com/jessestarkey/Kestrel/issues/448) |
| Performed by | Security Team (ISSO, Kendra Voss), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-097](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(7) (partial) |

## What Was Done

Each allow rule now takes its intrusion prevention mode from the kind of path it carries, and the Panorama root assigns the matching profile group in code. The register defines four path classes:
1. **Inbound:** a rule from outside or from the DMZ. It blocks.
2. **Circuit:** a rule crossing between the cloud and a site. It blocks.
3. **Outbound:** a rule to outside. It blocks.
4. **East-west:** a rule between two spokes other than the DMZ. It starts in alert.

This places blocking where the SADD requires it, at the DMZ's inbound paths and the circuits. On those paths a critical, high, or medium match drops the session and reports it, with no analyst in the loop. The east-west set carries the same signatures in alert mode until the Security Team understands their behavior between spokes.

Promotion follows CMP Section 11. A path moves to blocking after 30 days without an unexplained false positive, with the Security Team's approval. The register records the date the east-west path entered alert, the 30 day window, and the approver. A check fails once the window passes on the demo clock, unless the board has extended it with a dated decision. A promotion is a one-line change to the register, reviewed as a rule base change.

However, an east-west match is logged rather than stopped until promotion. The serious-match detection raises it in Splunk at high severity, so an analyst treats it as a possible intrusion meanwhile.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), `modes`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_threat_prevention.py) and its test | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf), which picks each rule's group | Real, in this repository |
| The promotion record for the east-west path | Notional, due 30 days after alert mode began |

## How It Was Verified

- The Panorama root's OpenTofu tests confirm the edge, circuit, and outbound rules carry the blocking group, and rules between spokes carry the group the east-west mode names.
- The check's test rejects circuits left in alert, an alert path with no start date, a window longer than 30 days, and a path past its window.
