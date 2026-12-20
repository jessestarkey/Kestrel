# DA-1.2.2: Policy Decision Point/Policy Engine Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Data Team, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-24 (partial) |

## What Was Done

The Data Team deployed the data access policy as an OPA decision service, with replicas on both sides of the circuit. The [enforcement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/enforcement.yaml) places them and sets how they behave.

- **Cloud replicas.** Two in each of the four production clusters, from the [decision point manifest](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/pdp/pdp.yaml). The namespace denies all traffic except from namespaces marked as enforcement points.
- **On-premises replicas.** One on each data center application host, from the [deployment playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/deploy-pdp.yml). Each listens only on its host's loopback.
- **The bundle.** Signed with ES384 at release and delivered with the release, over F5 in the cloud and F35 on premises. Each replica verifies the signature before it loads the bundle. No replica fetches policy, so no new network flow is needed.
- **Failing closed.** Enforcement points call the replica through a [client](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/pep.py) with a 250 millisecond timeout. A timeout, an error, or an answer without an allow is a deny. The choice is deliberate, since every path the policy governs holds mission data whose disclosure costs more than a refused read.
- **Decision logs.** Each replica writes every decision to standard output, which reaches Splunk through the cluster's or the host's existing log path.
- **Promotion.** Before a bundle is promoted, the [promotion job](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/promote.py) sends eight fixed probes to the deployed replicas, denials first, and stops on any mismatch.

The policy also gained the access eligibility rule and an obligation that flags unverified provenance on an allowed read. The decision now returns its reasons and obligations with the allow.

## Artifacts

| Artifact | Kind |
|---|---|
| [The enforcement register](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/enforcement.yaml) | Real, in this repository |
| [The cloud decision point manifest](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/pdp/pdp.yaml) | Real, in this repository |
| [The host role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/opa_pdp) | Real, in this repository |
| [The fail-closed client](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/pep.py) | Real, in this repository |
| [The promotion probes](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/promote.py) | Real, in this repository |
| [The probe cases](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/abac/probes/data.json) | Real, in this repository |
| [The signed bundle trial](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DA-1.2.2/pdp-trial.txt) | Real, in this repository |
| The replicas running in each cluster and on each host, and their decision logs in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The [access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/check.py) confirms the manifest and the host role run the OPA release the workflow tests, verify the bundle with the register's key and algorithm, and log decisions. It also confirms every production cluster runs a replica. Its [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/test_check.py) proves 20 broken registers and manifests are rejected.
- The client's [test](https://github.com/jessestarkey/Kestrel/blob/main/infra/access/test_pep.py) runs it against a fake service that times out, errors, returns garbage, or omits the allow, and confirms each is a deny.
- The probe tests confirm each probe's expected answer matches the policy and that the denials run first.
- A local trial built a signed bundle, ran a replica on it, and sent the probes. Every probe matched and each produced a decision log entry. A replica given the wrong key refused to start. The [trial record](https://github.com/jessestarkey/Kestrel/blob/main/evidence/DA-1.2.2/pdp-trial.txt) has the details.
