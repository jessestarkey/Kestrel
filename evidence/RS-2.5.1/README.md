# RS-2.5.1: Severity Scoring Model Definition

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

Severity is now an explicit function with a tested implementation. The model takes four inputs, each setting a floor. They are what happened to the asset given its mission criticality, the data at risk, the incident's scope, and any effect on an aircraft. The most severe floor wins. An incident reaching more than one owning team, or the identity provider, is at least severity 2.

Confidence is a separate term. An unconfirmed detection scores one level lower until confirmed, so a high-impact guess is not paged like a high-impact certainty. Any responder may raise a severity, and only the incident lead may lower one, with the reason in a required field.

The severity tool computes the result, and the Splunk SOAR step that declares an incident runs it as a custom function. The record keeps every input and floor. An asset with no criticality tag counts as mission-essential, as enrichment already records it.

The check scores each statement in IRP Section 2's severity table as a confirmed incident and fails if the model lands anywhere else. The table and the model therefore cannot drift apart.

Items to confirm on a live system:
- That SOAR's declare step writes the inputs and the computed severity to the record's fields.

## Artifacts

| Artifact | Kind |
|---|---|
| [The severity model](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.yaml) | Real, in this repository |
| [The severity tool](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/severity.py), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_severity.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_check_severity.py) | Real, in this repository |
| [IRP Section 2](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers), severity | Real, in this repository |

## How It Was Verified

- The severity check confirms every floor is a tier, the compromise floors name the criticality register's ratings, and every IRP table statement scores at its row.
- Its test confirms seven scores, refuses unknown inputs and an analyst lowering a severity, and rejects twelve broken copies, including a model that disagrees with the IRP.
