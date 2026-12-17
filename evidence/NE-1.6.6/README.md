# NE-1.6.6: Zone Segmentation Enforcement Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING |
| Story | [NE-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Fleet Operations |
| Approved by | The Configuration Control Board, for the CMP's Section 8, in [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-7 (partial), SC-7(21) (partial), AC-4 (partial), SC-7(5) (partial) |

## What Was Done

`ot_validation.py` builds the expected result for every ordered pair of places at each site, for every application the model names plus one it never allows. A place is a zone, a DMZ component, or the data center beyond the DMZ, which no conduit may reach. The matrix holds 1,980 cases today, 42 of them allowed. Fleet Operations runs each case against a firewall with its policy test in every maintenance window, and against the spare station and the simulator before a site's rules change.

The script then compares the results with the model. It names each case where a boundary did not hold, each authorized conduit that was blocked, and each case that was not run. Because the matrix is built from the model, a change to a conduit changes the cases in the same change.

## Artifacts

| Artifact | Kind |
|---|---|
| [`ot_validation.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot_validation.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_ot_validation.py) | Real, in this repository |
| [`ot-zones.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/ot-zones.yaml) | Real, in this repository |
| The first run's results on the spare station and the simulator | Notional |

## How It Was Verified

- The test confirms a station reaches the staging servers but never the data center, the command uplink stays between the station and its datalink, and the reserved zone is reached by nothing.
- It also confirms the comparison reports a leaking boundary, a blocked conduit, and an untested case, and that activating the reserved conduit opens it in the matrix.
- The firewall's policy test command and its output format are confirm items for a live system.
