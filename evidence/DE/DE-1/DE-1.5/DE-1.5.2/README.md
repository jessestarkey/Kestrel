# DE-1.5.2: Decoy System/Honeypot Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-10-22, on the demo clock |
| Story | [DE-1.5](https://github.com/jessestarkey/Kestrel/issues/1105) |
| Issue | [#1107](https://github.com/jessestarkey/Kestrel/issues/1107) |
| Performed by | Security Team, with the Platform Team placing the decoys |
| Approved by | [CCB-2027-190](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-26 (full), in part |

## What Was Done

Decoys now sit where an intruder moving laterally would reach next. Acalvio ShadowPlex runs on premises in the security monitoring segment, under contract C17, after the supply chain lead's assessment. The Deception Center presents 12 decoy hosts, one in each data center segment except the evidence segment. Each decoy has its own reserved address and a persona fitted to its segment, such as a domain controller in Tier 0 or a jump host in the IT/OT DMZ. The evidence segment holds none, since it admits only evidence intake and a decoy there would see no intruder.

Each data lake zone also holds a decoy dataset: its own bucket, named like an archive of the zone's collection. No bucket policy grants it, so every request is refused and still logged. A decoy bucket is not in the storage baselines, the data catalog, or any backup job, and the check fails if any of them names one. As a result, backup jobs and the Data Team's pipelines never touch a decoy.

A decoy cannot be a foothold. The hub firewalls deny the decoy address group as a source ahead of every allow rule, and replies to an intruder's own sessions still pass. No decoy holds a real credential, and its full interaction record stays in the Deception Center for the incident. Each decoy is enrolled in Assets under a new Deception asset type, which the scanners' target lists and the inventory reconciliation exclude.

Having said that, the firewall group and the decoy bucket names are visible to the network and storage administrators. The decoys aim at an intruder, and an insider who reads the configuration can avoid them.

Items to confirm on a live system:
- How ShadowPlex presents a decoy inside each ACI endpoint group, with the supplier's engineer at installation.
- That each decoy address is tagged into the kestrel-decoys group, and that a connection from a decoy is denied at the hub.
- That the scanners' target lists exclude the Deception asset type before the first scan after installation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The deception register](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/deception.yaml), decoys, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/deception/check.py) | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), kestrel-decoys and deny-from-decoys | Real, in this repository |
| [The Assets schema](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/assets-schema.yaml), Deception asset | Real, in this repository |
| [The deception detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/deception.yaml), decoy host and decoy dataset | Real, in this repository |
| [Contract C17](delivery-acalvio-award.md) and the [supplier register entry](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/suppliers.yaml) | Notional delivery, recorded in this repository |
| The Deception Center, its decoys, and the decoy buckets | Notional, would exist in a live system |

## How It Was Verified

- The deception check confirms every data center segment holds a decoy inside its range or records its reason, and every data lake zone holds a decoy dataset that is no real bucket.
- It confirms no file under the backup, catalog, storage, or pipeline paths names a decoy, and that the rule base denies the decoy group before its first allow rule.
- The rule base check and its test pass with the new rule, and the Panorama root's tests confirm the group and rule render.
