# NE-1.3.3: Compensating Controls Implementation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-1.3](https://github.com/jessestarkey/Kestrel/issues/332) |
| Issue | [#335](https://github.com/jessestarkey/Kestrel/issues/335) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None directly, since it applies the segmentation and transmission protection other outcomes hold |

## What Was Done

KESTREL can now retain an insecure protocol only as a registered exception, and a check holds each exception to its compensating controls. An exception is valid when it meets seven conditions:
1. It retains a protocol the register prohibits.
2. It confines the protocol to one segment in the segment plan.
3. It names the peers the protocol may reach.
4. It carries the protocol in a tunnel, or records why the endpoints cannot carry one.
5. It names the raised monitoring on the protocol.
6. It cites its entries in the PPS baseline, so the annual recertification keeps it visible.
7. It cites the board decision that approved it, and a review date the demo clock has not passed.

An exception also names the rules that carry its protocol, and only those rules may allow its App-IDs. Every other rule still fails the check.

No exception exists today. The payload processing workstation would become the one exception only if the AO re-dates CCSD tailoring action 3. Its entry would then confine its transfer to the reserved ground segment zone and the data lake, as the CMP records.

## Artifacts

| Artifact | Kind |
|---|---|
| [The insecure protocol register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/insecure-protocols.yaml), `exceptions`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_insecure_protocols.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_insecure_protocols.py) | Real, in this repository |
| [CMP, Section 6, Service Restriction and Least Functionality](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#6-service-restriction-and-least-functionality) | Real, in this repository |

## How It Was Verified

- The test accepts a complete sample exception, then rejects it with each condition broken in turn. These are a segment outside the plan, no peers, no tunnel or reason, no monitoring, no PPS entry, no board decision, a passed review date, and a protocol the register does not prohibit.
