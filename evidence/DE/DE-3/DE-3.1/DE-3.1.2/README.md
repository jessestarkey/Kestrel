# DE-3.1.2: Data Source Connections

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-02, on the demo clock |
| Story | [DE-3.1](https://github.com/jessestarkey/Kestrel/issues/1177) |
| Issue | [#1179](https://github.com/jessestarkey/Kestrel/issues/1179) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AU-6(3) (full), AU-12(1) (partial) |

## What Was Done

The source register names every source class the logging outcomes DE-2.1 to DE-2.8 produce, 19 in all. Each names its path into Splunk, its index, what parses it onto the Common Information Model, and the CIM data models its records must fill. A vendor's own add-on parses its product's records, and KESTREL's own sourcetypes are parsed by the kestrel_parsing app.

A connection counts as done only when a search of its data models returns its records with their entity fields filled. 16 of the 19 are configured. StorageGRID's audit logs wait on the storage baselines, the ground segment's on the fleet, and the management controllers' on a path from the out-of-band networks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py), [the Splunk apps it writes](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps), and [the deployment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/deploy-splunk.yml) | Real, in this repository |
| [The platform check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check.py) and [its test of broken setups](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check.py) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| [Decision CCB-2027-020](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each connection's data model search, run when it is configured | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every logging outcome has a source, and every source lands in a defined index with a parser and CIM data models. It also confirms every index holds a source, and the HSM source matches the hsm_audit role.
- Its test rejects a logging outcome with no source, an undefined index, a source with no data models, a data model outside the CIM, an own sourcetype with no parsing, and a mismatched HSM index. They run in the Validate infrastructure workflow.
