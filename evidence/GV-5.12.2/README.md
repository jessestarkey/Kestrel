# GV-5.12.2: Customer Responsibility Matrix Integration into the SCTM

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. The providers’ authorizations and dates are a notional sample.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.12](https://github.com/jessestarkey/Kestrel/issues/1497) |
| Issue | [#1499](https://github.com/jessestarkey/Kestrel/issues/1499) |
| Performed by | ISSM |
| Approved by | AO, through the authorization decision |
| Controls supported | SA-9 (partial), CA-6(2) (partial) |

## What Was Done

Each provider’s share of an inherited or hybrid control is carried into the SCTM through the provider dispositions, so each row names who holds what. The register records the version of each cloud service’s and service provider’s customer responsibility matrix, and the date it was integrated.

The SCTM shows 49 inherited and 21 hybrid controls, and each traces to a provider in the register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The SCTM’s provider dispositions](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/dispositions.py), and [the SCTM](https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md) that carries them | Real, in this repository |
| [The Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register), generated from [`providers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) | Notional sample, filed here to show its content |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/check.py), [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/wiki.py) | Real, in this repository |
| Each provider’s customer responsibility matrix, as delivered | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every cloud service and service provider the SCTM inherits from has its matrix integrated. The check, its test, and the page comparison run in the Validate infrastructure workflow.
