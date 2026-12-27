# AP-2.5.2: Scan-Gate Threshold Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-11-17, on the demo clock |
| Story | [AP-2.5](https://github.com/jessestarkey/Kestrel/issues/522) |
| Issue | [#524](https://github.com/jessestarkey/Kestrel/issues/524) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | None, since the outcome's mapping is carried by AP-2.5.1 |

## What Was Done

The [container gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/container_gate.py) refuses an image with any Critical or High finding that the accepted vulnerability register does not cover, the ASP's threshold. Signing waits for the gate, so a failing image is never signed, and admission refuses an unsigned image.

An unfixable vulnerability is accepted for one image and one CVE, with an approved decision and an expiry at most a year away, rather than by lowering the threshold, and none is accepted today. The image reaches Artifactory before the scan, since the scanner pulls it from there, so a failing image sits unsigned in the registry rather than being kept out, as decision CCB-2027-043 accepts.

## Artifacts

| Artifact | Kind |
|---|---|
| [The container gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/container_gate.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_container_gate.py), and [the real scan report it is tested on](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/fixtures/alpine-3.18.0.json) | Real, in this repository |
| [The accepted vulnerability register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/vulnerability-exceptions.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_container_scanning.py) | Real, in this repository |
| [Decision CCB-2027-043](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| A failed gate in a pipeline log | Notional, would exist in a live system |

## How It Was Verified

- GitLab's container scanning analyzer, version 8.7.2 with Trivy 0.76.0, scanned alpine:3.18.0 and found 49 vulnerabilities, 3 Critical and 6 High. The gate refuses that report, passes it once only Medium and Low findings remain, and passes it when every finding is accepted. It refuses it again when one acceptance is missing, past its date, or for another image.
- The container scanning check confirms the threshold matches the ASP, every acceptance is well formed, the template wires the gate before signing, and Xray watches every image repository. Its test rejects six bad registers, such as an acceptance that runs more than a year.
