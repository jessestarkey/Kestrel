# RS-4.1.1: IRP Development and Authoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-02-03, on the demo clock |
| Story | [RS-4.1](https://github.com/jessestarkey/Kestrel/issues/1280) |
| Issue | [#1281](https://github.com/jessestarkey/Kestrel/issues/1281) |
| Performed by | Security Team (ISSM), with Fleet Operations, the ML Team, the CSSP, the PSO, and program counsel |
| Approved by | Configuration Control Board, [CCB-2027-088](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-1 (partial), IR-8 (partial), IR-8(1) (partial) |

## What Was Done

The ISSM brought the IRP from draft 0.2 to version 1.0, the interim IRP for the interim authorization to test. Sections 1, 2, 3, 6, and 8 form the interim plan. They set who acts and with what authority, how incidents are scored and declared, who is told and by when, how a classified spill is reported, and how work divides with the CSSP. Sections 4, 5, and 7 and the runbooks take effect with the full IRP in Phase 2.

Checking the draft against the system turned up three gaps, which version 1.0 closes:
- Section 3 had the ISSM report severity 1 and 2 incidents to the AO on a Confluence template that did not exist. The [AO incident report template](https://github.com/jessestarkey/Kestrel/wiki/AO-Incident-Report-Template) now holds the fields the AO needs, and never restates classified content.
- Section 8 said the CSSP's analysts work through VDI, but their pool has no subnet or firewall rule of its own yet, an open finding under CCB-2027-070. Section 8 now says the CSSP works only from the telemetry KESTREL forwards over F11 and F31 until then.
- The plan said nothing about its own protection, though it would help an adversary who obtained it. It is now marked CUI and kept in a restricted Confluence space, readable only by its circulation list and editable only by the ISSM and the ISSOs.

The header now cites SADD 1.0 and SIP 0.28. The SIP's own header still read 0.26 after two later revisions, which this batch also corrected.

## Artifacts

| Artifact | Kind |
|---|---|
| [The IRP, version 1.0](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan) | Real, in this repository |
| [The AO incident report template](https://github.com/jessestarkey/Kestrel/wiki/AO-Incident-Report-Template) | Real, in this repository |
| The restricted Confluence space and its permissions | Notional |
