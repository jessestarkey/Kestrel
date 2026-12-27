# DI-3.2.4 July 2030 Extract: Weekly kube-bench Results for Each Node Pool Since 2030-01-01

> **Notional system.** KESTREL is fictional. This record shows what a dated extract of node benchmark results from a compliance store holds. Every run and count in the extract is notional.

| Field | Value |
|---|---|
| Answers | POAM-2030-011, milestone 2, due 2030-07-15, from ASR-2030-01-F13 Revision 1 |
| Extracted | 2030-07-11, on the demo clock |
| Performed by | Owen Pritchard, Platform Team lead |
| Reported to | Marcus Oyelaran, ISSM |
| Source | The compliance status store, surface `containers`, under [`infra/compliance/schedule.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/compliance/schedule.yaml) |
| Extract | [`kube-bench-extract-2030-07.csv`](kube-bench-extract-2030-07.csv) |

## What Was Extracted

The kube-bench CronJob runs at 03:00 each Monday on every node of every cluster, as `infra/kubernetes/baseline/kube-bench.yaml` schedules it. Each run's JSON reaches the compliance store through `status.py`, keyed to the cluster and its node pool. The Platform Team lead queried the store on 2030-07-11 for every result dated from 2030-01-01 to 2030-07-10.

The extract holds one row for each node pool and each week. Each row gives the run time, the benchmark, the counts, and the store's own record key, so an ISSO can trace every row back to the store.

| Measure | Count |
|---|---|
| Weeks, the Mondays from 2030-01-07 to 2030-07-08 | 27 |
| Clusters | 16 |
| Node pools | 33 |
| Rows | 891 |
| Rows with a failed check | 0 |
| Runs that waited for a rerun the next day | 2 |

## What the Rows Show

Every node pool reported in every week, so no week of the first half of 2030 lacks a result. Each run checked 30 node controls of the CIS AKS Benchmark, with 26 passing and 4 marked for manual review. The four manual checks are the same in every run, and the cluster baseline answers them in its own design.

Two Monday runs did not finish because their pools were mid-upgrade. Each reran the next day and passed: `aks-ml-devtest-stage` apps on 2030-03-05, and `aks-mt2-prod` apps on 2030-05-14. The extract shows each of the two runs on its rerun date.

## Result

The extract is filed with its date, so the weekly node benchmark from 2030-01-01 no longer rests on the reconstructed March review. Milestone 2 of POAM-2030-011 is therefore met on 2030-07-11, four days early. Tomás Herrera verifies the item against this extract under milestone 3.
