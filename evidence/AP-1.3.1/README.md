# AP-1.3.1: Control-to-Requirement Traceability Mapping

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [AP-1.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | PMO ISSE Jordan Ellery |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-8 (partial), SA-17 (partial) |

## What Was Done

The PMO ISSE took the 26 controls in the AO-tailored baseline that a KESTREL application implements itself and allocated each to application requirements. The allocation sits in the requirements file, and each control carries a line saying why an application, rather than the platform, holds it. Controls the platform or the gateway already enforces stay with their owning outcomes and are not restated.

The SCTM stays the control record. The trace adds the finer grain the SCTM does not hold, from each control to the numbered requirements behind it. The ASP's appendix shows it as a generated table, so the trace and the file cannot differ.

## Artifacts

| Artifact | Kind |
|---|---|
| [The requirements file](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/requirements.yaml), its allocation | Real, in this repository |
| [The ASP](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan), the Control-to-Requirement Traceability appendix | Real, in this repository |
| [The requirements check](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/check.py), [its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/test_check.py), and [the page generator](https://github.com/jessestarkey/Kestrel/blob/main/tools/requirements/wiki.py) | Real, in this repository |
| The requirements page in Confluence | Notional |

## How It Was Verified

- The check reads the SCTM's matrix and fails on an allocated control the SCTM removed or marked not applicable.
- It fails on an allocated control with no active requirement, and on a requirement that cites a control outside the allocation. Its test proves each.
- The page generator's check fails if either table in the ASP differs from the file.
