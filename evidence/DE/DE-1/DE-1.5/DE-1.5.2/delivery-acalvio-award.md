# Delivery: Contract C17 for Acalvio ShadowPlex

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real award from the program's contracting officer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The program's contracting officer |
| Delivered | Contract C17 with Acalvio for ShadowPlex on premises, licensed per protected subnet (notional) |
| Delivery date | 2029-07-16 |
| Received by | Security Team, with the Platform Team |
| Unblocks | DE-1.5.1, DE-1.5.2, DE-1.5.3 |

## What Was Delivered

The contracting officer executed C17 after the supply chain lead's assessment found no ownership change and no exclusion. The award carries the base and software clauses the contract register lists for a software supplier, including the SBOM delivery KC-10 asks for.

- **Licensing.** Licenses for 40 protected subnets, which covers every data center segment with room for the alternate site.
- **Hosting.** The Deception Center runs in the data center security monitoring segment beside Splunk, so neither its management nor its alerts leave the boundary.
- **Delivery.** The Deception Center and its appliance images come from the supplier's support portal, and each is installed only after its hash matches the supplier's signed release notes.

## What It Allows KESTREL to Build

- The canary credentials and their detections (DE-1.5.1).
- The decoy hosts, the decoy datasets, and the firewall group that isolates them (DE-1.5.2).
- The routing of every trigger to the response (DE-1.5.3).

## Limits and Open Terms

- How ShadowPlex presents a decoy inside an ACI endpoint group is confirmed with the supplier's engineer at installation.
- The Deception Center's own alert export to Splunk needs a source the source register does not yet carry. Until it is added, the detections read the network, directory, vault, and object store records Splunk already receives.
- The supplier's first compliance review is the award's verification. The next review falls due with the yearly sweep.
