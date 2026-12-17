# ID-4.1.2: Custom Privileged Roles

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-4.1](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team (Tier 0 administrators), with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-6(5) (partial) |

## What Was Done

The role catalog listed two functions no built-in role fits. Splunk's built-in roles either cannot deploy a detection or can change the whole platform. Splunk SOAR's either run and edit every playbook or only view them.

Two custom roles now fill those gaps, held as data in `infra/identity/roles.yaml`. The Splunk role `kestrel_detection_deployer` imports no role, may only edit and schedule detections, and writes only to the detection app. It is held by the detection pipeline's protected deploy job through its own service account, not by any person. `render.py` now writes the role into the search head's `authorize.conf` and limits write access in the detection app to it and `admin`.

The SOAR role, KESTREL Containment Operator, may view and run playbooks in the containment repository, and view and edit events and cases. It may not edit, delete, or add a playbook, or change assets, apps, or administration. Two new PIM groups hold it, one for the Security Team and one for the CSSP, so neither team's membership grants the other's. The role is created when SOAR is deployed.

Each custom role lists the permissions it leaves out. The roles check now fails a gap no custom role fills, a custom role that imports another, reaches every app or repository, or holds a refused permission. Its test rejects 32 broken copies. AMP Section 5 now describes both roles, and its appendix lists them.

Items to confirm on a live system:
- The detection pipeline's Splunk service account, which Detection Content Deployment creates.
- The SOAR role and its SAML group mapping, when SOAR is deployed.
- That correlation searches deployed under the role run with the app-level sharing the metadata sets.

## Artifacts

| Artifact | Kind |
|---|---|
| [The role catalog](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), with its custom roles | Real, in this repository |
| [The roles check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py), with its test | Real, in this repository |
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) and [the Entra values](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/kestrel.auto.tfvars), with the two containment groups | Real, in this repository |
| [The Splunk renderer](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/render.py) and the rendered `authorize.conf` and `default.meta` | Real, in this repository |
| [AMP, Section 5](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan) | Real, in this repository |
| The SOAR role and the Splunk service account on the live platforms | Notional, would exist in a live system |

## How It Was Verified

- The roles check confirms each gap is filled by one custom role that leaves out every refused permission.
- Its test rejects a Splunk role importing admin or writing every app, a SOAR role editing code or reaching every repository, and a role held by both a group and a pipeline.
- The privileged access check and the Entra tests confirm both containment groups are PIM groups.
- The render check confirms the committed Splunk apps match the catalog.
