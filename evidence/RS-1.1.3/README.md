# RS-1.1.3: AI/ML Incident Runbook Development

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, with Fleet Operations and the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The ML Team wrote ten AI/ML runbooks, one for each AI incident type in IRP Section 2. They cover training data poisoning, prompt injection, jailbreak abuse, model theft, personal information in model output, adversarial concept drift, AI agent misuse, a tampered or misbehaving edge model, a foundation model compromise on the provider's side, and a lost aircraft. Agent misuse covers scope violation, an approval gate bypass, and unauthorized tool-call chaining, which differ only in their first containment step. Fleet Operations wrote the two aircraft runbooks with the ML Team.

Every AI runbook starts by finding every deployment of the affected model version. The lookup reads the observed version and environment the runtime audit writes to each Assets record, and the fleet's load records for onboard models. Containment is a model action, such as a rollback to the prior certified version, a withdrawal from the registry, taking an endpoint out of traffic, or suspending an agent's identity and ending its sessions. A lost aircraft supersedes its datalink keys fleet-wide and withdraws its model version.

The IRP's AI incident table gained a row for a lost aircraft, since the SADD treats its model and datalink module as exposed. A check now requires exactly one runbook for each type in that table.

Two actions depend on mechanisms other outcomes finish. Withdrawing a model version clears its certification property in Artifactory through a protected job in the model's release project, which is written with that project. Until then, the ML lead asks the Platform Team to clear it through the release runner.

## Artifacts

| Artifact | Kind |
|---|---|
| [The runbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/runbooks.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check.py) and its test | Real, in this repository |
| [The AI/ML Runbooks on the runbooks page](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Runbooks#aiml-runbooks) | Real, in this repository |
| [IRP Section 2's AI incident types](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers) | Real, in this repository |
| The model release project's withdrawal job | Notional, written with the model's release project |

## How It Was Verified

- The response check confirms every AI incident type in IRP Section 2 has exactly one runbook, and every AI runbook's triage finds every deployment of the affected version.
- Its test rejects an incident type with no runbook, a runbook for a type the IRP does not name, and a runbook that skips the deployment lookup.
