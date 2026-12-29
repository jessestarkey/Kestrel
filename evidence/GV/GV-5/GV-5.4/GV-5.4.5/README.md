# GV-5.4.5: Authorization Boundary Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [GV-5.4](https://github.com/jessestarkey/Kestrel/issues/1459) |
| Issue | [#2793](https://github.com/jessestarkey/Kestrel/issues/2793) |
| Performed by | PMO ISSE |
| Approved by | AO, after SCA review |
| Controls supported | None, since the SSP records the boundary under PL-2 |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL defined its boundary in the CCSD's System Summary, on 2027-07-22, ahead of the information type inventory in Section 2. The summary names the twelve interconnections that cross the boundary, and points to the system description for its components, data flows, and users. The AO concurred when approving CCSD version 1.1 on 2027-10-16, and the system description serves as the draft of SSP Section 2.

Security Impact Analysis revisits the boundary whenever a change adds a component or connection, through the intake's boundary element.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CCSD](https://github.com/jessestarkey/Kestrel/blob/main/docs/02-ccsd.md), Section 1, and [the system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| [The SIA intake classification](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml) | Real, in this repository |
| The AO's approval of the CCSD in eMASS | Notional |
