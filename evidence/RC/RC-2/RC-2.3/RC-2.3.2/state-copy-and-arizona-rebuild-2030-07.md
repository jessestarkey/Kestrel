# RC-1.2.1 July 2030 Record: Each Root's OpenTofu State in US Gov Arizona, and a Spoke Rebuilt There

> **Notional system.** KESTREL is fictional. This record shows what a record of a state copy and a recovery rebuild holds. The times, counts, and console results below are notional.

| Field | Value |
|---|---|
| Answers | POAM-2028-002, milestone 4, due 2030-07-31, and the IATT's condition C2, reopened by ruling 7 of [the decision on ATO-2029](../../../../GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-pkg-2030-01.md) |
| Performed | 2030-07-08 to 2030-07-24, on the demo clock |
| Filed | 2030-07-25 |
| Performed by | Lena Marsh and Owen Pritchard, Tier 0 administrators, for the Platform Team |
| Reported to | Marcus Oyelaran, ISSM |
| Procedure | [Contingency Plan](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan), and the state copy in [`deploy.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/deploy.yaml) |

## The State Copy

Every Azure root keeps its OpenTofu state in one of two accounts in Platform Prod, as `deploy.yaml` records. The pipeline roots use `stkestreltofustate`, and the Tier 0 roots use `stkestreltier0state`. Neither account had a copy outside US Gov Virginia before this work.

The Tier 0 administrators built two accounts in US Gov Arizona through the bootstrap build, under the same AP-2.13.3 exception as the source accounts. The pipeline copy `stkestrelaztofustate` sits in `rg-plat-recovery-state`, and the Tier 0 copy `stkestrelaztier0state` sits in `rg-plat-recovery-state-tier0`. Each keeps blob versions under a locked one-year immutability policy.

| Date | Step |
|---|---|
| 2030-07-08 | Lena Marsh set object replication from each source container to its Arizona account, from a privileged access workstation |
| 2030-07-09 | Owen Pritchard imported each pipeline root's passphrase into `kv-kdr-plat-prod`, Platform Prod's recovery vault in Arizona |
| 2030-07-10 | Replication completed for all 17 containers, one for each root in `deploy.yaml` |
| 2030-07-12 | Lena Marsh listed each copy in Arizona and decrypted it with its passphrase, read from the recovery vault or the KESTREL-Tier0State safe |

The Tier 0 passphrases did not move to a recovery vault. The KESTREL-Tier0State safe already replicates to the CyberArk vault at the alternate site, which reaches Arizona without US Gov Virginia. Each decryption on 2030-07-12 returned the same resource count as the source state read that morning.

## The Spoke Rebuild

The Mission Team 1 Dev/Test spoke was rebuilt in US Gov Arizona on 2030-07-23. The Platform Team chose a dev/test spoke so that no production workload moved during the rehearsal.

Lena Marsh ran the spoke root from a privileged access workstation, as `deploy.yaml` requires for that root. The plan read the hub and management roots' outputs from their copies in Arizona, not from Virginia, and it wrote its own state to a new key in `stkestrelaztier0state`.

| Time | Result |
|---|---|
| 09:10 | Plan of `mt1-devtest.tfvars` with location `usgovarizona`, passing the Conftest gate with no denial |
| 09:42 | Owen Pritchard approved the plan as the second person |
| 12:55 | Apply completed, with the dedicated host group, the AKS cluster, and the private endpoints in Arizona |
| 13:40 | The cluster admitted a signed test image through Artifactory and refused an unsigned one |
| 14:05 | The spoke's vault keys answered from the recovery vault, with nothing read from Virginia |

The rebuild took 3 hours and 45 minutes from plan to apply, inside the 24-hour objective the spoke's processes carry. The Platform Team destroyed the rebuilt spoke on 2030-07-24, and its state key was kept as the record of the run.

## What This Replaces

POAM-2028-002's fourth milestone asked for the record of the 2029-02-27 Arizona rebuild. That rebuild was recorded only in the POA&M, as the [reconciliation](https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/poam-2028-002-reconciliation.md) found, so no record of it exists to file. Condition C2, as ruling 7 words it, asks for a recorded rebuild, so this rebuild stands in its place.

## Result

Each root's state now has a copy in US Gov Arizona, shown on 2030-07-12, and a spoke was rebuilt there from those copies on 2030-07-23. Milestone 4 of POAM-2028-002 is met, and it is the last open step in condition C2's plan. The ISSM sends this record to the government AO, whose decision it is whether C2 is met. The full-scale exercise in November still fails over the cloud's 4-hour services, as `tools/contingency/exercises.yaml` plans.
