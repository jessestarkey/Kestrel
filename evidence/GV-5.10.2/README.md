# GV-5.10.2: Risk-Based Reauthorization Trigger Criteria

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-01, on the demo clock |
| Story | [GV-5.10](https://github.com/jessestarkey/Kestrel/issues/1488) |
| Issue | [#1490](https://github.com/jessestarkey/Kestrel/issues/1490) |
| Performed by | Security Team (ISSM, Marcus Oyelaran) |
| Approved by | Configuration Control Board, [CCB-2027-094](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-6 (partial) |

## What Was Done

The Security Impact Analysis intake already flagged nine triggers, taken from the SSP's prose, but the AO had never agreed them. None said whether it needed reauthorization or only notification, and none covered findings or the authorization's own dates. The ISSM agreed 24 criteria with the AO for the interim authorization to test. Each is a change, finding, or date an engineer recognizes, with one of three responses:
- **Reauthorization (14):** the change waits for the AO's decision. These include a new interconnection, partner nation, payload vendor, foundation model, or AI use case, a rise in categorization, and a lapsed condition.
- **Notification (7):** the AO hears within one business day and decides whether to reauthorize. These include a new spoke, activating the alternate site, and a failed adversarial re-test.
- **None (3):** a standard release, retraining inside its envelope, and any change found not significant. Each keeps its own record, and the quarterly report lists it.

The criteria are published where people making changes meet them. The intake now lists five more triggers, and a check fails if its list and the criteria differ. The CMP's Section 2 points change owners to the new Ongoing Authorization page, whose trigger table is generated from the criteria.

The check also ties each dated criterion to its source. Tailoring action 3's date comes from the CCSD, tailoring action 6's review falls a year after its approval, and the authorization's end comes from its record. The ISSM and the AO review the criteria each year, first by 2029-02-04.

## Artifacts

| Artifact | Kind |
|---|---|
| [The trigger criteria](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/triggers.yaml), with [their check](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/check_triggers.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/test_check_triggers.py) | Real, in this repository |
| [The Ongoing Authorization page](https://github.com/jessestarkey/Kestrel/wiki/Ongoing-Authorization), Section 1, and [its build](https://github.com/jessestarkey/Kestrel/blob/main/tools/authorization/wiki.py) | Real, in this repository |
| [The intake's trigger list](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/sia_classification.yaml) | Real, in this repository |
| [The CMP, version 0.23](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 2 | Real, in this repository |
| The AO's agreement in eMASS | Notional |
