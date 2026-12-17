# ID-3.6.4: Secrets Continuous Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IA-5(6) (partial) |

## What Was Done

Splunk now watches how secrets are used. It raises a read by an identity with no grant on the secret, and a read from outside KESTREL's networks, both as high findings.

It also raises a rotated secret its consumer never picked up, so a service still using an old credential is found before the old one is revoked. The grants come from the same lookup the right-sizing detection reads.

Items to confirm on a live system:
- Key Vault's audit records carry the operation, caller, and address columns as the detections read them, owned by the Security Team, by 2028-09-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The secret use detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/secret-use.yaml) | Real, in this repository |
| [The Splunk app build](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py), which writes the grant lookup | Real, in this repository |
| The detections' findings | Notional, would exist in a live system |

## How It Was Verified

- The Splunk check passes with the detections rendered and the grant lookup built.
