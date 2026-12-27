# DI-3.1.1: Architecture Frameworks

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-02-15, on the demo clock |
| Story | [DI-3.1](https://github.com/jessestarkey/Kestrel/issues/220) |
| Issue | [#221](https://github.com/jessestarkey/Kestrel/issues/221) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, through the CMP |
| Controls supported | CM-2 (partial) |

## What Was Done

KESTREL's secure reference architecture is adopted and documented. It is the system description's hub-and-spoke design, built in the cloud from DoD Mission Landing Zone and held to the DoW Zero Trust Reference Architecture. The SADD records how each outcome conforms to it.

The CMP names it as the architecture every baseline is built to, and a change to it is a change to the system description, approved through the CMP.

## Artifacts

| Artifact | Kind |
|---|---|
| [CMP, Section 4, Reference architecture](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [System description, Network Architecture](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| [The SADD](https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/index.md) | Real, in this repository |
| [Decision CCB-2027-003](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The landing zone code builds the same hub, spokes, and routing the system description shows.
