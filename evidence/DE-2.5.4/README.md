# DE-2.5.4: Endpoint Protection Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DE-2.5](https://github.com/jessestarkey/Kestrel/issues/1157) |
| Issue | [#1161](https://github.com/jessestarkey/Kestrel/issues/1161) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Defender for Endpoint's detection, quarantine, policy change, tamper, and health events now reach Splunk beside each host's own logs. The earlier endpoint detections read a Defender event stream to an Event Hub that was never built. They were rewritten to read records KESTREL now collects.

- On Windows, the forwarder sends the Defender Antivirus operational log. It carries detections and remediations, real-time protection turned off, configuration changes, tamper protection blocking a change, and failed signature updates.
- On RHEL, the [Defender for Endpoint role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_endpoint) now installs a timer that writes the sensor's health report every 15 minutes. The report covers real-time protection, behavior monitoring, signature state, and tamper protection, and the `endpoint-health` source forwards it.
- The audit rules from Linux System Log Gathering record any change to the sensor's configuration or binaries.

Three detections were rewritten and three added. The [endpoint protection detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) raise malware, a tampering attempt, and failed signature updates. The [host logging detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/host-logging.yaml) raise an unhealthy RHEL sensor, a host whose health report stops for 30 minutes, and a cleared audit log.

## Artifacts

| Artifact | Kind |
|---|---|
| [The health report script](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/files/mdatp-health-report) and [its timer tasks](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/tasks/health_report.yml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the rendered parsing app](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps/kestrel_parsing) | Real, in this repository |
| [The endpoint protection detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) and [the host logging detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/host-logging.yaml) | Real, in this repository |
| The first health reports and Defender events in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms every Windows host group receives the Defender operational log and every RHEL sensor host forwards its health report. It confirms the report hosts are those the Defender for Endpoint onboarding reaches.
- The check's test proves a register with no health report source is rejected. The renderer's check confirms the parsing app's JSON settings for the report match the register.
- Defender's event IDs and the `mdatp health` JSON output were checked against Microsoft's documentation. Each detection's field names are confirmed against the first records each host sends.
