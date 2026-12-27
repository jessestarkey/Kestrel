# AP-2.11.3: Vulnerability Exploitability eXchange (VEX) Statement Production

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-2.11](https://github.com/jessestarkey/Kestrel/issues/544) |
| Issue | [#547](https://github.com/jessestarkey/Kestrel/issues/547) |
| Performed by | Platform Team, with the Security Team and the PMO ISSE for determinations |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no independent claim and does not reopen RA-5 |

## What Was Done

The [VEX register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/statements.yaml) holds KESTREL's exploitability determinations. Each statement is keyed to an image digest, a vulnerability, and a component's package URL, and uses CycloneDX 1.6's states: not affected, exploitable, resolved, or false positive. Not affected needs a CycloneDX justification, and exploitable needs a response and the VULN ticket the VPMP clock runs on. A Security Team analyst or the PMO ISSE decides each one.

In the release tag's pipeline, [the VEX writer](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/vex.py) reads the enrichment record and writes a CycloneDX 1.6 VEX document listing every matched vulnerability. A statement for another digest is never applied, so each release is decided again. A match with no determination is published as in triage. Cosign attaches the document to the image as an attestation of type `https://cyclonedx.org/vex`, and the job uploads it to Dependency-Track so the next correlation shows the decision.

The register starts empty, since no first-party release has been enriched yet. A determination changes no remediation deadline.

## Artifacts

| Artifact | Kind |
|---|---|
| [The VEX register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/statements.yaml), [the writer](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/vex.py), [the check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/check.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/test_check.py) | Real, in this repository |
| [ASP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#3-secure-coding-and-dependency-standards), Exploitability statements | Real, in this repository |
| A release's `vex.cdx.json` attestation in Artifactory, and its analyses in Dependency-Track | Notional, would exist in a live system |

## How It Was Verified

- The check holds every statement to a unique ID, a digest, a package URL, a CycloneDX state with its justification or response, a named decider, and a date not after the demo clock. It also confirms the SBOM template attests and uploads the document, and the ASP names the register.
- The test confirms the writer applies only same-digest statements and lists every match. It also confirms the check refuses 14 broken copies, such as not affected with no justification and a statement keyed to a tag.
- The CycloneDX states, justifications, and responses come from the CycloneDX 1.6 JSON schema, and the attestation type from Cosign 2.5.0's predicate options.
