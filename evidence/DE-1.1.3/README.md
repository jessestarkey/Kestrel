# DE-1.1.3: Addressing Detection Gaps

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [DE-1.1](https://github.com/jessestarkey/Kestrel/issues/1083) |
| Issue | [#1086](https://github.com/jessestarkey/Kestrel/issues/1086) |
| Performed by | Security Team, with the ML Team and the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-174](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4 (partial) |

## What Was Done

Every technique the coverage review left uncovered now belongs to one open gap with an owner, a due date, and a closure. The coverage statement holds eight gaps. Six are open and hold the 27 techniques still uncovered, and two are closed.

- **Closed by existing rules.** The AI gateway rules built in batch 16 now count as partial coverage of three ATLAS techniques. Sustained limit exhaustion raises bulk extraction through the inference API (AML.T0024 and AML.T0024.002), and calls from principals the gateway does not admit raise unauthorized inference access (AML.T0040).
- **Custom rules.** Four gaps close with rules the Security Team writes over records KESTREL already collects: the logged prompts, the agent tool-call records, the model serving records, and the retrieval corpus writes.
- **A telemetry source.** Instance metadata access from a pod (T1552.005) never crosses a flow log, so its gap adds the clusters' network policy logs as a source first.
- **A new product.** Four prompt attack techniques wait on Defender for AI Services. The native detection register now lists that gap under the held service, so turning the service on closes it.

No gap is accepted, so none enters the risk register. The quarterly review counts are recorded as a new review entry dated when the board meets, alongside the 2028-12-12 counts.

Items to confirm on a live system:
- That the clusters' network policy logs record a pod's connection to the instance metadata endpoint, before GAP-01's rule is written.

## Artifacts

| Artifact | Kind |
|---|---|
| [The coverage statement](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/coverage.yaml), gaps section, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_coverage.py), with its test | Real, in this repository |
| [The native detection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/native.yaml), the held AI service's gap | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), detection gaps | Real, in this repository |

## How It Was Verified

- The check fails on an uncovered technique in no open gap or in two, an open gap past its due date, or a closed gap whose technique is still uncovered.
- It also fails on a gap owned by no KESTREL team, an unknown closure, a new-product gap whose service is not held, and an acceptance with no risk register entry.
- Its test proves each of those eight cases is rejected.
