# AI-4.7.1: Pretrained/Base Model Artifact Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-24, on the demo clock |
| Story | [AI-4.7](https://github.com/jessestarkey/Kestrel/issues/770) |
| Issue | [#771](https://github.com/jessestarkey/Kestrel/issues/771) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-132](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

[The model intake](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_model_intake.py) read every model file by its bytes, since names and declared formats are attacker-controlled. A safetensors file is checked against the format's specification: the header length, a header beginning with a brace, string-only metadata, known types, and offsets that index the whole buffer with no hole or overlap.

A multi-file model is admitted or refused as a whole. A sharded model's index must name the shards present and no others, and archives are read member by member, refusing a link or a path that escapes the archive.

The training template's intake job runs ModelScan on any pickle-backed or HDF5 checkpoint and accepts only exit 0. It converts the checkpoint to safetensors with an unpickler that builds tensors only, admits the result, and attests the scan report to the model by digest.

ModelScan does not read safetensors, so the intake's own format check covers it, and ModelScan covers the formats that run code on load.

Items to confirm on a live system:
- The intake image carries ModelScan, pinned by hash, and its JSON report on the first checkpoint imported, owned by the ML Team, at that import.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model intake](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_intake.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_model_intake.py) | Real, in this repository |
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml), its intake job | Real, in this repository |
| Scan reports and attestations | Notional, would exist in a live system |

## How It Was Verified

- The intake test passes 23 cases. They include a pickle, HDF5 file, PyTorch archive, or NumPy file under a safetensors or metadata name. They also cover each malformed header, a shard the index omits, and archives holding a link, an escaping path, or a hidden pickle.
- ModelScan's exit codes and formats, and the safetensors layout, were checked against their published documentation.
