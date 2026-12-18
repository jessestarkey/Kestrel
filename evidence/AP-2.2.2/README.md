# AP-2.2.2: Approved Component and Paved-Road Template Catalog

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-2.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-15 (partial), SI-11 (partial) |

## What Was Done

The paved road catalog names the vetted libraries, each pinned to one version under a license the dependency criteria accept, and a template for each language approved for new services. The Python service template is in place. It requires an Entra ID token on every route, validated for issuer, audience, expiry, and an RS256 signature by the tenant's keys. It refuses unknown fields and oversized bodies, verifies TLS 1.3 on outbound calls, and hashes with SHA-384. It logs JSON lines with a correlation ID and answers every error with a generic message and that ID.

Its pipeline includes every gate a fielded service runs, at one signed template release, with the integrity guard first. The Go, Rust, and TypeScript templates are planned for 2028-12-31, once their toolchain images and the front end sign-in pattern exist. The Platform Team reviews the catalog each quarter. ASP Section 3 describes the paved road.

## Artifacts

| Artifact | Kind |
|---|---|
| [`catalog.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/catalog.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/test_check.py) | Real, in this repository |
| [The Python service template](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/python-service/app/main.py) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/paved-road/python-service/tests/test_defaults.py) | Real, in this repository |
| [The Application Security Plan](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, The paved road | Real, in this repository |

## How It Was Verified

- The catalog check passes, with every default wired in and every gate included.
- Its test rejects 16 broken copies, including an unvetted library, a drifted pin, a pipeline without SAST, and a token accepted without an expiry.
- The template's own 14 tests pass in python:3.12-slim against the pinned libraries. They refuse every bad token, an unknown field, an out-of-range value, and an oversized body, and keep error detail out of the response.
