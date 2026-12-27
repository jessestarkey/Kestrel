# AP-2.12.1: Vendor SBOM Ingestion and Validation Process

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [AP-2.12](https://github.com/jessestarkey/Kestrel/issues/549) |
| Issue | [#550](https://github.com/jessestarkey/Kestrel/issues/550) |
| Performed by | Program Office, supply chain lead Nadia Okafor |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-3 and SR-4(4) |

## What Was Done

The supply chain lead commits each supplier SBOM to the supplier deliveries project, whose intake job validates it against the register's acceptance criteria. An SBOM without transitive dependencies, hashes, or package identifiers, or for another version, is rejected.

Accepted SPDX documents are converted to CycloneDX, and each SBOM is recorded against its product and version. Thirteen products have accepted SBOMs, the payload vendors' two included. One Keyfactor SBOM was rejected and replaced, and seven suppliers are asked to deliver by the end of March 2029.

Infoblox cannot yet provide one, so the gap is recorded with its supplier finding and tightened monitoring.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor SBOM register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/sboms.yaml) | Real, in this repository |
| [The intake script](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/sbom_intake.py) | Real, in this repository |
| [The intake job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/vendor-sbom.gitlab-ci.yml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_sboms.py) | Real, in this repository |
| The delivered SBOMs | Notional, in the supplier deliveries project |
| The [ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3, vendor SBOM intake | Real, in this repository |
| The [SCRM Plan](https://github.com/jessestarkey/Kestrel/wiki/Supply-Chain-Risk-Management-Plan), Section 3, SBOM intake | Real, in this repository |

## How It Was Verified

- The register check confirms every executed software contract has a product, every fielded third-party record is in the register, and each accepted SBOM matches the fielded version.
- Its test confirms the intake script rejects a direct-only graph, a missing hash, a missing package URL, an SBOM for another version, and an unsupported format.
