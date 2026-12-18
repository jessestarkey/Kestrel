# ID-3.7.4: Constrained-Device Certificate Lifecycle Management

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-3(1) (partial) |

## What Was Done

Aircraft and ground control stations hold certificates from the `aircraft-station` profile, which the PKI already defined. The OT device register now names that profile for both classes, enrolled with the manufacturer's loading tool in a maintenance window. The profile is valid for 730 days and renews 90 days before expiry, which spans three monthly maintenance windows.

AMP Section 3 had said renewal falls in the window 60 days before expiry, which disagreed with the profile. It now states the profile's 90 days, and the check holds the two together. The section also now describes default credential remediation and network identity for the rest of the fleet.

The OT device check fails a certificate class whose profile does not exist, renews outside a maintenance window, is valid for more than two years, or renews with a lead shorter than the window interval.

Items to confirm on a live system:
- That the manufacturer's loading tool enrolls and renews against the issuing authority for the profile.
- The first renewal on a spare aircraft and station.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT device register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-devices.yaml) | Real, in this repository |
| [The OT device check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_devices.py), with its test | Real, in this repository |
| [AMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#3-credential-and-secret-rotation) | Real, in this repository |
| [The certificate profiles](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/certificate-profiles.yaml) and [their renewal](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/pki/renewal.yaml) | Real, in this repository |
| The enrollment record for each spare aircraft and station | Notional, would exist in a live system |

## How It Was Verified

- The OT device check confirms each certificate class uses a profile valid for two years or less, renewed in a maintenance window with a lead longer than the window interval, and that AMP Section 3 states the same values.
- Its test rejects a profile that does not exist and one renewed outside a window.
