# NE-2.6.2: WAF Policy Configurations and Custom Rules

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [NE-2.6](https://github.com/jessestarkey/Kestrel/issues/394) |
| Issue | [#396](https://github.com/jessestarkey/Kestrel/issues/396) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-102](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-10 (partial), SI-10(6) (partial) |

## What Was Done

Every application's WAF policy now carries the shared managed rule set and request settings, and three custom rules of its own. The managed rule set scores each request against the OWASP rule classes, such as SQL injection and cross-site scripting. A request scoring 5 or more is blocked.

The request settings make sure nothing passes partly inspected. Each policy inspects every request body up to 128 KB, refuses any larger body, and refuses uploads over 100 MB. These are Microsoft's defaults, and no KESTREL application needs more.

Each policy's custom rules come from the register:
1. A method rule refuses every HTTP method the application's clients do not use. No application accepts TRACE or CONNECT, and the partner interface accepts only GET and POST.
2. An administration path rule refuses Confluence's `/admin/` and the service desk's `/secure/admin/` paths from outside, after decoding and lowercasing the path. Administrators reach those pages from the VDI pools and the privileged access workstations.
3. A rate rule limits each client address to the application's own requests per minute, as the edge's application list sets.

Items to confirm on a live system:
- The administration paths of the deployed Confluence and Jira Service Management versions, and that no user function sits under them.
- That every client works with its method list, from the first week of WAF logs in Splunk.

## Artifacts

| Artifact | Kind |
|---|---|
| [The WAF register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/waf.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_waf.py) and its test | Real, in this repository |
| [The edge root](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/edge/main.tf), `azurerm_web_application_firewall_policy.app`, with its OpenTofu tests | Real, in this repository |
| [CMP, Section 10, Boundary and API Protection](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#10-boundary-and-api-protection), and the appendix entry for WAF Rule Set / Policy Configuration | Real, in this repository |

## How It Was Verified

- The edge root's tests confirm every policy carries the rule set, inspects and enforces body size, accepts only its application's methods, and blocks its administration paths.
- The check rejects inspection or enforcement turned off, a body limit over the inspection limit, an upload limit over the gateway maximum, TRACE, an empty method list, and a blocked path without its leading slash.
- The policy settings, their defaults and limits, and the custom rule match variables and transforms were read from Microsoft's Application Gateway WAF documentation and the azurerm 4.x provider schema.
