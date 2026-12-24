# AP-5.9.2: RASP Detection and Blocking Policy Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-06-22, on the demo clock |
| Story | [AP-5.9](https://github.com/jessestarkey/Kestrel/issues/670) |
| Issue | [#672](https://github.com/jessestarkey/Kestrel/issues/672) |
| Performed by | Jordan Ellery, PMO ISSE, with Kendra Voss, ISSO |
| Approved by | [CCB-2027-187](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-7(17) (partial) |

## What Was Done

The protection policy states for each detection class whether the agent blocks it, reports it, or suppresses it. It matches the ASP's RASP table row by row.

Every application starts in monitor mode. An application moves to blocking only after 30 days with no unexplained false positive and the Security Team's approval, and the policy records both.

The blocked classes are SQL and command injection, path traversal, unsafe deserialization, expression language injection, and XML external entities. Cross-site scripting, method tampering, and probing are reported without interrupting the request.

No class is suppressed today, and no application has a deviation. A deviation needs an approval and a line in the ASP, and every block and exploited attack reaches Splunk as a security event.

Items to confirm on a live system:
- That the unsafe deserialization and expression language injection rule identifiers match the agent release.
- That the first 30 days of monitoring are reviewed before any promotion.

## Artifacts

| Artifact | Kind |
|---|---|
| [The protection policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/protect-policy.yaml) | Real, in this repository |
| [The Contrast check, rule (7)](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/contrast/check.py) | Real, in this repository |
| [The detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/runtime-protection.yaml) | Real, in this repository |
| [ASP Section 6, RASP policy](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |

## How It Was Verified

- The Contrast check confirms the policy's treatments match the ASP table and that every production application is in it.
- The check refuses a promotion without 30 days or an approval, and a deviation without an ASP mention.
- The rendered manifests set each rule to monitor until an application is promoted.
