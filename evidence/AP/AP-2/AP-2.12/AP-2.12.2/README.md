# AP-2.12.2: Vendor SBOM Vulnerability Correlation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [AP-2.12](https://github.com/jessestarkey/Kestrel/issues/549) |
| Issue | [#551](https://github.com/jessestarkey/Kestrel/issues/551) |
| Performed by | Program Office, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since correlation consumes vulnerability data rather than scanning |

## What Was Done

Each accepted SBOM loads into Dependency-Track as a fielded vendor project with the VPMP tags its intake record gives. Dependency-Track correlates it daily, and the ticket rule for fielded projects opens a VULN ticket for each new finding.

A vendor finding takes the same tier and deadline as a first-party one. A finding tiered at 14 days or less also gets a supplier action, asking for a fix date or an exploitability statement.

## Artifacts

| Artifact | Kind |
|---|---|
| [The intake job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/vendor-sbom.gitlab-ci.yml) | Real, in this repository |
| [The tag script](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/vendor_tags.py) | Real, in this repository |
| [The supplier action list](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/supplier_actions.py) | Real, in this repository |
| [The Dependency-Track settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/settings.yaml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_sboms.py) | Real, in this repository |

## How It Was Verified

- The register check confirms the intake account may only upload and read, and that the template tags each project fielded and vendor, which the ticket rule reads.
- Its test confirms a material vendor finding needs a supplier action and that an asked ticket is not asked again.
