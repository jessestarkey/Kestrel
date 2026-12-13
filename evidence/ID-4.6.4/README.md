# ID-4.6.4: Emergency Account Monitoring and Alerting

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-21, on the demo clock |
| Story | [ID-4.6](https://github.com/jessestarkey/Kestrel/issues/160) |
| Issue | [#164](https://github.com/jessestarkey/Kestrel/issues/164) |
| Performed by | The Security Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, through AMP version 2.0 |
| Controls supported | AC-2(12) (partial) |

## What Was Done

Four Splunk detections raise a critical finding on any sign-in or logon by a break-glass account, for the on-call analyst and, through forwarded telemetry, the CSSP. They cover the two cloud accounts, the directory account, a restore mode logon on a domain controller, and the workstation administrator.

The cloud accounts also alert directly through Azure Monitor. A scheduled query on the security workspace's sign-in logs runs every five minutes and emails the Security Team on-call and the CSSP, so losing the data center and Splunk does not silence it. The alternate site's consoles cannot alert Azure Monitor without Azure Arc, which KESTREL does not use. Their logons queue at the alternate site's forwarders, so the custodians call the Security Team before signing in there, as AMP Section 11 now says.

## Artifacts

| Artifact | Kind |
|---|---|
| [The break-glass detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/break-glass.yaml) | Real, in this repository |
| [The direct Azure Monitor alert](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/logging/main.tf) | Real, in this repository |
| [AMP version 2.0](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#11-emergency-access), Section 11 | Real, in this repository |
| The first findings and alerts | Notional, would exist in a live system |

## How It Was Verified

- [The break-glass check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_break_glass.py) fails if an account names a detection that does not exist or does not search for that account, or if the direct alert stops reading the register. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_break_glass.py) breaks both rules.
- The logging root's OpenTofu tests confirm the alert watches both cloud accounts, is critical, fires on any sign-in within five minutes, and cannot be built without the CSSP as a recipient.
- Both run in the Validate infrastructure workflow. The detections' field names are confirmed against the first records.
