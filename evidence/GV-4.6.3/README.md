# GV-4.6.3: Third-Party Model Registration in Authoritative Inventory

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [GV-4.6](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | ML Team, for the Program Office (chief engineer) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-8 (partial) |

## What Was Done

The foundation and embedding models are now registered in the application inventory, the stand-in for the Assets model records first-party models use. Each is a vendor-hosted record with its Assets key, vendor, model, pinned version, endpoint, owner, mission criticality, and classification.

Each record links to its AI tier and its vendor API terms rather than restating them, and lists the use cases certified on it, none yet. Every use case on the models now names the pinned version it runs, rather than unregistered. Microsoft confirmed the versions and their retirement dates (Notional delivery below).

## Artifacts

| Artifact | Kind |
|---|---|
| [The application inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/applications.yaml) | Real, in this repository |
| [The use case inventory](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/use-cases.yaml) | Real, in this repository |
| [The AI supplier register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_risk.py) and [test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_risk.py) | Real, in this repository |
| [The Azure OpenAI model delivery](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV-4.6.3/delivery-azure-openai-models.md) | Notional, labelled as such |

## How It Was Verified

- The check fails when a vendor-hosted record's version differs from the model integrity record's pin, or its tier or terms do not exist.
- The use case check fails when a use case runs a vendor model at a version its registration does not pin.
- It fails when a tiered model is left waiting rather than registered.
