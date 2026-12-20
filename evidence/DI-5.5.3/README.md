# DI-5.5.3: Device Response

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

Every onboarded host now carries a device group tag, KESTREL-T0, KESTREL-PROD, or KESTREL-NONPROD, which the defender_endpoint role writes to the registry on Windows and to the managed settings file on RHEL. The response baseline ranks three device groups on those tags, and Ungrouped devices are treated as Tier 0.

The EDR Responders now hold a Defender XDR custom role, KESTREL Endpoint Responder, in place of Entra's Security Operator role. A directory role reaches every device group, Tier 0 included, so the custom role scopes them to Production and Non-Production only. That also closes the interim tamper protection holder the coverage baseline recorded. The Tier 0 Identity Administrators hold a second custom role for the Tier 0 group, from their privileged access workstations.

Device remediation uses live response with a signed library of three scripts, which remove a persistence mechanism or restore a quarantined file, and every script names its incident. Unsigned scripts are off, and every session keeps Microsoft's command log. The hourly response job exports every machine action, and Splunk raises any action on a Tier 0 host by someone other than a Tier 0 administrator.

Items to confirm on a live system:
- The three device groups, their ranks, tags, and automation levels in the DoD tenant's settings.
- The two Defender XDR custom roles, their permissions, and their device group scopes.
- That each library script uploads within the 5 MB limit for US Government clouds and runs under the signed scripts setting.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [The defender_endpoint role](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/defender_endpoint/defaults/main.yml), which sets each host's device group tag | Real, in this repository |
| [The role register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), with the two Defender XDR custom roles, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py) | Real, in this repository |
| [The live response library scripts](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response-scripts) | Real, in this repository |
| [The hourly endpoint response job](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/watch-endpoint-response.yml), [its findings script](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response_actions.py), and [its detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-response.yaml) | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Appendix | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
| The device groups and custom roles in the DoD tenant | Notional |
