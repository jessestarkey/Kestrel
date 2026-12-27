# NE-2.12.2: PPS Baseline Documentation and Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [NE-2.12](https://github.com/jessestarkey/Kestrel/issues/430) |
| Issue | [#432](https://github.com/jessestarkey/Kestrel/issues/432) |
| Performed by | Security Team (ISSO, Priya Raman), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7(3) (partial) |

## What Was Done

The CMP's appendix named an approved PPS baseline held in Confluence, but no baseline existed. The baseline is now a file in the network directory, beside the rule base it governs, and the matrix on the wiki is generated from it. Each entry names its boundary, direction, protocol and port, flows, CAL category, mitigation, justification, and owning team. The Configuration Control Board approved version 1.0, with the ISSM's concurrence.

A check in the Validate infrastructure workflow keeps the baseline authoritative on every change. It fails on four kinds of drift:
1. An allow rule that reaches outside KESTREL with a service no entry registers at that boundary
2. An entry whose rule is gone, crosses another boundary, or no longer allows its service
3. An encrypted circuit with no entry for its tunnel's protocols
4. A boundary flow in the system description with no entry, exclusion, or pending registration

Its test proves fifteen broken baselines are rejected. The CMP's appendix now points to the matrix and the check. This compares the rule base as written. Comparing the rules deployed and what is actually reachable stays with Boundary Enforcement Validation Against PPSM in Phase 2.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PPS baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ppsm.py) | Real, in this repository |
| [The matrix page](https://github.com/jessestarkey/Kestrel/wiki/Ports-Protocols-and-Services-Matrix), and [its build](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ppsm_wiki.py) | Real, in this repository |
| [The CMP, version 0.23](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), appendix | Real, in this repository |
