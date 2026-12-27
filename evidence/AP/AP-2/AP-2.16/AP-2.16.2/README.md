# AP-2.16.2: Hardening Exception and Waiver Tracking

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [AP-2.16](https://github.com/jessestarkey/Kestrel/issues/563) |
| Issue | [#565](https://github.com/jessestarkey/Kestrel/issues/565) |
| Performed by | PMO ISSE, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-096](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-6 (partial) |

## What Was Done

The hardening waiver register now records every accepted deviation from KESTREL's hardening benchmarks. It holds both kinds: a container check an image or manifest cannot pass, and a binary property a native target cannot carry. Each waiver names one project, one subject, and the rules it waives. It also records the justification, compensating control, owner, residual risk on the risk charter's scale, the board decision that approved it, and its expiry.

A check enforces four conditions on every waiver. First, it rests on an approved board decision and carries that decision's date. Second, it expires no more than a year after that decision. Third, it has not expired on the demo clock. Fourth, a residual risk above Very Low names a Risk Acceptance Process (RK-1.4) record. The gates in AP-2.16.1 and AP-2.2.3 stop honoring a waiver on its expiry date, so an expired waiver fails the next build rather than becoming the real standard. The Security Team reviews the register each quarter, and a waiver that reaches its expiry is decided again rather than extended.

The register holds configuration deviations only. An unfixable vulnerability goes to the accepted vulnerability register under AP-2.5.2 instead.

The register starts with one waiver, HW-001, for the weekly kube-bench job. The job needs the host's process namespace, four read-only host directories, and root to check each node against the CIS AKS Benchmark. The board approved the deviation under CCB-2027-015 with the namespace baseline. The PMO ISSE rated the residual risk Very Low, since the namespace runs nothing else, has no network path, and mounts no token. The waiver expires on 2028-08-25.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hardening waiver register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/waivers.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/check.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/hardening/test_check.py) of broken waivers | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first quarterly review | Notional |

## How It Was Verified

- `python infra/policy/hardening/check.py` passes with HW-001.
- Its test rejects a waiver with no expiry, one past its expiry, and one running more than a year. It also rejects one on an unapproved decision, one with no compensating control, and one above Very Low with no risk acceptance.
- `python infra/pipeline/scripts/test_hardening_gate.py` and `test_binary_hardening.py` confirm both gates honor a live waiver and refuse an expired one or another project's.
