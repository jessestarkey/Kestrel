# DA-1.2.3: Policy Enforcement Point Integration at Data and Application Access Paths

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(13) (partial), AC-24(1) (partial) |

## What Was Done

The Data Team listed every path to a store holding mission data, and the point that enforces the policy on each, in the [enforcement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/enforcement.yaml). Eleven stores hold CCSD rows 1 to 5 or 7, and seven paths reach them.

- **Built now.** Principals with direct S3 credentials meet StorageGRID bucket policies. Training snapshot, transfer, and federated aggregation jobs ask the decision service, and so does the training workspace.
- **Later phases.** The analyst portal and report index join in Phase 2, and the partner API and the mission planning agent in Phase 3. Each is listed with its phase, so none is built without its enforcement point.
- **Bucket conformance.** Bucket policies are still rendered from the storage baselines. A [conformance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/bucket_conformance.rego) asks the policy whether it would make each bucket grant for every representative record in the zone. Each StorageGRID group is given the attributes it acts with.

The test found that each mission team could overwrite the other team's reports in the shared reports bucket. Each team's write grant is now limited to its own prefix. The backup service's read of every zone is now the policy's own backup action, rather than an exception.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enforcement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/enforcement.yaml) | Real, in this repository |
| [The bucket conformance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/bucket_conformance.rego) | Real, in this repository |
| [The estate renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/render_estate.py) | Real, in this repository |
| [The corrected shared reports grants](https://github.com/jessestarkey/Kestrel/blob/main/infra/storage/baselines.yaml) | Real, in this repository |
| The enforcement points in each job and the workspace calling the service | Notional, would exist in a live system |

## How It Was Verified

- The access check confirms every store holding an in-scope row has a path or a reason no network reaches it, every path names an enforcement point, and every StorageGRID group has attributes. It also confirms the policy's copy of the estate is current.
- The conformance tests reject a widened grant, an unknown principal, and a grant to a suspended principal. Together with the policy's own tests, 58 OPA tests pass.
- The storage check and its 16 broken cases still pass after the shared reports change.
