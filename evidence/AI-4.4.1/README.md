# AI-4.4.1: SAST Tool Integration Into Training Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.4](https://github.com/jessestarkey/Kestrel/issues/761) |
| Issue | [#762](https://github.com/jessestarkey/Kestrel/issues/762) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(1) (partial), SA-15(7) (partial) |

## What Was Done

Every training repository now includes the shared SAST template beside [the training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml), so training code uses the same analyzers and approval policy as other code. [the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) lists the four training repositories.

Neither GitLab SAST analyzer reads notebooks. [The export script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/notebook_export.py) writes each notebook's code cells as Python before SAST runs, turning shell escapes and magics into the calls they make. It refuses a notebook saved with outputs.

Training code is scanned with [a combined rules file](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/training/kestrel-training-rules.yml), built from the secure coding standard's rules and [the training rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/semgrep/ml-training.yml). The training rules catch NumPy and pandas pickle loads, remote model code, Torch Hub loads, network fetches at import, and shell commands or package installs from a notebook.

[The job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py) defines the scanned set as everything a training job may run. It refuses a job whose code lies outside the repository or in a skipped path. It also refuses a command that runs a notebook, pipes a download into a shell, or installs a package.

## Artifacts

| Artifact | Kind |
|---|---|
| [The training template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| [The training rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/semgrep/ml-training.yml), [their Semgrep tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/semgrep/ml-training.py), and [the ruleset build](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/training/build.py) | Real, in this repository |
| [The export script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/notebook_export.py), [the job gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_job_gate.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_job_gate.py) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| The SAST results on the training repositories | Notional, would exist in a live system |

## How It Was Verified

- Semgrep's test mode passes all 30 annotated cases across the coding standard and the training rules.
- The job gate's test decides 24 jobs correctly, refusing notebooks, papermill, a downloaded script, a package install, a code path outside the repository, and a credential in the environment.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) confirm the export and gate run in the template and that both skip the same paths as the shared templates. Its test rejects 35 broken copies.
