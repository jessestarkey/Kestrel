# AP-2.6.1: Artifact/Dependency Malware Scanning Integration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-2.6](https://github.com/jessestarkey/Kestrel/issues/525) |
| Issue | [#526](https://github.com/jessestarkey/Kestrel/issues/526) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-090](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Prevention comes first, since a malicious install hook runs before any scan can. Every runner now sets three variables in each job's environment. npm and Yarn skip package install scripts, and pip installs wheels only, so no setup.py runs. A Python package published only as source gets its wheel built once by the Platform Team, in an isolated job with no credential, after the Security Team approves it at dependency review. Cargo build scripts and Maven plugins cannot be turned off, since the build itself needs them.

Detection follows at four points, each a job in the malware scanning template:
1. the dependencies a build resolved, before the build uses them
2. the build's outputs, before anything is published, and each vendor delivery at intake
3. each pushed image, whose layers the job downloads from Artifactory by digest, before it is signed
4. everything the package mirror's remote repositories cached in the previous 26 hours, each day

ClamAV 1.5 runs from Artifactory's mirror of ClamAV's own image namespace. A scan refuses signatures more than seven days old and flags an archive it cannot open or a file too large to scan. Xray already blocks the download of any package version it knows is malicious.

The design asked for every dependency to be scanned before it is cached. Artifactory has no hook that runs an outside scanner before it caches a remote package, so the daily sweep scans the cache after the fact. Every build also scans what it resolved before using it, so no build runs a package unscanned.

The quarantine window for newly published versions belongs to Trusted Internal Package Repository and starts in Phase 2. Until then the dependency reviewer checks the 14-day release age.

Items to confirm on a live system:
- How often ClamAV republishes its image tag, and so how fresh its signatures are in practice.
- That a job's own variables cannot override the runner's environment, and that pnpm honors the npm setting.
- That an image's manifest.json in Artifactory carries the image digest as its checksum, with every layer in the same folder.
- That the mirror sweep's identity can read every remote cache.

## Artifacts

| Artifact | Kind |
|---|---|
| [The malware scanning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/malware/scanning.yaml) | Real, in this repository |
| [The malware scanning template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/malware-scanning.gitlab-ci.yml) and [its fetch and quarantine script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/malware_quarantine.py), with its test | Real, in this repository |
| [The runner settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/runners.yaml) and their rendered values | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/check_malware_scanning.py), with its test of broken settings | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 3 | Real, in this repository |
| The first scans of each project and the first mirror sweep | Notional |
