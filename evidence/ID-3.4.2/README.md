# ID-3.4.2: Client Application Certificate Trust

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-3.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-17 (partial) |

## What Was Done

Internal services trust only the program root, and the check fails any wider internal trust. The partner API will also trust the partner and ECA issuers on the external trust list when partners join in Phase 3.

Every anchor the rules name must be an authority or external anchor in the certificate profiles, so trust cannot point at an authority the program does not track.

Items to confirm on a live system:
- That the mesh and data center services hold only the program root in their trust bundles.

## Artifacts

| Artifact | Kind |
|---|---|
| [The service authentication rules](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), in the non-person entity inventory's service_authentication section, and [their check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_service_authentication.py), with its test | Real, in this repository |
| [The AMP](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan), Section 2 | Real, in this repository |
