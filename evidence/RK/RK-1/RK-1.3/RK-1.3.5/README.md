# RK-1.3.5: Enterprise Risk Posture Dashboard

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [RK-1.3](https://github.com/jessestarkey/Kestrel/issues/1512) |
| Issue | [#1517](https://github.com/jessestarkey/Kestrel/issues/1517) |
| Performed by | Security Team (ISSM) |
| Approved by | Configuration Control Board, [CCB-2027-167](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PM-6 (partial) |

## What Was Done

A risk posture dashboard in Splunk now shows the register by rating band and age and by owner and status. It also shows each open POA&M item against its next milestone date, with the days left or overdue. Its threshold breach panel lists every entry above its tolerance tier, held as treated, accepted, or neither, with any held as neither first.

It reads lookups rendered from the register and the POA&M on every change. The tolerance tier and the breach flag come from the same rule the register report uses, so the dashboard and the Risk Register page cannot disagree. It feeds the leadership posture dashboard's risk panels rather than repeating them, and it is limited to the Security Team's and the CSSP's readers.

## Artifacts

| Artifact | Kind |
|---|---|
| [The risk posture dashboard](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/dashboards/risk-posture.yaml) | Real, in this repository |
| [The risk and POA&M lookups](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/views.py), with the breach flag and the next milestone | Real, in this repository |
| [The views check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_views.py), which now requires each panel | Real, in this repository |
| [The Risk Register page](https://github.com/jessestarkey/Kestrel/wiki/Risk-Register), Section 5 | Real, in this repository |
| The dashboard as the ISSM and the risk owners read it | Notional |

## How It Was Verified

The Splunk render check confirms the rendered app matches its YAML. The views check confirms the dashboard shows the register by band and owner, the POA&M against its milestones, and each breach with how it is held. It also confirms the dashboard is limited to named readers. The existing views test still rejects its 17 broken copies.
