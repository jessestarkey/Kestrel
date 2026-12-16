# AP-4.3.2: Separation-of-Duties Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [AP-4.3](https://github.com/jessestarkey/Kestrel/issues/627) |
| Issue | [#629](https://github.com/jessestarkey/Kestrel/issues/629) |
| Performed by | Platform Team, with the Tier 0 administrators for the Graph roles |
| Approved by | Configuration Control Board, [CCB-2027-091](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-5 (partial), CM-5(4) (partial) |

## What Was Done

GitLab refuses an approval by a merge request's author or committers, but only account by account. Before the release key signs, a merge-separation job on the release runner checks the same thing person by person. It finds every merge since the previous release tag and resolves each approver, author, and committer to an Entra account. Accounts belong to one person when they share an employeeId.

The job refuses the release when an approver:
1. is also an author or committer under another account
2. is a bot or the coding agent's account
3. cannot be resolved to an Entra account or to a person
4. is disabled, or is not in the team's developer group, the Platform Team or Security Team developer groups, or the Program Office group

It also refuses a merge left with no valid approval, and a commit by someone Entra ID does not know. The release runner's identity holds Graph's User.Read.All and GroupMember.Read.All, granted in the Entra root, and nothing else in Graph. A cluster-wide policy lets only the release runner's pods reach the DoD tenant's Graph host. Splunk raises a finding on a refused release.

The entitlement is read when the release is built, not when the approval was given. An entitlement removed in between refuses the release, but one granted in between is not detected.

Items to confirm on a live system:
- The Graph roles granted, with admin consent, and the release runner's principal ID in the Entra root's values.
- That each person's tier accounts share an employeeId. The AMP does not yet require it.
- That the hub firewall's F29 rule admits `dod-graph.microsoft.us` from the release runner's subnet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The separation rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/merge-separation.yaml) | Real, in this repository |
| [The check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/merge_separation.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_merge_separation.py), in [its template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/merge-separation.gitlab-ci.yml) | Real, in this repository |
| [The Graph roles](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/workload-graph.tf), with [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/workload-graph.tftest.hcl), and [the Graph egress policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/cluster/release-runner-graph-egress.yaml) | Real, in this repository |
| [The approval record check](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/check_merge_audit.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/test_check_merge_audit.py) | Real, in this repository |
| [The ASP, version 1.11](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), Section 5 | Real, in this repository |
| The first release checked by the job | Notional |

## How It Was Verified

- `python infra/pipeline/scripts/test_merge_separation.py` passes 13 cases, refusing a second account, a committer, a bot, the agent, an unresolved or unentitled approver, and a merge with no approval.
- `python infra/gitlab/check_merge_audit.py` passes, and its test rejects 9 broken copies.
- `python infra/identity/check_workloads.py` passes, and its test rejects Graph roles on a team runner and a write role on the release runner.
- `tofu test` passes in the Entra root, 24 runs, and kubeconform validates the egress policy.
