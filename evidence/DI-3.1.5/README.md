# DI-3.1.5: Fail-Secure State Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#225](https://github.com/jessestarkey/Kestrel/issues/225) |
| Performed by | Platform Team, with Fleet Operations for the fleet exceptions |
| Approved by | Configuration Control Board, through the CMP |
| Controls supported | SC-24 (full) |

## What Was Done

The CMP defines the state each component class that protects a boundary fails to, and what it keeps for recovery. Firewalls drop traffic and fail over to their peer, and the access proxy and VDI brokers refuse new sessions. Policy decision points deny what they cannot decide, and the cross domain gateway holds files in staging. Workloads fail to start rather than fall back to a stored secret.

Two fleet behaviors fail safe rather than secure, because failing closed would put an aircraft at risk, and the CMP records both as deliberate exceptions. Each behavior is tested before KESTREL relies on it, so components built later are tested as they arrive.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 4, Fail-secure states](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| The `failurePolicy: Fail` setting on the admission webhook, and the deny-by-default plan rules | Real, in this repository |
| [Decision CCB-2027-003](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Failover test records for the cloud hub firewall pair, from stage | Notional, would exist in a live system |

## How It Was Verified

- The definitions cover every boundary component class the SIP names. Components that arrive in later phases, such as the cross domain gateway, are verified when they are built.
