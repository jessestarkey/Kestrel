# RS-2.5.2: AI Incident Type Taxonomy and Severity Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

The ten AI incident types in IRP Section 2 now live in the severity model, each mapped to a tier. Each type names its usual severity and the condition that raises it, such as a poisoned model that is fielded or a stolen model that is onboard. Each also names the runbook that answers it and the SADD outcomes or activities that detect it. A lost aircraft is declared by Fleet Operations rather than detected.

The model's tiers for each type give the lowest and highest numbers in the IRP's cell, and the check holds them together. The Security Incidents queue's AI incident type field lists these types, so an AI-flagged record is classified the same way on every shift.

Items to confirm on a live system:
- That the AI incident type field's options in the Security Incidents queue match the model.

## Artifacts

| Artifact | Kind |
|---|---|
| [The severity model](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.yaml), AI types | Real, in this repository |
| [The severity check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_severity.py) | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), AI incident types | Real, in this repository |

## How It Was Verified

- The severity check confirms the types match the IRP's AI table, each cell matches the model's tiers, each runbook answers its type, and each detecting name is a SADD title.
- Its test rejects a type the IRP lacks, a severity differing from the IRP, a dropped condition, the wrong runbook, and an unknown detecting outcome.
