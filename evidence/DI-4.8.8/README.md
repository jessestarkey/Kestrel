# DI-4.8.8: IAVM/Security Directive Intake and Compliance Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#271](https://github.com/jessestarkey/Kestrel/issues/271) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-5 (partial) |

## What Was Done

A directive register now records each IAVM notice and tasking order the CSSP relays. Each entry holds its ticket, the affected assets by inventory name, the directive's own compliance date, its status, and each report sent through the CSSP's channel.

A directive that affects nothing KESTREL runs is recorded as not applicable, so the record shows it was assessed. A check fails on an open directive past its date with no extension, a directive met late, an extension without a POA&M item, an asset the inventory lacks, or a directive never reported. Three notional directives are recorded: an IAVA and an IAVB met before their dates, and an IAVT assessed as not applicable.

VPMP Section 6 now names the register, and the compliance report lists each directive's status.

## Artifacts

| Artifact | Kind |
|---|---|
| [The directive register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/directives.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/check_records.py) and its test | Real, in this repository |
| [VPMP Section 6](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#6-security-directive-intake-and-compliance-tracking) | Real, in this repository |
| The IAVM notices and the CSSP's reporting channel | Notional, would exist in a live system |

## How It Was Verified

The record check passes on the register, and its test rejects six broken directive registers on a fixed date.
