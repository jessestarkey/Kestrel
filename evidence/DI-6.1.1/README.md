# DI-6.1.1: CMP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DI-6.1](https://github.com/jessestarkey/Kestrel/issues/312) |
| Issue | [#313](https://github.com/jessestarkey/Kestrel/issues/313) |
| Performed by | Platform Team lead, with Fleet Operations, IT Operations, and the Security Team |
| Approved by | Configuration Control Board, [CCB-2027-099](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-1 (partial), CM-9 |

## What Was Done

The CMP grew section by section from version 0.1, as each capability's determinations were built. By version 0.23 it held the provisioning criteria, the change process, decommissioning, the hardening frameworks and baselines, device compliance, service restriction, and endpoint protection. It also held the network, retention, maintenance, and audit procedures. Three things CM-9 asks for were still only implied, so version 1.0 states them.

1. **Roles.** A new Roles and Configuration Items section names six roles. These are the Configuration Control Board, the Platform Team, Fleet Operations, IT Operations, the Security Team, and the owning teams, each with what it does and what it decides.
2. **Configuration items.** The same section defines eight configuration item classes, from infrastructure code to governing documents. Each class says how an item is identified, such as a repository path and commit or an Assets object key, and which copy is authoritative.
3. **Baselines.** The appendix lists the 23 baselines under configuration control by class. Each names its owning team, the files that hold it, the workflow step that checks it, and the CMP section that governs it. The fleet firmware baseline is listed as pending, from Phase 2.

Both tables are generated from a register, so the plan and the checks read the same list. Section 4 now also sends a STIG deviation that leaves residual risk to the Risk Acceptance Process.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), version 1.0, its Roles and Configuration Items section and appendix | Real, in this repository |
| [The baseline register](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/baselines.yaml) and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/wiki.py) | Real, in this repository |
| [The CMP check](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/cmp/test_check.py) | Real, in this repository |

## How It Was Verified

- The CMP check passes. It confirms every class has a baseline, every built baseline's files exist, and each baseline's check runs in the Validate infrastructure workflow.
- Its test rejects thirteen broken copies, among them a class with no baseline, a missing file, a check the workflow does not run, and a generated table edited by hand.
- The checks that read the CMP's own sections, for device compliance, the change record, and the approved flows, still pass on version 1.0.
