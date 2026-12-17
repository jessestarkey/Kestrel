# ID-2.1.6: OT/Legacy Authentication Compensating Controls

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations for the stations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-2(1) (partial), IA-2(2) (partial) |

## What Was Done

The OT authentication register lists the nine ground segment components the system description names. The ground control stations and the IT/OT DMZ take phishing-resistant authentication.

The other seven cannot, so each carries named compensating controls. Their local accounts sit in the KESTREL-GroundSegment safe, the zone design and the IT/OT DMZ limit what each can reach, and each site's physical controls cover the rest.

Splunk raises every checkout from the ground segment safe, and raises a checkout with no reason as high. AMP Section 2 points to the register and its check.

Items to confirm on a live system:
- CyberArk's CEF events carry the safe in cs2 and the reason in msg, owned by the Security Team, by 2028-09-30.
- Fleet Operations confirms each component's local accounts are onboarded to the safe on the spares, owned by Fleet Operations, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The OT authentication register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/ot-authentication.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_ot_authentication.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_ot_authentication.py) | Real, in this repository |
| [The privileged access safes](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) | Real, in this repository |
| [The ground segment checkout detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/ot-authentication.yaml) | Real, in this repository |
| [AMP, Section 2](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |
| The safe's checkout records at the spares bench | Notional, would exist in a live system |

## How It Was Verified

- The OT authentication check passes, and its test rejects seven broken registers. The privileged access check and the authentication check pass with the changed safe and AMP text.
