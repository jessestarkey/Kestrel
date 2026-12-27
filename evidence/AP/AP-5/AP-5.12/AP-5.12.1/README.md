# AP-5.12.1: Continuous Dependency Vulnerability Rescanning

> **Notional system.** KESTREL is fictional, and so are the people named here. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-09, on the demo clock |
| Story | [AP-5.12](https://github.com/jessestarkey/Kestrel/issues/681) |
| Issue | [#682](https://github.com/jessestarkey/Kestrel/issues/682) |
| Performed by | The Platform Team |
| Approved by | Configuration Control Board, decision CCB-2027-057 |
| Controls supported | RA-5 (partial) |

## What Was Done

Dependency-Track 5.2.2 now watches every fielded release. When a release is fielded, the release pipeline sends its verified SBOM, signing in with a GitLab ID token that Dependency-Track exchanges for a session of a service account that may only upload SBOMs. Only jobs on protected tags match. Each project is tagged with the VPMP clock its intake record selects.

Dependency-Track runs on Platform Prod's prod cluster from Artifactory's mirror, pinned by digest, and analyzes every project again at least once a day. It mirrors NVD, GitHub Security Advisories, and OSV through one new firewall rule under F30, and reaches GitHub as a program GitHub App rather than a personal token. Its database is a new PostgreSQL 17 flexible server with a private endpoint, a customer-managed key, Entra ID administrators, and TLS 1.2 or later on every connection.

Each new vulnerability opens a ticket in the service desk's VULN project through a KESTREL template that labels the severity and the clock. A service desk rule sets the due date from the VPMP's table, which VPMP version 1.2 now describes.

**Amended 2028-01-08.** Under CCB-2027-076, the release pipeline tags each project with the VPMP inputs its intake record decides, in place of the faster clock. These are public or internal exposure, its host segment's criticality, and whether AI agents call it. Tickets open untiered with the shortest deadline, and the VPMP tiering job places each one within the hour.

## Artifacts

| Artifact | Kind |
|---|---|
| [Dependency-Track's Helm values](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/values.yaml), [namespace policies and secret sync](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/namespace.yaml), and [settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/settings.yaml) | Real, in this repository |
| [The PostgreSQL server](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/main.tf) and [its tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/databases/tests/databases.tftest.hcl) | Real, in this repository |
| [The firewall rule for the vulnerability sources](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml) | Real, in this repository |
| [The release pipeline's upload job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/sbom.gitlab-ci.yml) and [the VPMP clock script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/vpmp_clock.py) | Real, in this repository |
| [The Jira ticket template](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/jira-template.peb) and [the due-date rule](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/vpmp-due-dates.yaml) | Real, in this repository |
| [Dependency-Track's intake record](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/records/dependency-track.yaml) | Real, in this repository |
| [The Dependency-Track check](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/check.py), [the due-date check](https://github.com/jessestarkey/Kestrel/blob/main/infra/jira/check_due_dates.py), and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/dependency-track/test_check.py) | Real, in this repository |
| The running Dependency-Track instance, its projects, and the tickets it opens | Notional |

## How It Was Verified

- The Dependency-Track check passes, and its test breaks twenty-one settings one at a time, each rejected for its own reason. They run in the Validate infrastructure workflow on every change.
- The chart, rendered with these values, validates against the Kubernetes schemas, and its pods pass KESTREL's admission rules in Gatekeeper's own engine. A copy pulling from ghcr.io directly is refused.
- The new database root validates, and its five OpenTofu tests pass. The plan checks now refuse a public PostgreSQL server, one without a customer-managed key, and one that permits plaintext or TLS below 1.2.
- The image digests, the chart's values, the outbound allow-list, the token exchange, the upload API, and the Jira template were confirmed against Dependency-Track 5.2.2's documentation and source.
- Not yet confirmed on a running cluster: the secret sync at first start, the interface's read-only file system, and the template's labels in a live ticket. CCB-2027-057 records these.
