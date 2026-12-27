# DI-5.2.1 August 2030 Record: Endpoint Protection on the VDI Session Hosts

> **Notional system.** KESTREL is fictional. This record shows what a record of endpoint protection brought onto running hosts holds. The counts and results are notional.

| Field | Value |
|---|---|
| Answers | PT-2030-01-F02, from the Tern Point penetration test report of 2030-07-19 |
| Performed | 2030-07-22 to 2030-08-14, on the demo clock |
| Performed by | Owen Pritchard, Platform Team lead, with Lena Marsh, Tier 0 administrator |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [Configuration Management Plan](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), with [`harden-vdi.ps1`](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/vdi/harden-vdi.ps1) |

## What Was Running

The registers said the session host pools were not built, so no sensor, antivirus, or execution control applied. In fact the landing zone built the pilot session hosts, and they had served sessions since May 2030. On 2030-07-22 the Platform Team confirmed what ran on each pilot host.

| Control | Found on 2030-07-22 |
|---|---|
| Defender Antivirus | Running with the STIG settings from the image, but not under KESTREL's own preferences |
| Defender for Endpoint | Not onboarded |
| App Control for Business | No policy |
| Splunk universal forwarder | Not installed |

## What Changed

Image 2030.08.1 adds an endpoint package from Artifactory, checked against its SHA-256 sum like the STIG package. The image sets Defender Antivirus in real time with cloud protection and blocks unwanted applications. It applies the servers' App Control base policy in audit mode and installs the forwarder in FIPS mode.

Each session host is non-persistent, so a SYSTEM task runs the Defender for Endpoint onboarding script for non-persistent machines at every boot. The Platform Team rebuilt every pilot session host from image 2030.08.1 on 2030-08-14.

## Results

| Check on 2030-08-14 | Result |
|---|---|
| Every session host shows in the Defender portal as onboarded | Yes |
| The antivirus reports real-time protection on with current signatures | Yes |
| App Control logs audit events from each host | Yes |
| The forwarder is enrolled with the deployment server | Yes, but no events leave the VDI spoke yet |

The forwarders' traffic from the VDI spoke needs a rule base entry, which the board approved under CCB-2027-215 on 2030-08-27, with the rule due 2030-09-17. Until then the host logs stay on each host, and Defender's own alerts reach Splunk through the Defender integration.

## Registers Corrected

`infra/endpoint/coverage.yaml` now shows the session hosts' antivirus and sensor in place, and `execution-control.yaml` shows the class in audit mode like every other class. The program sets the finding's remediation tier in its own record of the report.
