# GV-5.12.3: Provider Authorization Status Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. The providers’ authorizations and dates are a notional sample.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-07-22, on the demo clock |
| Story | [GV-5.12](https://github.com/jessestarkey/Kestrel/issues/1497) |
| Issue | [#1500](https://github.com/jessestarkey/Kestrel/issues/1500) |
| Performed by | ISSM |
| Approved by | AO, through the authorization decision |
| Controls supported | SA-9 (partial), CA-6(2) (partial) |

## What Was Done

The ISSM re-verifies every provider each quarter and records the date in the register. A provider changing its authorization, scope, or responsibility matrix brings the check forward.

The first cycle is its own board issue, [#1628](https://github.com/jessestarkey/Kestrel/issues/1628), due 2027-10-07. The register check fails once any provider goes a quarter without verification, so a missed cycle stops the Validate infrastructure workflow.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Provider Authorization Register](https://github.com/jessestarkey/Kestrel/wiki/Provider-Authorization-Register), generated from [`providers.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/providers.yaml) | Notional sample, filed here to show its content |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/check.py), [its test of broken registers](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited/wiki.py) | Real, in this repository |
| The first cycle issue, [#1628](https://github.com/jessestarkey/Kestrel/issues/1628), created by [`tools/github/recurring.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/github/recurring.py) | Real, in this repository |

## How It Was Verified

- The test confirms a provider not verified in the last quarter is rejected. The check, its test, and the page comparison run in the Validate infrastructure workflow.
