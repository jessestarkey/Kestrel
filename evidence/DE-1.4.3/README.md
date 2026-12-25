# DE-1.4.3: Hunt Finding-to-Detection-Rule Conversion

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-31, on the demo clock |
| Story | [DE-1.4](https://github.com/jessestarkey/Kestrel/issues/1101) |
| Issue | [#1104](https://github.com/jessestarkey/Kestrel/issues/1104) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-192](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-10 (partial) |

## What Was Done

Each hunt now closes with a conversion. A durable signal becomes a detection rule in the same YAML store as every other rule, so it reaches Enterprise Security only through the detection pipeline. A blind spot becomes a rule or is handed to the open coverage gap that adds its telemetry. Anything else no rule can raise is recorded with the reason, so the backlog does not hunt the same ground again.

The first cycle produced two rules. HUNT-005 found that the directory issued no RC4 service ticket in 90 days, since every service account takes AES-256 only. Its rule raises any RC4 ticket as a downgrade or a lost setting. HUNT-004 found no password-protected archive on any Windows server or workstation. Its rule raises an archive tool run with a password switch, read from each host's process creation events. The correlation register lists both rules with input hunt and the hunt that found each one.

The other four hunts closed without a rule. HUNT-002's blind spot went to GAP-01, which adds the clusters' network policy logs. The Run key hunt is not automatable, since installs write those values too often for a rule to stay within its budget. The remaining two found nothing to convert.

Items to confirm on a live system:
- That the Windows add-on extracts `TicketEncryptionType` from XML-rendered 4769 events and `Process_Command_Line` from 4688 events, as the two rules read them.
- That both rules pass the pipeline's 30-day backtest within the high severity budget.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hunt rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/threat-hunting.yaml), rendered into [the detections app](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/apps/kestrel_detections/default/savedsearches.conf) | Real, in this repository |
| [The correlation register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/correlation.yaml), custom rules with input hunt | Real, in this repository |
| [The hunt register](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/hunts.yaml), conversions, with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/detection/check_hunts.py) and its test | Real, in this repository |
| The rules' first pipeline run | Notional, confirmed on a live system |

## How It Was Verified

- `check_hunts.py` rule (5) fails on a signal with no rule, a rule that is not a Splunk detection, or a rule the correlation register credits to another hunt.
- It also fails on a not-automatable blind spot held by no open gap, a not-automatable conversion with no reason, a finding with no IRP incident, and an open hunt with nothing pending.
- Its test proves each case is rejected, and the Splunk render check confirms the rendered app matches the rules.
