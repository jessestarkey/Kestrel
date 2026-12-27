# GV-5.7.4: Interim Authorization to Test

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-04, on the demo clock |
| Story | [GV-5.7](https://github.com/jessestarkey/Kestrel/issues/1472) |
| Issue | [#1476](https://github.com/jessestarkey/Kestrel/issues/1476) |
| Performed by | Security Team (ISSM) |
| Approved by | The government AO, recorded by the Configuration Control Board in [CCB-2027-089](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial), PM-10 (partial) |

## What Was Done

The interim ConMon plan and the interim IRP both said the interim authorization to test runs from the first build. No decision had been recorded, though, and two security impact analysis records said it was not yet granted. The ISSM requested it on 2028-02-03, and the AO granted it on 2028-02-04.

The [authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) states the terms GV-5.7.4 asks for:
- **Scope:** building and integration testing with spare aircraft and the simulator, never a fielded aircraft, a live mission, or a partner release.
- **Connections:** eight named flows, among them the CSSP's F11 and F31, five access point flows, and the prior collection over F28. Three flows are excluded with a reason: F7, F13, and F17.
- **Data:** the prior collection the AO admits, with its provenance, and synthetic data.
- **Duration:** until the ATO decision on 2029-06-30, or sooner if a condition lapses.
- **Conditions:** five, each with an owner and a due date.

A new check fails any of these:
- a flow the system description lacks
- a flow both connected and excluded
- a flow to an aircraft or a ground control station that is not limited to the test assets
- a duration running past the ATO decision
- a grant dated after the demo clock

Its test rejects 12 broken copies.

The government AO has since extended the authorization twice. [IATT-2028-EXT](decision-iatt-2028-ext.md) ran it to 2030-05-31 on 2030-01-08, with a lapse ratified from 2029-07-01 to 2030-01-07. [IATT-2028-EXT2](decision-iatt-2028-ext2.md) runs it to 2030-08-31 from 2030-05-06 and adds flows F29 and F30. Each decision is filed here unchanged, with its YAML beside it, and the authorization record carries its terms.

## Artifacts

| Artifact | Kind |
|---|---|
| [The authorization record](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/iatt.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check.py), with its test | Real, in this repository |
| [The decision page](https://github.com/jessestarkey/Kestrel/wiki/Interim-Authorization-to-Test) | Real, in this repository |
| [The decision on IATT-2028-EXT](decision-iatt-2028-ext.md) and [the decision on IATT-2028-EXT2](decision-iatt-2028-ext2.md), as delivered | Real, in this repository |
| The ISSM's request and the AO's signed decision in eMASS | Notional |
