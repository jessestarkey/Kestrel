# RS-2.4.1: Business Impact Classifications

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with each owning team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-9 (partial) |

## What Was Done

A classification register now rates every system in the backup coverage baseline and every data store in the data catalog, and names the team accountable for each rating. It reuses the four mission criticality levels in the tagging framework, which count a wrong or compromised output as well as an outage. No new scale was invented, and applications and models keep their ratings on their own records.

Each rating has a floor drawn from the business impact analysis. A process that cannot run without a system lifts it to that process's rating, and a process that relies on it less directly lifts it to at least mission-support. That floor is how indirect assets, such as the directory, DNS, the PKI, and the log pipeline, escape under-rating. A rating above its floor states why, such as DNS, which no process names but nothing resolves without.

The scheme also states how few systems belong in the top level. No more than 10 may be mission-critical, and 10 are today. A rating that would push past the limit needs the ISSM's approval and a change to the limit.

IRP Section 2 records the scheme and points to the register. Its table now places DNS, the vulnerability monitor, the backup repository, and the evidence store, which it left out. The ground segment's configuration moved from mission-essential to mission-critical, since flight control cannot run without it. Each owning team reviews its ratings each year with the Contingency Plan's owner, so both plans read one register.

## Artifacts

| Artifact | Kind |
|---|---|
| [The classification register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/criticality.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_criticality.py) and its test | Real, in this repository |
| [IRP Section 2's asset mission criticality](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#2-incident-classification-severity-and-escalation-triggers) | Real, in this repository |
| [The Contingency Plan's critical assets](https://github.com/jessestarkey/Kestrel/wiki/Contingency-Plan#1-essential-functions-critical-assets-and-coverage-scope) | Real, in this repository |

## How It Was Verified

- The criticality check confirms all 29 systems and 23 data stores are rated, none below its floor, with 10 of the 10 allowed mission-critical.
- Its test rejects an unrated system or store, a rating outside the scheme, an owner that is no team, a direct or indirect dependency rated below its floor, a raised rating with no reason, too many mission-critical systems, and an IRP that drops a level or the register link.
