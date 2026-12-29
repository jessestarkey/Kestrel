# ID-4.1.4: Separation of Duties Determination

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [ID-4.1](https://github.com/jessestarkey/Kestrel/issues/133) |
| Issue | [#2774](https://github.com/jessestarkey/Kestrel/issues/2774) |
| Performed by | Platform Team (Tier 0 administrators), with the Security Team |
| Approved by | Configuration Control Board |
| Controls supported | AC-5 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL separated its conflicting duties when it built the privileged group baseline on 2027-12-18, and kept infrastructure administrators off the logging servers on 2027-12-28. The AMP's Section 5 records the combinations no one identity may hold. The Security Team and the CSSP hold read and audit roles only, apart from named exceptions. Tier 0 roles go only to Tier 0 groups. No group spans the HSMs and the cloud tenants, and only the logging administrator exception administers the servers that store audit records. Section 10's two-person actions add a second person to deleting audit records, deleting backups, and the HSM and certificate authority operations.

The role check enforces these combinations in the baseline, so no assignment can grant both halves of one. Change approval and deployment stay separate through the merge rules, since every merge to a protected branch needs a second reviewer. The first annual review of the list is a recurring cycle, and the SCTM counts AC-5 as implemented once that cycle closes.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Sections 5 and 10 | Real, in this repository |
| [The role catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py), rules (4), (5), (6), and (10) | Real, in this repository |
| [The branch protection settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/gitlab/branch-protection.yaml) | Real, in this repository |
