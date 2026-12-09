# CO-1.3.1: Evidence Collection Automation (per control/assessment cycle)

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-30, on the demo clock |
| Story | [CO-1.3](https://github.com/jessestarkey/Kestrel/issues/1574) |
| Issue | [#1575](https://github.com/jessestarkey/Kestrel/issues/1575) |
| Performed by | Security Team, with the Platform Team for the filing job |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mappings are carried by CO-1.3.2 and CO-1.3.4 |

## What Was Done

Every activity already files a record under `evidence/` when its board issue closes. A check holds those records to their sources. Every Done activity has one, each names its board issue and a date on or before the demo clock, and each cycle record names a closed cycle issue. Each control a record supports must be one its outcome claims in the SADD, since the SCTM lists the record as that control's evidence.

After each merge, a filing job writes the changed records and their attachments to the evidence repository. Each is tagged with its activity, outcome, controls, date, and assessment cycle, which the check computes from the continuous monitoring plan. The job runs on the Platform Team runner's workload identity, and files nothing while the check fails.

Run against the 162 existing records, the check found one fault. The DE-2.6.1 record named SI-10, which Edge-Attack-Surface Logging does not claim, so the SCTM listed it as SI-10's only evidence. The record now names AU-12 alone, and SI-10 shows no evidence until the Web Application Firewall outcome files its own.

## Artifacts

| Artifact | Kind |
|---|---|
| [The evidence check](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/test_check.py) | Real, in this repository |
| [The filing script](https://github.com/jessestarkey/Kestrel/blob/main/tools/evidence/file.py) and [the filing job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/evidence-filing.gitlab-ci.yml) | Real, in this repository |
| [The workload identity register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), granting the Platform Team runner append, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_workloads.py) | Real, in this repository |
| [Decision CCB-2027-051](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The storage account, its locked retention policy, and the filing job's runs | Notional |

## How It Was Verified

- The evidence check passes on every record, and its test rejects ten kinds of drift, including a control the outcome does not claim and a cycle record for no closed cycle. Both run in the Validate infrastructure workflow on every change.
- The filing script's dry run, also in the workflow, shows the tags it would write for a record, a cycle record, and an attachment.
- The workload identity check now rejects an evidence grant on any runner but the Platform Team's, and any grant beyond append.
