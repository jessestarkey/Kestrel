# Delivery: IDE Plugin Rollout and Coverage Report

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real performer would plausibly report, on the demo clock. No device count or name here is real.

| Field | Value |
|---|---|
| Party | The performer's endpoint team, under the performer agreement and KESTREL-ISA-2027-03 |
| Delivered | The rollout of the IDE plugin register's extensions and managed settings, and a coverage report of the laptops used for KESTREL work |
| Delivery date | DATE-PENDING |
| Received by | ISSO Priya Raman, with PMO ISSE Jordan Ellery |
| Unblocks | AP-2.1.1 |

## What Was Delivered

The performer's device management pushed Visual Studio Code, SonarQube for IDE, and the Red Hat Java extension from the Artifactory mirror. It wrote the register's managed settings to every laptop its KESTREL developers use. The coverage report lists each laptop with the extension versions installed and whether the managed settings are applied. Every laptop in scope reported both.

The performer also captured the C and C++ analyzer's post-install download on a test laptop. It fetched only Sonar's analyzer components and sent no KESTREL source code.

## What It Allows KESTREL to Build

- The register's distribution entry, and coverage measured rather than assumed (AP-2.1.1).
- The dismissal workflow, since every developer now sees inline findings (AP-2.1.3).

## Limits and Open Terms

- The performer reports coverage again with each quarterly dismissal review, and when it adds a developer.
- KESTREL does not manage the laptops, so the pipeline scans and GitLab's push protection stay the enforcing controls.
