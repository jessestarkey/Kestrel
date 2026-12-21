# RS-3.1.1: SOAR Playbook Development and Automation Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-3.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(1) (partial) |

## What Was Done

Splunk SOAR's containment playbooks are now defined, one for each runbook with a SOAR step, plus host isolation. Each playbook's steps are its runbook's SOAR steps in order, and it carries the IRP version the runbook was last reviewed with. A revised runbook therefore fails the check until its playbook is revised with it.

The playbooks span the endpoint, identity, network, and cloud platforms. Each platform has its own SOAR identity holding only what its actions need, and each records what a broader grant would have carried. The Entra identity holds User.Read.All, User.EnableDisableAccount.All, User.RevokeSessions.All, and Application.ReadWrite.OwnedBy. The last reaches only service principals the identity owns, so only workload and agent identities made suspendable can be suspended.

Two new guards join the existing host guard. The identity guard refuses break-glass and Tier 0 accounts, SOAR's own identities, and any service principal SOAR does not own. The workload guard refuses an asset the containment register prohibits, and sends an unlisted asset to the ISSM.

Microsoft's Graph references were checked for each permission on Microsoft Learn. revokeSignInSessions takes User.RevokeSessions.All, and accountEnabled takes User.EnableDisableAccount.All with User.Read.All. A service principal update takes Application.ReadWrite.OwnedBy at least.

Items to confirm on a live system:
- That each playbook runs as defined in the exercise environment before its version is activated.
- That the SOAR identities exist with only these grants, and that each suspendable identity names the SOAR identity as its owner.

## Artifacts

| Artifact | Kind |
|---|---|
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/check_playbooks.py), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/test_check_playbooks.py) | Real, in this repository |
| [The identity guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/identity_guard.py) and [the workload guard](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/workload_guard.py), with [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/test_guards.py) | Real, in this repository |
| The playbooks in the kestrel-containment repository in Splunk SOAR | Notional, would exist in a live system |

## How It Was Verified

- The playbook check confirms each runbook with a SOAR step has one playbook matching its steps and version, and every action runs under an IRP Section 5 row. It also confirms no identity holds a tenant-wide write and every disruptive action names a guard.
- Its test rejects 18 broken copies, including steps out of order, a stale playbook, a tenant-wide grant, and a disruptive action with no guard.
- The guard test confirms 13 decisions, including refusing a break-glass account, a Tier 0 account, SOAR's own identity, and a prohibited workload.
