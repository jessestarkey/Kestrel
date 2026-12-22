# DE-1.3.5: Indicator of Compromise (IOC) Feed Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(24) (partial), SI-5 (partial) |

## What Was Done

The indicator hand-off from Threat Intelligence Analysis and Indicator Hand-Off now has a receiver. The feed script reads the vetted STIX 2.1 bundle the hand-off produces, keeping each indicator's source, confidence, and valid_until. It merges repeats of one observable, keeping the higher confidence and the later expiry.

The feed register sets two tiers. An indicator at 80 or above is blocked at the hub firewalls through a new dynamic list and two deny rules, at the resolvers through the CSSP's local RPZ zone, and at Defender for Endpoint. One from 50 to 79 raises an alert at the endpoint and in Enterprise Security but blocks nothing.

Every indicator retires at the first run after its valid_until passes. An indicator naming a KESTREL address or name never reaches a blocking platform. Enterprise Security takes indicators in its local threat intelligence collections, under the playbook identity, since its documentation says it does not yet read STIX patterns. Whether it accepts a STIX 2.1 upload stays a confirm item under CCB-2027-158.

## Artifacts

| Artifact | Kind |
|---|---|
| [The indicator feed register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ioc-feed.yaml) and [the feed script](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/ioc_feed.py), with its test | Real, in this repository |
| [The rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), the indicator list and its two deny rules, and [the Panorama values](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/kestrel.auto.tfvars) | Real, in this repository |
| [The correlation detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/correlation.yaml), indicator match and feed failure | Real, in this repository |
| A STIX 2.1 upload to Enterprise Security on the live head | Notional, confirmed on a live system |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The feed test runs real vetting output through the feed, and confirms tiers, merging, aging, the protected names, and the endpoint room.
- The check confirms the lowest tier starts where vetting admits, and that both deny rules read the list ahead of every allow rule.
- The network checks still pass with the new list and rules.
