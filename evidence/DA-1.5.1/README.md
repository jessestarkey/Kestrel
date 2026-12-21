# DA-1.5.1: DLP Policy/Rule Definition

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Data Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since the outcome's claims rest on inline inspection and insider risk scoring |

## What Was Done

The DLP rule set names every path data leaves KESTREL by: the partner API, the cross domain transfer gateway, zone releases, GitLab pushes, the VDI desktops, and the CSSP feed. Each path names its data flows from the system description, the phase it first carries data, and the component that enforces it.

Eleven rules sit on those paths. Label rules come first, since labels survive reformatting and copying. Pattern rules catch unlabeled residue, such as CUI banner and portion markings and the program's own terms from the dirty word list. Configuration rules name the setting that enforces them, such as the VDI host pools' clipboard redirection. Each rule names its mode, who is told, and the existing control a block rests on.

An exception is requested in the service desk, approved by the zone's data owner and the Security Team, and ends within 30 days. Approved exceptions are recorded in the rule set, which the policy exception index lists. DMP's Appendix lists every rule with its path and mode, and the check fails when they differ.

Items to confirm on a live system:
- That each enforcing component calls the decision library on its path once that component is built, starting with the Data Team's release jobs.

## Artifacts

| Artifact | Kind |
|---|---|
| [The DLP rule set](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rules.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/check.py), with its test | Real, in this repository |
| [The DMP](https://github.com/jessestarkey/Kestrel/wiki/Data-Management-Plan), Appendix | Real, in this repository |
| [The policy exception register](https://github.com/jessestarkey/Kestrel/wiki/Policy-Exception-Register) | Real, in this repository |
| The first 30 days of decisions for each rule in monitor mode | Notional |

## How It Was Verified

The check holds every path to the system description's flows, and every rule to a known path, kind, and mode. It also holds label rules to the label set, configuration rules to their settings in the repository, and exceptions to 30 days. Its test rejects 20 broken copies.
