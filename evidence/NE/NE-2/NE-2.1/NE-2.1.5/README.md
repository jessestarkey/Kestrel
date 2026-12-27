# NE-2.1.5: Routing Protocol and Control Plane Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-06-15, on the demo clock |
| Story | [NE-2.1](https://github.com/jessestarkey/Kestrel/issues/365) |
| Issue | [#370](https://github.com/jessestarkey/Kestrel/issues/370) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SC-7(4) (partial) |

## What Was Done

Every BGP session over the circuits is authenticated, with its secret held in Platform Prod’s Key Vault. Each accepts and advertises only KESTREL’s own ranges, never a default route, and has a maximum-prefix limit.

Route origin authorizations do not apply to KESTREL’s private ranges, and DISA publishes them for the DoD-registered addresses behind the access point. The design records that reason.

## Artifacts

| Artifact | Kind |
|---|---|
| [The circuit and routing design](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/hybrid-connectivity.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check.py), and [the test of broken designs](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check.py) | Real, in this repository |
| [Decision CCB-2027-010](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The firewalls’ BGP configuration, and the session secrets in Key Vault | Notional, would exist in a live system |

## How It Was Verified

- The test confirms that an unauthenticated session, a session accepting another range, a session without a maximum-prefix limit, and a design without a reason for skipping ROAs are each rejected. The checks and tests run in the Validate infrastructure workflow.
