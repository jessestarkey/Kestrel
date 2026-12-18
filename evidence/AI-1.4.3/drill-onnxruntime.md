# Fast-track suspension worksheet: ONNX Runtime

> **Notional system.** KESTREL is fictional. This worksheet is a tabletop drill of the fast-track suspension procedure, run on DATE-PENDING. ONNX Runtime was not suspended.

**Entry:** `onnxruntime`, library or framework. **Grounds:** a confirmed critical or high CVE.

**Suspended by:** ML Team lead, at once. **Confirmed by:** ISSO, within 24 hours.

## Models that rely on it

- cloud-detection: Cloud EO/IR and RF detection models
- onboard-detection: Onboard EO/IR and RF detection models

## Use cases affected

| Use case | Runs | Tier | Sponsor | Status |
|---|---|---|---|---|
| AIUC-002: Cloud detection | cloud-detection at uncertified | Moderate | Intelligence mission leads | approved |
| AIUC-001: Onboard detection | onboard-detection at uncertified | High | Intelligence mission leads | approved |

## Model versions whose AI-BOM names it

Not checked. Run again with --boms over the registry's AI-BOMs before removal is final.

## Enforcement

Add it to the PyPI remote's exclude pattern, and fail its pin in every lock file through the pin clock, within 24 hours of the ISSO's confirmation.

A deployment not remediated within the VPMP's deadline for the triggering severity goes to Risk Acceptance Process (RK-1.4) with a remediation deadline.
