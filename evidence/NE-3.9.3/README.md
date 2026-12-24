# NE-3.9.3: Spoofing/Jamming Alerting and Operator Notification

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-05-22, on the demo clock |
| Story | [NE-3.9](https://github.com/jessestarkey/Kestrel/issues/473) |
| Issue | [#476](https://github.com/jessestarkey/Kestrel/issues/476) |
| Performed by | Fleet Operations, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-184](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-4(5) (partial) |

## What Was Done

A PNT indicator now reaches the operator and the Security Team at once, and nothing acts on its own. The station's console alarm is the operator's first notice, naming the aircraft, the indicator, and its value. Three Splunk detections raise the same indicators to the fleet operations watch every minute, carrying each deviating metric and its value. The watch shows on the site's operations console and pages the Security Team's on-call analyst. A fourth detection raises a station that stops sending its time records, so a silent station is not read as a quiet sky.

No KESTREL system commands a receiver, an antenna, or a navigation system. Every rule is read-only, and its records sit in the ot index, so SOAR takes no action. The only contingency system is the aircraft's degraded-navigation mode, which its own navigation filter enters by itself. Five bench cases validate the indicators and that mode before the first site flies under this monitoring. Interference is injected by cable into the spare receiver inside a shielded enclosure and is never radiated. The results are recorded once Fleet Operations runs the cases on the spares.

Items to confirm on a live system:
- That the station's console alarm fires on the indicators the register names.
- Bench cases PNT-01 to PNT-05, run by Fleet Operations on the spares before the first site flies under this monitoring.

## Artifacts

| Artifact | Kind |
|---|---|
| [The PNT detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/pnt.yaml) | Real, in this repository |
| [The PNT register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/pnt.yaml), alerting and bench cases, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_pnt.py), with its test | Real, in this repository |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning), PNT integrity monitoring | Real, in this repository |
| The bench case results | Notional, recorded when the cases run |

## How It Was Verified

- The check confirms every detection the register names is in the PNT file, and every rule in that file is named.
- It confirms each one goes to the fleet watch, reads the ot index, and writes nothing, and that no automated action is recorded.
- It confirms each bench case has a unique ID on registered devices and that the contingency case exists.
- Its test rejects an automated response, a detection that writes, a detection routed elsewhere, and a contingency case that does not exist.
