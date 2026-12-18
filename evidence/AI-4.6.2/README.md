# AI-4.6.2: Dependency Update/Patch Policy Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-08-05, on the demo clock |
| Story | [AI-4.6](https://github.com/jessestarkey/Kestrel/issues/767) |
| Issue | [#769](https://github.com/jessestarkey/Kestrel/issues/769) |
| Performed by | ML Team, on Platform Team tooling |
| Approved by | Configuration Control Board, [CCB-2027-128](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None of its own, since it supports AI Framework/Library Dependency Scanning Integration |

## What Was Done

VPMP Section 1 already set how long a vulnerable training pin may stay, by remediation tier. [the training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml) now repeats that clock, and [the pin gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_pins.py) enforces it when a job is submitted.

A 3-day finding stops new runs at once. A 14-day finding may run for 30 days and a 60-day finding for 90, allowing time to retrain and revalidate. Every other finding waits for the next planned upgrade, at most 180 days.

The ML Team reports every pin's age to the ISSO each month, beside the VPMP's own reporting.

Items to confirm on a live system:
- The VPMP tiering job exports each training image's tiered findings where the pin gate reads them, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The pin gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/training_pins.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_training_pins.py) | Real, in this repository |
| [The training pipeline register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/training.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) | Real, in this repository |
| The monthly pin reports | Notional, would exist in a live system |

## How It Was Verified

- The pin gate's test decides 13 cases correctly against a fixed date, including a finding on another version and an unknown tier.
- [The training pipeline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_training.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_training.py) fail when the clock differs from the VPMP's table or names other tiers.
