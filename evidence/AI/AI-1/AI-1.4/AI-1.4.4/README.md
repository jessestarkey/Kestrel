# AI-1.4.4: New Component Request Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-11, on the demo clock |
| Story | [AI-1.4](https://github.com/jessestarkey/Kestrel/issues/704) |
| Issue | [#708](https://github.com/jessestarkey/Kestrel/issues/708) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-135](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial) |

## What Was Done

A team now asks for a new component through the service desk with a fixed set of fields, including why the use case needs it. The ML Team lead reviews it within five business days, and the board decides within its ten. An approved component enters the catalog, the allow-list, and each dependent AI-BOM entry in one change.

The first request, AICR-2028-001, asked for the prompt injection classifier model behind LLM Guard for the coding agent's memory. It was returned for its ModelScan result and its injection detection results, which the guardrail criteria require.

## Artifacts

| Artifact | Kind |
|---|---|
| [The request log](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/catalog.yaml) | Real, in this repository |
| [AISP Section 2](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |
| The Jira Service Management request | Notional, would exist in a live system |

## How It Was Verified

- The catalog check fails if a request lacks a required field, if the ML Team lead reviewed it late, or if an approved request has no board-approved entry. It also fails if a component is refused twice without a review of its category's criteria.
