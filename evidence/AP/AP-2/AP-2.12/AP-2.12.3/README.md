# AP-2.12.3: Vendor VEX Statement Intake and Application

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-11-24, on the demo clock |
| Story | [AP-2.12](https://github.com/jessestarkey/Kestrel/issues/549) |
| Issue | [#552](https://github.com/jessestarkey/Kestrel/issues/552) |
| Performed by | Program Office, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-153](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-3 |

## What Was Done

Each supplier is asked for its VEX statements with its SBOM. The VEX intake applies a statement only when it describes the fielded version and a vulnerability Dependency-Track matched, says not affected with a justification or false positive, and explains itself.

Each applied statement becomes a suppressed analysis naming the supplier, the document, and the supplier's words. Every other statement is refused with its reason, and a finding with no statement stays open.

## Artifacts

| Artifact | Kind |
|---|---|
| [The VEX intake](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/vex_intake.py) | Real, in this repository |
| [The vendor SBOM register](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/sboms.yaml) | Real, in this repository |
| [The intake job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/vendor-sbom.gitlab-ci.yml) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers/check_sboms.py) | Real, in this repository |

## How It Was Verified

- The register test confirms a sound statement becomes an attributed suppression, and that exploitable, unmatched, and unjustified statements are refused.
- It confirms a statement about an unfielded version is refused, and a product without an accepted SBOM takes no statements.
