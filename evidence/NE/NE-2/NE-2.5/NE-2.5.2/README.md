# NE-2.5.2: Application Layer DDoS Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [NE-2.5](https://github.com/jessestarkey/Kestrel/issues/389) |
| Issue | [#391](https://github.com/jessestarkey/Kestrel/issues/391) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-5 |

## What Was Done

Each application's WAF policy now carries a ceiling counted across every client, at least five times its per-client limit. A request flood spread across many addresses is refused, even when each address stays under its own limit.

Application Gateway scales out to ten instances before a flood exhausts it, and the per-client and sign-in limits stay in place.

## Artifacts

| Artifact | Kind |
|---|---|
| [The WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml) | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf) | Real, in this repository |
| [The denial-of-service register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ddos.yaml) | Real, in this repository |
| [The denial-of-service check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_ddos.py) | Real, in this repository |

## How It Was Verified

- The edge tests confirm each application has a ceiling grouped by nothing, at least five times its per-client limit, and that the gateway scales to the register's headroom.
- The denial-of-service test confirms a missing ceiling, one too close to the per-client limit, or one grouped by client is refused.
