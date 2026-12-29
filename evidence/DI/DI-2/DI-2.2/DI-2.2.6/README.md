# DI-2.2.6: Change Access Restriction Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [DI-2.2](https://github.com/jessestarkey/Kestrel/issues/204) |
| Issue | [#2775](https://github.com/jessestarkey/Kestrel/issues/2775) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board |
| Controls supported | CM-5 (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL restricted who applies changes on 2028-01-09, when every Azure OpenTofu root was placed in the deployment register. Each root is applied by the pipeline or from a privileged access workstation, and a root that grants privileged access or sets policy is applied only from a workstation. The pipeline's identities hold delegate roles that cannot grant access.

People hold write roles only through PIM, with a justification for each activation. Azure Policy cannot tell a portal change from a pipeline change, so a Splunk detection reads the activity log and raises any successful write or delete made by a person, outside the pipeline, as a change to review.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The deployment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/deploy.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/check_deploy.py) | Real, in this repository |
| [The cloud change detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/cloud-change.yaml) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 1 | Real, in this repository |
