# DI-2.4.4: Maintenance Tool Approval and Control

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-2.4](https://github.com/jessestarkey/Kestrel/issues/214) |
| Issue | [#218](https://github.com/jessestarkey/Kestrel/issues/218) |
| Performed by | IT Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MA-3 (full), MA-3(1) (partial), MA-3(2) (partial), MA-3(3) (full) |

## What Was Done

An approved tool list now governs every maintenance tool used on a KESTREL IT asset. The Security Team approves each entry and reviews it each year. Each entry states its inspection on entry, at the media intake station, and its exit rule.

A tool that can hold program information leaves only sanitized with Blancco, destroyed, never, or under a recorded exemption. KESTREL's maintenance laptops never leave, and failed drives are destroyed on site. A supplier engineer's laptop leaves under an exemption once its escort confirms nothing was copied to it. The check fails on an approval past its year, a tool with no entry inspection, or a vendor tool that holds information and leaves without an exemption.

Fleet tools stay with Maintenance Tool and Diagnostic Equipment Inspection, as the design sets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The approved tool list](https://github.com/jessestarkey/Kestrel/blob/main/infra/maintenance/tools.yaml) | Real, in this repository |
| The media intake station's scan records | Notional, would exist in a live system |

## How It Was Verified

The maintenance check passes, and its test rejects a tool approved by its own team, one past its review, and a vendor laptop that leaves.
