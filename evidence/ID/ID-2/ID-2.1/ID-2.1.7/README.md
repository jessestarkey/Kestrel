# ID-2.1.7: System Use Notification Banner Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-13, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/55) |
| Issue | [#62](https://github.com/jessestarkey/Kestrel/issues/62) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-8 |

## What Was Done

The Standard Mandatory DoD Notice and Consent Banner is held once, in [`dod-notice-and-consent.txt`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/banner/dod-notice-and-consent.txt), taken from the RHEL 9 STIG's check text. Every Entra sign-in policy requires acceptance of a terms of use agreement holding it before access. A Tier 0 administrator created that agreement from the file by hand, because the Entra provider cannot manage one, and its ID is in the root's values.

Windows and RHEL 9 hosts show the banner through their STIG roles, and Windows requires acknowledgment before logon. The firewalls show it at administrative logon through the hubs' Panorama template. The [nios_banner role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/nios_banner) sets it on the Infoblox Grid, keeping every other security setting.

## Artifacts

| Artifact | Kind |
|---|---|
| [The banner text](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/banner/dod-notice-and-consent.txt) | Real, in this repository |
| [The Entra sign-in policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/authentication.tf) and [their tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/authentication.tftest.hcl) | Real, in this repository |
| [The Panorama root](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/panorama/tests/rulebase.tftest.hcl) | Real, in this repository |
| [The Infoblox banner role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/nios_banner) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/nios-banner-settings.yml) | Real, in this repository |
| [The authentication policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_authentication.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_authentication.py) | Real, in this repository |
| [Decision CCB-2027-023](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The terms of use agreement in the tenant, and each user's acceptance record | Notional, would exist in a live system |

## How It Was Verified

- The Entra tests confirm every sign-in policy requires the agreement together with the strength. The Panorama test confirms the firewalls' banner is the DoD text.
- The banner test confirms the Grid gets the DoD text and keeps its access list. The authentication check confirms the text carries the standard wording and every surface names the code that sets it. All run in the Validate infrastructure workflow on every change.
