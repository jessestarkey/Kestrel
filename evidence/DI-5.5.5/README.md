# DI-5.5.5: File Response

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4 (partial) |

## What Was Done

On Windows, the Security Team uses Defender's stop and quarantine file action, which reaches every device that ran the file in the last 30 days. Restoring a file runs MpCmdRun from the library's restore script, under the incident that quarantined it.

Microsoft offers stop and quarantine on Windows only, so on RHEL the Security Team blocks the file by a hash indicator and removes it through live response. A RHEL file is restored from its package or from backup, since the managed settings deny Defender's own restore action on Linux.

Items to confirm on a live system:
- A stop and quarantine on a Windows test host, and its restore by the library script.
- That a hash indicator blocks a test file on a RHEL test host, and that a package reinstall restores it.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [The live response library scripts](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response-scripts) | Real, in this repository |
| [The CMP](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Section 7 | Real, in this repository |
| The first test quarantine and restore | Notional |
