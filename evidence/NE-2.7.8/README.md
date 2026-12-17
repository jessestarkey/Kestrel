# NE-2.7.8: Remote Session Disconnect Capability

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(9) |

## What Was Done

The Security Team can end any remote session within 15 minutes of deciding to. The ISSO on call or the ISSM approves, and a Platform Cloud Administrator runs the session script from a privileged access workstation with Contributor on the VDI spoke.

The script logs off every desktop session one account holds, in every host pool, or drains a whole pool and logs everyone off. It logs off by force, since a disconnected session keeps running. Without its execute flag it only prints the plan.

Each run names its incident record and writes a record of every call. The proxy path ends when the account's sessions are revoked in Entra ID. IRP Section 5 records the authority, and the capability is exercised once a year.

Items to confirm on a live system:
- The Desktop Virtualization user session calls work at the API version the script names, owned by the Platform Team, by 2028-09-30.
- Pomerium ends a session once Entra ID revokes the account's sessions, or within its cookie lifetime, owned by the Platform Team, by 2028-09-30.
- The first annual exercise runs on a test account and the developer pool, owned by the Platform Team with the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The session script](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/end_sessions.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_end_sessions.py) | Real, in this repository |
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py) | Real, in this repository |
| [IRP, Section 5, Containment Authorities](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities) | Real, in this repository |
| Each run's record, filed with its incident, and the annual exercise record | Notional, would exist in a live system |

## How It Was Verified

- The script's test confirms a dry run changes nothing, a user run logs off only that user's sessions in every pool, and a pool run drains every host first. It also confirms a refused call fails the run, and a request without an incident record is refused.
- The remote access check confirms the performing group holds its role on the VDI spoke and IRP Section 5 names the script and the time limit.
