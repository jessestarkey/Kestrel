# AP-3.6.1: Fuzz Testing Tool Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AP-3.6](https://github.com/jessestarkey/Kestrel/issues/616) |
| Issue | [#617](https://github.com/jessestarkey/Kestrel/issues/617) |
| Performed by | Mission teams and Data Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-163](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-11(8) (partial) |

## What Was Done

The fuzz register now names five targets across the three surfaces the design names. These are the feedback endpoints' archive reader and image decoders, the partner API's search parser, and each payload vendor's format parser. The harness's language picks its engine: libFuzzer and AFL++ for C and C++, Atheris for Python, and Jazzer for Java.

A shared template fuzzes a changed parser for ten minutes in its merge request. A scheduled campaign then runs for nearly six hours without a pipeline timeout, resuming from the corpus stored in Artifactory and merging its finds back. The fuzzed build carries sanitizer instrumentation and is never pushed to a registry.

The vendor-format parsers are fuzzed only in a new fuzz-campaigns namespace in Platform Dev/Test, whose policies allow no traffic. Their seeds are synthetic samples each payload vendor delivered, so raw vendor data never leaves its zone.

## Artifacts

| Artifact | Kind |
|---|---|
| [The fuzz register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/fuzz.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_fuzz.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_fuzz.py) | Real, in this repository |
| [The fuzz template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/fuzz.gitlab-ci.yml) | Real, in this repository |
| [The fuzz-campaigns namespace](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/namespaces/plat-devtest/fuzz-campaigns.yaml), from [the flow baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/flows.yaml) | Real, in this repository |
| [ASP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#5-release-risk-and-registry-hygiene) | Real, in this repository |
| [The synthetic sample delivery](delivery-synthetic-samples.md) | Notional, would exist in a live system |
| The harnesses and corpora in each owning project | Notional, would exist in a live system |

## How It Was Verified

- The check fails a surface with no target, an engine that cannot instrument its language, and a vendor format fuzzed in CI or from real samples. It also fails an opened namespace, a pushed fuzzed build, and a campaign shorter than three hours.
- The flow check and the namespace generator pass with the new namespace.
