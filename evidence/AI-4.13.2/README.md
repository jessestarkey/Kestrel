# AI-4.13.2: Environment Hash Verification at Training Run Start

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.13](https://github.com/jessestarkey/Kestrel/issues/788) |
| Issue | [#790](https://github.com/jessestarkey/Kestrel/issues/790) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(1) (partial) |

## What Was Done

At run start, the entry point hashes the assembled environment: the image digest, the Python version, every installed distribution with its RECORD file, the accelerator driver, and the CUDA version. It also checks every installed file against its RECORD, so a side-loaded wheel or an overlaid file shows as a difference.

The hash is compared with the pipeline's baseline, which sits under the definitions directory. The signed definition manifest now covers JSON files, so the baseline is signed and verified with the job definitions.

A mismatch halts the run before its code starts, exit 71, rather than recording the difference and going on. The verified hash goes in the run record, which the AI-BOM reads.

Items to confirm on a live system:
- The baseline recorded on the first cluster stays stable across that cluster's nodes, owned by the ML Team, on the first cluster.

## Artifacts

| Artifact | Kind |
|---|---|
| [The environment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_env.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_env.py) | Real, in this repository |
| [The entry point](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_entrypoint.py) | Real, in this repository |
| [The definition script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_definition.py) | Real, in this repository |

## How It Was Verified

- The environment test halts on a changed driver, another image, a side-loaded wheel, a package whose files were replaced, and a file that differs from its RECORD.
- It confirms a run on a changed environment halts before the code runs and records no hash.
- The definition test passes its 15 cases with JSON baselines in the manifest.
