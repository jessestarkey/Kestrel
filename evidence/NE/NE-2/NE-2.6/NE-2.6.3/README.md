# NE-2.6.3: WAF Policy Mode

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/394) |
| Issue | [#397](https://github.com/jessestarkey/Kestrel/issues/397) |
| Performed by | Security Team (ISSO, Kendra Voss), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial), SI-10(6) (partial) |

## What Was Done

Every WAF policy now blocks in Prevention mode, and Detection mode is limited to a short tuning stage. The register sets each application's mode. A policy may start in Detection mode only with the date it started, and for at most 30 days. It then moves to Prevention with the Security Team's approval, given by the ISSO Kendra Voss.

Two places enforce the limit. The edge root refuses to build a Detection policy that has no start date. The check compares each start date with the demo clock, and fails once a policy passes its 30 days, unless a board decision extended it. A policy left logging without blocking prevents nothing, so the limit keeps tuning from becoming permanent.

All seven applications are in Prevention mode today. The Phase 2 applications will tune in Detection mode as they come online, since each brings its own request patterns.

## Artifacts

| Artifact | Kind |
|---|---|
| [The WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml), `tuning` and each application's `mode`, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_waf.py) and its test | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), the policy's mode precondition | Real, in this repository |

## How It Was Verified

- The check rejects a Detection policy with no start date, one past its 30 days on the demo clock, an unknown mode, and a tuning window longer than 30 days.
- The edge root's tests confirm each policy's mode and enabled state.
