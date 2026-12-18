# NE-3.7.2: Shadow IT and Unsanctioned Cloud Resource Discovery

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team, with the Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(4) |

## What Was Done

Asset Inventory and Discovery already reports every subscription in KESTREL's tenant outside the KESTREL management group. This activity adds the block. The management root now builds a quarantine management group under the tenant root, with one enforced policy that denies every resource. A Tier 0 administrator sets the tenant's default management group for new subscriptions to it, so a subscription created outside the landing zone can run nothing until the Platform Team enrolls or cancels it.

The quarantine's name leaves out "kestrel", because the existing query treats any chain containing that word as sanctioned. The check fails if the name ever includes it. The tenant also requires write permission to create management groups, and refuses subscriptions moved into or out of the directory. The attack surface register records each of these tenant settings, since the provider for OpenTofu does not manage them.

Outside the cloud tenant, the attack surface service reports any internet-facing service attributable to KESTREL that is not in the public zone, as an unrecorded asset. Each finding is a ticket under Exposure Finding Remediation Tracking, and the monthly review runs the unsanctioned subscription query as well.

Items to confirm on a live system:
- The four tenant settings are applied as recorded and are available in Azure Government, owned by the Platform Team (Tier 0 administrators), by 2028-10-31.
- The management root applies the quarantine group and its policy from a privileged access workstation, owned by the Platform Team (Tier 0 administrators), by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The quarantine group and its policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/quarantine.tf) and [the management root's tests](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/management/tests/management.tftest.hcl) | Real, in this repository |
| [The attack surface register's tenant settings](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/attack-surface.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_attack_surface.py) | Real, in this repository |
| [The unsanctioned subscription query](https://github.com/jessestarkey/Kestrel/blob/main/infra/inventory/queries/unsanctioned-subscriptions.kql) | Real, in this repository |
| The tenant's hierarchy and subscription policy settings | Notional, would exist in a live system |

## How It Was Verified

- The management root's tests confirm the quarantine sits under the tenant root, its name leaves out kestrel, and its enforced policy denies every resource type.
- The attack surface check's test rejects a register that leaves new subscriptions at the root or allows subscriptions to be moved in.
- Microsoft's documentation confirms the default management group and authorization settings, and the subscription policies for subscriptions entering and leaving a directory. It does not state their availability in Azure Government, which stays a confirm item.
