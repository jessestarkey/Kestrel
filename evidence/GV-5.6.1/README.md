# GV-5.6.1: Interconnecting System Identification and Boundary Documentation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-12-30, on the demo clock |
| Story | [GV-5.6](https://github.com/jessestarkey/Kestrel/issues/1468) |
| Issue | [#1469](https://github.com/jessestarkey/Kestrel/issues/1469) |
| Performed by | Program Office, with the ISSM |
| Approved by | Configuration Control Board |
| Controls supported | CA-3 (full), CA-3(7) (partial) |

## What Was Done

Every flow in the system description that crosses the authorization boundary was traced to the party at its far end. Nine agreements cover the CSSP, the cross domain service provider and the IL6 enclave's AO, two partner nations, the performer, the parent organization, DoD PKI, the DNS threat feed vendor, and the paging service. Each records the information and impact level crossing it, the interfaces, both sides' controls, the responsibilities each holds, and the downstream systems the information reaches.

Seven parties need no interconnection agreement, and each is recorded with its reason. They include providers held under their authorizations, pull-only package sources, and a media transfer with no system connection.

Reconciling the agreements with the firewall rule base found three exchanges no rule carried: baselines going up to the cross domain solution (F12), and the DNS threat feed and paging in F29. Rules limited to each party's published addresses were added. F17 was also missing from the rule that admits it at the edge, and now cites it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The Interconnection Agreement Register](https://github.com/jessestarkey/Kestrel/wiki/Interconnection-Agreement-Register), generated from [agreements.yaml](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/agreements.yaml) | Real, in this repository |
| [Its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/check.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections/test_check.py) | Real, in this repository |
| [The firewall rule base](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), with rules `f12-f13-cds-provider`, `f29-dns-threat-feed`, and `f29-paging` | Real, in this repository |
| [Decision CCB-2027-070](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |

## How It Was Verified

- The check confirms every one of the 15 boundary flows has an agreement or a recorded exclusion, and that every flow the register names exists.
- Its test rejects 10 broken registers, including a boundary flow with no cover and a flow with no rule.
- The rule base check and Panorama's six OpenTofu tests pass with the new rules.
