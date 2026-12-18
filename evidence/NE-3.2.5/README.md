# NE-3.2.5: Signature Fine-Tuning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSO, Kendra Voss), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(1) (partial) |

## What Was Done

Signature tuning now has a register, a code path, and a quarterly review. A signature that fires on known-good behavior is narrowed in the intrusion prevention register, under `tuning`. Each narrowing exempts the hosts of named rule base address objects from one signature in one rule set. The Panorama root writes it as a threat exception on that rule set's vulnerability or anti-spyware profile, keeping the signature's action for every other address.

The check holds each narrowing to three conditions:
1. It exempts named address objects of at most 32 hosts each, never every address or a whole spoke.
2. It names the signature, the alerts that showed the behavior is known-good, its approver, and the date it was decided.
3. Its own review date has not passed on the demo clock.

The Security Team reviews every narrowing each quarter and files the review under `infra/network/tuning-reviews/`, from a template. The check fails once the latest review is more than 92 days old, or the first review, due 2028-12-31, passes unfiled. No signature has needed narrowing yet, since the east-west paths have carried no mission traffic.

Having said that, tuning never promotes a path. The east-west path's alert window still ends on 2028-10-31 under CCB-2027-097, before the first quarterly review falls due, so its promotion review cannot wait for that cycle.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intrusion prevention register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/threat-prevention.yaml), `tuning`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_threat_prevention.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_check_threat_prevention.py) | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [The quarterly review template](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/tuning-reviews/TEMPLATE.yaml) | Real, in this repository |
| [CMP, Section 11, Traffic Inspection Tuning](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |
| The first quarterly review record | Notional, due 2028-12-31 |

## How It Was Verified

- The Panorama root's OpenTofu tests confirm each profile carries exactly the narrowings the register names for it.
- The provider's schema for panos 2.x confirms the threat_exception attribute, its default action, and its exempt_ip list.
- The check's test proves eight new broken registers are rejected, among them a narrowing for every address, one for a whole spoke, one past its review, and an overdue quarterly review.
