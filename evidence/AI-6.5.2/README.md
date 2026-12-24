# AI-6.5.2: Automated Model Promotion Go/No-Go Gate Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AI-6.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team for the pipeline gate |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-7 (partial) |

## What Was Done

The [release score job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_score.py) now scores each candidate at the gate, against the thresholds of each use case it is certified for. It runs as the model-promote job after the certification record and before registration, under the [certification template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml).

Ten conditions block promotion whatever the score. They include missing coverage, a physical attack past its minimum on a Mission Critical model, and an injection that called a tool on a use case that acts. A recovered training record, an unverified artifact, and an open Critical or High finding with no acceptance also block. An edge model, an optimized artifact, or a change outside the card's envelope that claims the fast path also blocks. Only a shortfall below the minimum takes an acceptance, and at AL 4 only the AO's. A use case scoring above 10 is referred to the PMO ISSE, and the candidate waits for a granted acceptance.

The job writes the score, its inputs' digest, and the results into the certification record. [register_model.py](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) now refuses any version the score did not promote, and copies the record onto the inventory entry. Admission loads only registered versions, so a blocked candidate cannot reach the registry channel that serves traffic.

## Artifacts

| Artifact | Kind |
|---|---|
| [The release score gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/release_score.py) | Real, in this repository |
| [The model-promote job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/certification.gitlab-ci.yml) | Real, in this repository |
| [The registration refusal](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/register_model.py) | Real, in this repository |
| [AISP Section 7](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#7-deployment-risk-and-optimization-governance), the blocking conditions and the promotion gate | Real, in this repository |
| Each candidate's promotion decision | Notional, once a candidate enters the gate |

## How It Was Verified

- The gate test blocks a notional candidate on each condition, including a physical attack past its minimum that carries an acceptance.
- It refers a candidate scoring above 10, promotes it once a granted acceptance carries the referral, and refers it again when that acceptance has expired.
- The registration test refuses a certification with no release score, a blocked score, and a score with no inputs digest.
- The model inventory test rejects a registered version whose score referred rather than promoted it.
