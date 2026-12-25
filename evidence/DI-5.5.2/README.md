# DI-5.5.2: Automated Investigation and Response

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2029-12-28, on the demo clock |
| Story | [DI-5.5](https://github.com/jessestarkey/Kestrel/issues/304) |
| Issue | [#306](https://github.com/jessestarkey/Kestrel/issues/306) |
| Performed by | Security Team, with the Tier 0 administrators |
| Approved by | [CCB-2027-191](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-4(1) (partial) |

## What Was Done

The endpoint response baseline now records what automated investigation and automatic attack disruption may do alone. Microsoft retired the separate automated investigation experience in September 2026 and folded it into Defender's default protection, while the device group automation levels still decide whether a remediation runs or waits. The remediations are the six Microsoft lists, from quarantining a file to disabling a driver. Non-production hosts remediate alone, and on production an EDR Responder approves each one in the Action center. The on-call analyst reads that queue each business day, since Microsoft drops a pending action after seven days.

Attack disruption gets three bounds. First, Tier 0 and untagged hosts run no automated response, which also keeps attack disruption away from them. Second, a policy application on the production tag turns off device containment and isolation there. Third, the break-glass accounts are user exclusions, so recovery never depends on an account disruption has disabled. CMP Section 7 states the scope and approval boundaries.

Items to confirm on a live system:
- That automatic attack disruption and its policy applications, which Microsoft marks as a preview, are offered in the DoD tenant. If they are not, the Configuration Control Board decides whether production moves to No automated response.
- That the automation levels still govern remediation approval after Microsoft's change.

## Artifacts

| Artifact | Kind |
|---|---|
| [The endpoint response baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/response.yaml), automated_response, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_response.py), with its test | Real, in this repository |
| [CMP Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan), Automated investigation | Real, in this repository |
| The policy application and user exclusions in the DoD tenant | Notional |

## How It Was Verified

- `check_response.py` rule (9) holds the approvals to a responder group reading the queue before the timeout. It also requires attack disruption to exclude every group no playbook isolates, a policy application turning off every device action on production, and every break-glass account among the user exclusions. Its test rejects each of these broken.
- Microsoft's Defender for Endpoint and Defender XDR documentation was read for the automation levels, the seven-day pending timeout, the 10-device expansion approval, the remediation list, and attack disruption's actions and exclusions.
