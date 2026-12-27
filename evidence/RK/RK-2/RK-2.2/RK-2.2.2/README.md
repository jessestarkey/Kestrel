# RK-2.2.2: Emerging TTP (tactics, techniques, procedures) Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-04-05, on the demo clock |
| Story | [RK-2.2](https://github.com/jessestarkey/Kestrel/issues/1547) |
| Issue | [#1549](https://github.com/jessestarkey/Kestrel/issues/1549) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-173](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-3(3), PM-15 (partial) |

## What Was Done

Each new technique seen in the wild is now mapped against what KESTREL has actually built. The analyst names it by its MITRE ID, records who reported it, and lists the controls it bears on. Its coverage is the status the detection coverage statement gives it, or not-listed when no threat model names it yet. The analyst then judges whether it would succeed today, and says why.

Four techniques are mapped. Indirect prompt injection through planted documents (AML.T0051.001) would succeed today, since no detection over logged prompts raises a planted instruction that gets through the gateway. The ML Team lead recorded it on the existing injection risk, RISK-2028-010, rather than opening a duplicate, and it went to Addressing Detection Gaps. Datalink jamming (Mobile T1464), typosquatted packages (T1195.001), and unsafe model files (AML.T0011.000) are each detected or stopped by what is built. Jamming is not in the coverage statement yet, so it also goes to the next coverage review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The techniques in the threat landscape register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/landscape.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/check_landscape.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/test_check_landscape.py) | Real, in this repository |
| [The update on RISK-2028-010 in the risk register](https://github.com/jessestarkey/Kestrel/blob/main/tools/risk/register.yaml) | Real, in this repository |
| [The Risk Management Program Charter's Section 4](https://github.com/jessestarkey/Kestrel/wiki/Risk-Management-Program-Charter#4-threat-landscape-monitoring-and-reporting) | Real, in this repository |

## How It Was Verified

The check reads the coverage statement, the Splunk detections, the native services, the SCTM, and the risk register. Its test rejects coverage that differs from the statement, a detection that does not exist, and a succeeding technique with no finding or with a finding on a closed entry. It also rejects an uncovered or unlisted technique kept from the gap process, and a register entry on the threat-brief route with no technique behind it.
