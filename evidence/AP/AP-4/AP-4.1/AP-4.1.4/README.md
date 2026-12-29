# AP-4.1.4: Signed Commit Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [AP-4.1](https://github.com/jessestarkey/Kestrel/issues/620) |
| Issue | [#2779](https://github.com/jessestarkey/Kestrel/issues/2779) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, CCB-2027-091 |
| Controls supported | CM-5 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL required signed commits on 2028-03-01. The GitLab group's push rule rejects unsigned commits and checks that the committer matches the signed-in developer, so a commit that cannot be verified never reaches a protected branch.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The branch protection settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml) | Real, in this repository |
| The applied group push rule in GitLab | Notional |
