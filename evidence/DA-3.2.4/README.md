# DA-3.2.4: Weak Cryptography Detection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome is unmapped |

## What Was Done

The Security Team extended the weak cryptography detections to the edge and fed every hit back into the inventory.

- **An edge detection.** Application Gateway's access log records the TLS version and suite each client negotiated. A new [detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/weak-cryptography.yaml) flags any session outside the KMP's CNSA suites, by host.
- **Weekly triage.** A [triage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/weak_crypto.py) turns each week's hits into estate scan observations. A hit an open finding names, whose mitigation still describes it, confirms the mitigation. A hit the mitigation no longer describes is drift and sends it for review. Any other hit is new, and becomes a finding in the non-compliance register.
- **Host matching.** A finding's new seen_as field names the hosts the detections report it under. The edge's AES-128 finding now names the edge hosts, so those hits confirm mitigation M1.

The Corelight TLS, SSH, and plaintext detections were already in place from the inventory work, so the detections now cover traffic on the wire and at the edge. They also watch systems the inventory has not reached.

## Artifacts

| Artifact | Kind |
|---|---|
| [The weak cryptography detections](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/weak-cryptography.yaml) | Real, in this repository |
| [The triage script](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/weak_crypto.py) | Real, in this repository |
| [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_weak_crypto.py) | Real, in this repository |
| [The Notional export fixture](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/fixtures/weak-crypto-export.csv) | Real, in this repository |
| [The non-compliance register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.yaml) | Real, in this repository |
| The detections running in Splunk and each weekly export | Notional, would exist in a live system |

## How It Was Verified

- The triage [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_weak_crypto.py) confirms an edge AES-128 hit checks M1, a hit on an unlisted host is new, a changed mitigation is drift, and a closed finding no longer covers a hit. An approved suite logged under its OpenSSL name raises nothing.
- The Splunk renderer wrote the detection, and its check confirms the rendered content is current.
- The Application Gateway access log columns, SslProtocol, SslCipher, Host, and ClientIp, were checked against Microsoft's documentation of the AGWAccessLogs table.
