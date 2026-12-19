# AI-4.16.1: Training Job Event Capture and Immutable Logging

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-4.16](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial), AU-9(3) (partial) |

## What Was Done

A new Splunk source collects the training workspace's Azure Machine Learning tables, which the security workspace already exports. The training register maps each event class to its table and to how it is tied to a person.

The submit job's GitLab record names the person behind each run, including scheduled retraining, and Splunk alerts when the workspace runs more jobs than submit jobs started. Splunk hashes every record and copies it to the object-locked archive, and no training administrator holds a Splunk role beyond search.

Items to confirm on a live system:
- The Azure Machine Learning field names in Splunk, owned by the ML Team, on the first training jobs. The column names come from Microsoft's Azure Monitor table reference.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Splunk sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) | Real, in this repository |
| [The training audit detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/training-audit.yaml) | Real, in this repository |
| [The training register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) | Real, in this repository |
| Training job records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- [The training check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) requires every event class to name a collected table and a person, and refuses a training administrator with a Splunk role beyond search. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) rejects each broken copy of the register.
- `render.py --check` shows the rendered Splunk apps match, and the Splunk check passes with the new source.
