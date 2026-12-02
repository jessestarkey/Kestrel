# DE-3.1.1: SIEM Platform Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-02, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1178](https://github.com/jessestarkey/Kestrel/issues/1178) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-7 (full), AU-7(1) (full) |

## What Was Done

Splunk Enterprise and Enterprise Security run in the data center in FIPS mode. An indexer cluster of three peers keeps three copies of every bucket, two of them searchable, so one indexer can fail without losing data or search. Enterprise Security and the ad hoc search heads join the cluster, and a deployment server manages the forwarders.

Planned volume is 479 GB a day, within 80 percent of the 600 GB license and the indexers' planning capacity of 750 GB. The alternate site's heavy forwarders hold up to 600 GB on disk, three days of the cloud feed and the site's own sources, so collection continues if the data center is lost. Every forwarder waits for acknowledgment and verifies the indexers over TLS 1.2.

The layout lives in one file, and a renderer writes the Splunk apps each tier reads. Secrets go only into each host's local settings, from CyberArk at deployment.

## Artifacts

| Artifact | Kind |
|---|---|
| [The platform file](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/platform.yaml) | Real, in this repository |
| [The renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py), [the Splunk apps it writes](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps), and [the deployment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/deploy-splunk.yml) | Real, in this repository |
| [The platform check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-020](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The cluster's first bundle push, and each tier's running configuration | Notional, would exist in a live system |

## How It Was Verified

- The check confirms volume within the license's headroom and the indexers' capacity, replication and search factors that fit the peers, an alternate site queue of three days, and acknowledged, verified TLS delivery.
- Its test rejects a replication factor past the peers, a queue too small, and forwarders without acknowledgment or certificate checks. The renderer's check confirms the apps match the files. They run in the Validate infrastructure workflow.
