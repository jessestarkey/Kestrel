# DE-2.5.1: VM Monitoring Agents Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [DE-2.5](https://github.com/jessestarkey/Kestrel/issues/1157) |
| Issue | [#1158](https://github.com/jessestarkey/Kestrel/issues/1158) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-117](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-12 (partial) |

## What Was Done

Earlier batches registered host sources and rendered a universal forwarder app for each, but nothing installed a forwarder, and the deployment server never staged those apps. The Platform Team closed both gaps, so log collection is now a property of each host rather than a task after it is built.

The [forwarder role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/splunk_forwarder) installs Splunk Universal Forwarder 9.4.3 from Artifactory, with its checksum verified, and turns on FIPS mode before the first start. Each forwarder phones home to the deployment server under its host name. On RHEL it runs as `splunkfwd` under systemd, and on Windows under the forwarder's least-privileged virtual account, added to Event Log Readers.

- The [RHEL image](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-rhel9.yml) and the [Windows Server image](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-windows-server.yml) run the role unenrolled. The role then clears the forwarder's identity, so each host built from the image enrolls under its own name.
- The [enrollment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-forwarder.yml) reaches every existing server and privileged access workstation group.
- The [Splunk deployment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/deploy-splunk.yml) now stages every forwarded source's app on the deployment server, and the host source app in the indexers' cluster bundle.

The host sources were split by operating system into `windows-hosts`, `linux-hosts`, and `endpoint-health` in the [source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml). The issuing authorities' own app was folded into `windows-hosts`, since two apps reading the same Security log merge on the host. The indexers and heavy forwarders read their own logs through their Splunk instance. The search heads, cluster manager, and deployment server are listed as pending, with the reason, until their data reaches the indexers. VDI desktops wait on their host pools.

## Artifacts

| Artifact | Kind |
|---|---|
| [The forwarder role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/splunk_forwarder) and [the enrollment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/enroll-forwarder.yml) | Real, in this repository |
| [The RHEL image](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-rhel9.yml) and [the Windows Server image](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-windows-server.yml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml) and [the rendered forwarder apps](https://github.com/jessestarkey/Kestrel/tree/main/infra/splunk/apps) | Real, in this repository |
| [The host logging settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/host-logging-settings.yml) | Real, in this repository |
| [CMP, Section 13, Detection and Alert Data Retention](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#13-detection-and-alert-data-retention) | Real, in this repository |
| The deployment server's client list and each forwarder's phone-home record | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check confirms every host group the Defender for Endpoint onboarding reaches also has a forwarder. It also confirms the enrollment playbook reaches every forwarded group and the deployment playbook stages every app.
- The check confirms inputs two sources share on one host agree, and its test proves 63 broken registers are rejected, among them a sensor host with no forwarder.
- The host logging settings test confirms the deployment client's target, that both images leave the forwarder unenrolled, and FIPS mode. ansible-lint passes on every role and playbook.
