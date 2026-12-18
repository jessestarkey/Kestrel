# NE-2.10.6: CDS Accreditation and Periodic Reassessment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.10](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since accreditation is assessment evidence for the solution, kept in the traceability artifact |

## What Was Done

The provider accredits the solution and reaccredits it on its own cycle. KESTREL tracks that accreditation in the provider register, where it expires on 2029-02-20. The provider's assessor reviewed KESTREL's flows as a configuration change and confirmed the reaccreditation is under way.

Each year the ISSM reassesses KESTREL's own side. The reassessment confirms the provider's current accreditation and Baseline List entry, the release rules as loaded, and the gateway's subnet separation. The first is due 2029-03-31. If the reaccreditation letter has not arrived by then, transfers stop.

The gateway's interface sits alone in its own DMZ subnet. The check confirms that only the two rules in the interconnection agreement reach it, one to the solution's low side and one to the feedback endpoints.

Items to confirm on a live system:
- The provider's reaccreditation letter, owned by the Security Team (ISSM), by 2029-02-20.

## Artifacts

| Artifact | Kind |
|---|---|
| [The cross domain register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/cds.yaml) | Real, in this repository |
| [The cross domain check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check_cds.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/test_check_cds.py) | Real, in this repository |
| [The provider register](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) and [the interconnection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml) | Real, in this repository |
| [The reassessment delivery](delivery-reassessment.md) | Notional |

## How It Was Verified

- The cross domain check fails if the provider's accreditation has expired against the demo clock.
- It fails if KESTREL's reassessment is not annual or not due within 15 months.
- It fails if any rule beyond the agreement's two reaches the gateway's subnet, and its test adds one to prove it.
