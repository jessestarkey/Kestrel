# DE-1.4.2: Cross-Source Hunt Execution

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-31, on the demo clock |
| Story | [DE-1.4](https://github.com/jessestarkey/Kestrel/issues/1101) |
| Issue | [#1103](https://github.com/jessestarkey/Kestrel/issues/1103) |
| Performed by | Security Team, with the ML Team, the Platform Team, the Tier 0 administrators, and the CSSP |
| Approved by | Configuration Control Board, [CCB-2027-192](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-10 (partial) |

## What Was Done

The first monthly hunt cycle ran six hypotheses from the top of the backlog, and each hunt is recorded in the hunt register. Four ran in Splunk Enterprise Security, over the agent tool-call records, the spokes' traffic analytics and the cluster audit log, the Entra ID audit and risk records, and the domain controllers' Kerberos events. Two ran in Defender XDR advanced hunting over the endpoints, which Advanced Threat Hunting records. Each record names its queries, the sources it searched, its window, its result, and a summary. The queries are kept under `infra/detection/hunts/` and `infra/endpoint/queries/`.

No hunt found adversary activity, so none was handed to the IRP. Two found durable signals that became detection rules, and one confirmed a blind spot. Traffic analytics and the cluster audit log cannot show a pod reaching the instance metadata endpoint, which GAP-01 already holds. The ground segment hypothesis waits for the fleet's sources, and the next cycle falls due by 2030-01-31. The ISSM reviewed each closure.

Items to confirm on a live system:
- That the tool-call records' `parameters` and `tool_result` fields carry object identifiers in the form the agent argument query extracts.
- That the cluster audit log and traffic analytics records reach Splunk with the field names the metadata query reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hunt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/hunts.yaml), hunts, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_hunts.py) and its test | Real, in this repository |
| [The enterprise hunt queries](https://github.com/jessestarkey/Kestrel/tree/main/infra/detection/hunts) | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), threat hunting | Real, in this repository |
| The first cycle's query results | Notional |

## How It Was Verified

- `check_hunts.py` rule (4) fails on a hunt of an open hypothesis, one on the wrong layer, or a window past its layer's limit.
- It also fails on a missing query, or one reading an index or table the hunt did not record. A source neither searched nor skipped with its reason fails it, as do an unconfigured source and a hunted hypothesis with no hunt.
- Rule (1) holds the next cycle within 31 days of the latest hunt. Its test proves each case is rejected.
