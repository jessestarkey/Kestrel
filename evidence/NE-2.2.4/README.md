# NE-2.2.4: Internal Connection Review and Termination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-29, on the demo clock |
| Story | [NE-2.2](https://github.com/jessestarkey/Kestrel/issues/371) |
| Issue | [#375](https://github.com/jessestarkey/Kestrel/issues/375) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CA-9 (partial) |

## What Was Done

Each service’s owner reviews its connections every quarter, with the Platform Team, and ends any that no longer carries a documented flow. The register records each review date, and each ended connection with its date and reason.

The first cycle is its own board issue, [#1629](https://github.com/jessestarkey/Kestrel/issues/1629), due 2027-10-20. The check fails once a service goes a quarter without review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service integration register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/service-integration.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_services.py), and [the test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_services.py) | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection) | Real, in this repository |
| The first cycle issue, [#1629](https://github.com/jessestarkey/Kestrel/issues/1629), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |

## How It Was Verified

- The test confirms a stale review and an ended connection without a reason are each rejected. They run in the Validate infrastructure workflow.
