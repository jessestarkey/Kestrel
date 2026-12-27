# GV-5.12.1: Provider Authorization Verification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. The providers’ authorizations and dates are a notional sample.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.12](https://github.com/jessestarkey/Kestrel/issues/1497) |
| Issue | [#1498](https://github.com/jessestarkey/Kestrel/issues/1498) |
| Performed by | ISSM |
| Approved by | AO, through the authorization decision |
| Controls supported | SA-9 (partial), CA-6(2) (partial) |

## What Was Done

The ISSM confirmed that each of KESTREL’s nine providers holds a current authorization before KESTREL inherits from it. The Provider Authorization Register records each one, with its basis, dates, and evidence.

The register also tracks seven things KESTREL’s design needs a provider to confirm. Four are confirmed, including Application Gateway’s private deployment, which NE-2.2 waited on, and the VM-Series offer, which met decision CCB-2027-011’s condition. Three remain open: the GPU size and quota, modified content filtering, and Defender for AI Services.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register), generated from [`providers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) | Notional sample, filed here to show its content |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/check.py), [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/wiki.py) | Real, in this repository |
| [Decision CCB-2027-012](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log), recording the met condition | Real, in this repository |
| Each provider’s authorization letter or status record, from eMASS or its compliance portal | Notional, would exist in a live system |

## How It Was Verified

- The check confirms every provider the SCTM cites is in the register, and every authorization is current and unexpired on the demo clock.
- It also confirms every open item has an owner and a needed-by date, and every item blocks a real outcome. Its test rejects eight broken registers. The check, its test, and the page comparison run in the Validate infrastructure workflow.
