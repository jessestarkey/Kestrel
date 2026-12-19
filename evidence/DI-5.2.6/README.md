# DI-5.2.6: Application Upload Scanning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Every fielded application now has a recorded answer for user uploads, in an upload scanning register. Five take uploads, and each scans them with an engine the program already runs:

- Confluence scans each attachment with ClamAV through Akeles Attachment Checker, against the clamd sidecar in each pod.
- Jira does the same with Akeles Attachment Checker for Jira. Its deployment values are not held in this repository, so its scanner is recorded as notional.
- GitLab keeps its uploads in a blob container in Platform Prod, where Defender for Storage's on-upload malware scanning checks each blob as it is written. Every spoke now turns that scanning on, under a monthly cap per account.
- Artifactory takes files only from pipelines, which Xray and the pipeline's ClamAV job scan.
- JupyterHub's workspace uploads stay with their user, and the Defender for Containers sensor watches each workspace pod.

The other seven applications take no file one user could pass to another, and each gives its reason. Each scanning entry records what happens to an infected file and the window before the scan finishes. Splunk raises a high finding on every malicious blob Defender reports.

Akeles documents that Attachment Checker queues each upload, treats any non-zero scanner exit as infected, can delete the file and email the administrators, and offers to restrict access until the scan is done. Its Jira listing covers Jira Server 9.4 to 10.5.1, which includes KESTREL's 10.3. Microsoft lists Defender for Storage malware scanning as generally available in Azure Government.

However, neither scanner holds a file back from storage while it scans. Akeles restricts access during the scan, while a GitLab upload can be downloaded in the seconds before Defender's scan finishes. Each downloading endpoint's own engine still inspects the file it receives.

Items to confirm on a live system:
- Attachment Checker's restrict-access option in Confluence and Jira, and clamdscan in the program's Confluence image.
- Soft delete of malicious blobs on the Platform Prod storage account, and GitLab's uploads container on it.
- An EICAR upload to each application, removed and reported.

## Artifacts

| Artifact | Kind |
|---|---|
| [The upload scanning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/upload-scanning.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_upload_scanning.py), with its test | Real, in this repository |
| [The spoke's on-upload malware scanning](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/tests/spoke.tftest.hcl) | Real, in this repository |
| [Confluence's clamd sidecar](https://github.com/jessestarkey/Kestrel/blob/main/infra/kubernetes/confluence/values.yaml) | Real, in this repository |
| [The malicious upload detection](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/detections/endpoint-protection.yaml) | Real, in this repository |
| Jira's Attachment Checker configuration, and the first EICAR uploads | Notional, would exist in a live system |

## How It Was Verified

- The upload scanning check fails if a fielded application is missing, if a scanning entry names no engine or says nothing about an infected file, if an in-place scanner is not in its code, or if a notional one gives no reason.
- Its test proves each of those, and the spoke test confirms on-upload scanning with result tags under a cap.
