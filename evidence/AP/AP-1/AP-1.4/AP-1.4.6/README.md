# AP-1.4.6: Automated/AI-Assisted Threat Model Generation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-1.4](https://github.com/jessestarkey/Kestrel/issues/494) |
| Issue | [#500](https://github.com/jessestarkey/Kestrel/issues/500) |
| Performed by | Jordan Ellery, PMO ISSE, with Owen Pritchard, Platform Team |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

A generator now drafts a threat model spec for one application from the flow map, which is the program's reviewed data flow definition. It resolves each peer to its library asset and writes a link for every egress and ingress the map allows.

The generator calls no model. It works by rule from definitions the program already reviews, so no design data leaves the boundary and no AI use case is needed.

Each draft lands in the drafts folder and never beside the models. It names no register entry and keeps a TODO in every field the flow map cannot state, such as protocol, sign-in, and data.

The review gate counts a draft as no model until the owning team's champion or the PMO ISSE accepts it. Acceptance records the reviewer and the corrections made, and it leaves no TODO and no unresolved peer.

The first draft covers the partner API, and its three unresolved peers show where the libraries need entries. The threat model register and the existing models were not changed.

Items to confirm on a live system:
- That champions run the generator whenever the flow map adds an application, as the design gate's event trigger.
- That the libraries gain entries for the partner API's unresolved peers before its model is accepted.

## Artifacts

| Artifact | Kind |
|---|---|
| [The draft generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/generate.py) | Real, in this repository |
| [The draft review gate](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/check_drafts.py) | Real, in this repository |
| [The gate test](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/test_check_drafts.py) | Real, in this repository |
| [The partner API draft](https://github.com/jessestarkey/Kestrel/blob/main/tools/threat-models/drafts/partner-api-mt2-prod.yaml) | Real, in this repository |
| [ASP Section 2, generated drafts](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#2-security-requirements-and-threat-modeling) | Real, in this repository |

## How It Was Verified

- The test passes an unreviewed draft and drafts the PMO ISSE or a champion accepted.
- The test refuses a draft that names a register entry, and one accepted by the generator or by someone who is not a champion.
- The test refuses a draft accepted with no correction, with a TODO left, or with an unresolved peer, and a model spec that still carries a draft block.
- The test confirms the generator resolves the analyst assistant, its report index link, and its ingress caller from the flow map.
