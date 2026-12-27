# AI-8.3.3: Vendor Security Posture Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-02-17, on the demo clock |
| Story | [AI-8.3](https://github.com/jessestarkey/Kestrel/issues/882) |
| Issue | [#885](https://github.com/jessestarkey/Kestrel/issues/885) |
| Performed by | Marcus Oyelaran, ISSM |
| Approved by | [CCB-2027-165](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SA-9 (partial), SR-6 (partial) |

## What Was Done

Marcus Oyelaran reviewed the security posture of the foundation model's provider, the one supplier behind a vendor API, and recorded the review in the vendor risk register. The review confirmed that Azure OpenAI is named in the Azure Government FedRAMP High and DoD IL5 audit scopes, the latter on the customer-managed key condition the tailoring already requires.

The public SOC 2 pages name Azure as the report's scope but list no services, so the provider was asked for its in-scope service list, recorded as a notional delivery. The review also covered exceptions, subprocessors, architecture and retirement notices, and the provider's incident notification commitment. It found no lapse. The next review is due by 31 December 2029.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor risk register, posture section](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/vendor-risk.yaml) | Real, in this repository |
| [The SOC 2 scope delivery](delivery-soc2-scope.md) | Notional |
| [AISP Section 2, Supplier security posture](https://github.com/jessestarkey/Kestrel/wiki/AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance) | Real, in this repository |

## How It Was Verified

- [The vendor risk check](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/check_vendor_risk.py) fails when a supplier behind a vendor API has no posture review by the ISSM, or when its next review is overdue or more than a year out. It also fails when a pending attestation names no delivery, or when a lapse is not a finding. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/test_check_vendor_risk.py) breaks each rule.
- The FedRAMP and IL5 scope statements were read from Microsoft's published audit scope pages, which the register cites.
