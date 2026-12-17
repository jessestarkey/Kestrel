# AP-2.11.2: SBOM Enrichment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-07-18, on the demo clock |
| Story | [AP-2.11](https://github.com/jessestarkey/Kestrel/issues/544) |
| Issue | [#546](https://github.com/jessestarkey/Kestrel/issues/546) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-121](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since the outcome's SR-4 and SR-4(1) claims rest on generating and storing the SBOM |

## What Was Done

Each release tag's pipeline now enriches the candidate's SBOM before Certification to Field. The [SBOM template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml)'s new `.enrich-sbom` job uploads the verified SBOM to Dependency-Track as a candidate project, versioned by the image digest. It signs in through the token exchange as a second service account, `candidate-enrichment`, which may upload, read findings, and record analyses, and nothing else. Only a job on a protected tag can sign in as it.

Once Dependency-Track has correlated the components against NVD, GitHub Security Advisories, and OSV, the job reads back the project's components and findings. [The enrichment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sbom_enrichment.py) joins each component with its vulnerabilities, their sources and severities, any recorded analysis, and the ASP's decision on its license from the dependency criteria. It fails when any component the SBOM lists was never correlated, since silence there would read as no exposure. The record goes into the release bundle beside the SBOM, so the signed manifest carries it.

Candidate projects carry the candidate tag, so the ticket rule that reads only fielded projects ignores them. The Dependency-Track check now holds the second account to its narrow permissions and its protected-tag binding.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enrichment script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sbom_enrichment.py) and the `.enrich-sbom` job in [the SBOM template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) | Real, in this repository |
| The `enrichment` account in [the Dependency-Track settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/settings.yaml), with rule (7a) of [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/check.py) | Real, in this repository |
| The `candidate-enrichment` service account and its workload identity binding in Dependency-Track | Notional, would exist in a live system |
| A release's `sbom-enrichment.json` in its signed bundle | Notional, would exist in a live system |

## How It Was Verified

- [The VEX test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/vex/test_check.py) feeds the script a small SBOM and Dependency-Track's answers for it. It confirms the license decisions, that every finding lands on its component, and that a component Dependency-Track never saw is reported.
- The Dependency-Track test rejects 29 broken settings, four of them new: an enrichment account that can change the portfolio, enrichment from any branch, candidates tagged as fielded, and candidates enriched under the release account.
- The API paths and fields come from Dependency-Track 5.2.2's published API: `/api/v1/bom`, `/api/v1/event/token`, `/api/v1/project/lookup`, `/api/v1/component/project`, and `/api/v1/finding/project`.
