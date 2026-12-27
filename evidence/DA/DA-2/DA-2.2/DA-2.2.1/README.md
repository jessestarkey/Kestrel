# DA-2.2.1: Minimum TLS Version/Cipher Suite Enforcement Policy

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-07, on the demo clock |
| Story | [DA-2.2](https://github.com/jessestarkey/Kestrel/issues/1009) |
| Issue | [#1010](https://github.com/jessestarkey/Kestrel/issues/1010) |
| Performed by | The Platform Team, with the ISSM |
| Approved by | Configuration Control Board, decision CCB-2027-055 |
| Controls supported | SC-8(1) (partial) |

## What Was Done

KMP Section 1 sets the floor every data service may negotiate: TLS 1.2 or later, with TLS 1.3 preferred, AES-256-GCM suites with SHA-384, P-384 key exchange, and ECDSA P-384 or RSA-3072 signatures. Exceptions go through the exception process with a compensating measure and an end date. The section now names a review whenever the approved algorithm baseline changes, as well as each year.

A check compares every TLS setting in the repository with the KMP's tables. It covers the edge's suites and listener floors, Splunk's version, suites, and curve, each Istio gateway, the storage, SQL, and Event Hub minimums, and the mesh baseline.

## Artifacts

| Artifact | Kind |
|---|---|
| [KMP Section 1](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan#1-tls-and-algorithm-baselines), version 0.11 | Real, in this repository |
| [The TLS baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_tls.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_check_tls.py) | Real, in this repository |

## How It Was Verified

- The TLS baseline check passes on the repository. Its test breaks eleven settings, one at a time, and each is rejected. Both run in the Validate infrastructure workflow on every change.
- The check reads the permitted suites from the KMP's own table, so a change to the KMP and a setting that no longer matches it fail together.
