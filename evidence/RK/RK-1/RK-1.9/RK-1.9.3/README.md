# RK-1.9.3: Emerging Tech Risk Findings Integration into Risk Register

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RK-1.9](https://github.com/jessestarkey/Kestrel/issues/1538) |
| Issue | [#1541](https://github.com/jessestarkey/Kestrel/issues/1541) |
| Performed by | Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

Each material exposure from an assessment now enters the risk register through the emerging-technology route, scored the same way. An exposure is material when rated Moderate or above, or left as a gap. Five entries, RISK-2029-101 to RISK-2029-105, carry the gaps for the model generation and the tool servers, and the two terminal exposures.

The three gap entries for pending technologies stay open, each owned by a named person and treated by avoidance until the design answer exists. The two terminal entries are closed with the steering committee's reasoning rather than deleted, since the question returns when a terminal with operator-controlled updates is offered.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml), entries RISK-2029-101 to RISK-2029-105 | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_emerging.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_emerging.py) | Real, in this repository |
| [The Risk Register page](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), regenerated with the new entries | Real, in this repository |

## How It Was Verified

The check confirms each material exposure names an entry from the right route with the same score and controls, and that every entry on the route traces back. The register check passes with 16 entries. The test rejects a material exposure with no entry, an entry scored differently, and a declined technology whose entry stays open.
