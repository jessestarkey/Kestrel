# DE-1.3.6: Detection-Rule-as-Code / Version-Controlled Rule Deployment Pipeline

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DE-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since this activity carries no control citation |

## What Was Done

The YAML detections that the renderer already reads stay the one rule store. A new pipeline validates each merge request, and a Security Team code owner approves it. After the merge, a protected job on the release runner reads the rule versions live on the head and plans a backtest of every rule whose version differs.

Each changed rule runs over 30 days of retained telemetry, and the job judges its result against its severity's daily budget. A rule that fails to run, or would flood its queue, stops the promotion. The job then promotes the changed rules and removes the deleted ones. The deployer role gained search over the detection indexes so it can run the backtest, and its token is a new Key Vault secret only the release runner reads.

## Artifacts

| Artifact | Kind |
|---|---|
| [The detection pipeline](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/detection-content.gitlab-ci.yml) | Real, in this repository |
| [The backtest script](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/backtest.py) and [the deploy script](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/deploy_detections.py), each with its test | Real, in this repository |
| [The Splunk roles](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml), kestrel_detection_deployer, and [the pipeline credentials register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/credentials.yaml), SPLUNK_DEPLOY_TOKEN | Real, in this repository |
| The first pipeline run on the GitLab instance | Notional, confirmed on a live system |
| [CMP Section 11](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#11-traffic-inspection-tuning) | Real, in this repository |

## How It Was Verified

- The backtest test confirms only new and changed rules are planned, and that a noisy or broken rule is stopped.
- The check confirms the pipeline judges before it promotes, and that the deployer searches every index sources define.
- The roles check still passes with the new capabilities.
