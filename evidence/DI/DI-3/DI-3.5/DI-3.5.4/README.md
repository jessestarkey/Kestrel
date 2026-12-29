# DI-3.5.4: OT/ICS Change Approval

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2030-08-31, on the demo clock |
| Story | [DI-3.5](https://github.com/jessestarkey/Kestrel/issues/240) |
| Issue | [#2778](https://github.com/jessestarkey/Kestrel/issues/2778) |
| Performed by | Fleet Operations |
| Approved by | Configuration Control Board, CCB-2027-157 |
| Controls supported | CM-3 (partial), CM-3(2) (partial) |

## What Was Done

SABER 2.0 added this activity after the ATO decision. KESTREL's fleet and ground segment changes went under joint approval on 2028-12-13. Under the CMP, every change to an aircraft's or station's configuration, firmware, or logic is recorded in Jira Service Management with its components, security impact note, and test result, and is made only inside an OT maintenance window. Fleet Operations, the operations authority, owns the fleet's baselines and firmware, and its operations lead sits on the Configuration Control Board. Fleet behavior is tested on the spares before KESTREL relies on it.

Changes above the board's threshold go to the Configuration Control Board like any other change class, and vendor firmware follows the vendor-validated patch path.

Kendra Voss, ISSO, outside the work, verified this record against its artifacts on 2030-08-31, reading each cited file and plan section, as standing term A14 requires.

## Artifacts

| Artifact | Kind |
|---|---|
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Roles and Configuration Items, and Sections 2 and 4 | Real, in this repository |
| The approved change records in Jira Service Management | Notional |
