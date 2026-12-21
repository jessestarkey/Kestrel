# DA-1.6.2: Persistent Access Control/Encryption Binding

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-1.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3(9) (partial), SC-28(1) (partial) |

## What Was Done

A mapper picks the label from the record's own labels, never the author's choice. A row 4 record released REL TO an onboarded nation takes that nation's label. Any other record, a nation with no label, or a file other than a Word document is refused rather than released unwrapped.

Word documents alone are accepted because Microsoft's track and revoke covers Office files only, and encrypted PDFs do not open across clouds. Cross-cloud partners need both tenants' Microsoft cloud settings and the Rights Management app admitted, which become terms of each memorandum. The tenant key stays Microsoft-managed, recorded as a limit in the key register, since Double Key Encryption would stop cross-cloud partners.

Items to confirm on a live system:
- That the partner API's release job applies the label through the Information Protection SDK once it is built in Phase 3.
- That BYOK and Double Key Encryption availability in the DoD environment is as recorded.

## Artifacts

| Artifact | Kind |
|---|---|
| [The label mapper](https://github.com/jessestarkey/Kestrel/blob/main/infra/dlp/rights.py), with its test | Real, in this repository |
| [The key ownership register](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/keys/ownership.yaml), its rights management limit | Real, in this repository |
| [The KMP](https://github.com/jessestarkey/Kestrel/wiki/Key-Management-Plan), Section 2 | Real, in this repository |

## How It Was Verified

The decision test confirms the mapper wraps a row 4 Word document for an onboarded nation. It refuses a nation that has not onboarded, a nation the label does not name, a record outside row 4, and a PDF. The key ownership check confirms the limit is recorded.
