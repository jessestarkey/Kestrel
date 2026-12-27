# NE-2.2.2: Service Communication Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-29, on the demo clock |
| Story | [NE-2.2](https://github.com/jessestarkey/Kestrel/issues/371) |
| Issue | [#373](https://github.com/jessestarkey/Kestrel/issues/373) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-7 (partial) |

## What Was Done

Each service’s connections out of its spoke are recorded with their ports and the data flows they carry. The check found nine of them that the shared rule base did not allow, so seven rules were added, each traced to its flows.

Users’ sessions to the service desk had no documented flow, so F40 was added to the system description to record them.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service integration register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-integration.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_services.py), and [the test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_services.py) | Real, in this repository |
| [The shared rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with the seven rules this work added | Real, in this repository |
| [The system description’s data flows](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md#data-flows), with F40 | Real, in this repository |
| [Decision CCB-2027-013](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The register check confirms every service sits in a subnet its spoke has, every delegation matches the spoke file, and every connection out of a spoke names its ports and documented flows. It also confirms the shared rule base allows each connection for those flows. Its test rejects eight broken registers.
- Against the rule base as it stood before this work, the check reports the nine unallowed connections. They run in the Validate infrastructure workflow.
