# DI-2.3.1: Secure Decommissioning Procedures

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-2.3](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with Fleet Operations |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | MP-6 (partial), MP-6(1) (partial) |

## What Was Done

The decommissioning procedure is now a register, `infra/inventory/decommissioning.yaml`. It names each component class, from a cloud resource to an aircraft. For each, it sets how the class is retired, how its storage is sanitized, who does it, and what proves it was done. It names media types from the Media Protection Procedures rather than restating their methods, and its check requires every media type there to have a component that retires it. Key loaders had none, so the register adds them.

Every retirement reclaims the same things, from workload identities to log sources, and the register lists where each is recorded. A residue check reads those registers and every values file for any line still naming the retired asset. It also confirms the inventory marks it retired. The Decommissioning request holds that output and the certificate of sanitization, and closes only when the check finds nothing. CMP Section 3 now states the request, the approvers, the 90-day key retention, and the residue check.

Items to confirm on a live system:
- The service desk's Decommissioning request type carries the register's record fields, owned by the Platform Team, by 2028-12-15.

## Artifacts

| Artifact | Kind |
|---|---|
| [The decommissioning register](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/decommissioning.yaml) | Real, in this repository |
| [The residue check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/decommission.py) | Real, in this repository |
| [The register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/check_decommissioning.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/test_check_decommissioning.py) | Real, in this repository |
| [CMP, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| [Media Protection Procedures, Section 3](https://github.com/jessestarkey/Kestrel/wiki/Media-Protection-Procedures) | Real, in this repository |
| Each Decommissioning request, its certificate, and its residue check output | Notional, would exist in a live system |

## How It Was Verified

- The residue check finds a vault the rule base still names, passes a name nothing holds, and does not match a shorter name inside a longer one.
- The register check passes, and its test rejects 11 broken registers, such as a media type no component retires and a key retention apart from the vault module.
