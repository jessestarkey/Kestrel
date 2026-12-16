# ID-4.7.2: Vendor Support Approval Workflows

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [ID-4.7](https://github.com/jessestarkey/Kestrel/issues/166) |
| Issue | [#168](https://github.com/jessestarkey/Kestrel/issues/168) |
| Performed by | Platform Team, with Kendra Voss (ISSO) |
| Approved by | Configuration Control Board, through AMP version NEXT and CCB-2027-095 |
| Controls supported | MA-4(3) (full), PS-7 (partial), MA-4 (partial) |

## What Was Done

A request rises through two approval levels. A team lead may grant up to 14 days on one team's systems, and the ISSM up to 30 days across teams, within the vendor account's own limit. A request no one decides within one business day goes to the ISSO on call. That ISSO may grant no more than a team lead and only when the lead is away and a mission service is down, and the lead reviews it within one business day. Tier 0 systems get no vendor access, only support over a Tier 0 administrator's shoulder.

Every session starts on a session host in the vendor VDI pool, which KESTREL builds to its own baseline. A new Conditional Access policy blocks vendor accounts from every cloud app except the ones that open that desktop. From the session host, the engineer requests an account in one of two new dual-control CyberArk safes, KESTREL-VendorPlatform or KESTREL-VendorFleet. The owning team's lead group approves each request, and a session lasts at most eight hours. The vendor account playbook now adds each vendor to the new KESTREL Vendor Support Engineers group, the only user of those safes.

## Artifacts

| Artifact | Kind |
|---|---|
| [The vendor support register](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/vendor-support.yaml) | Real, in this repository |
| [The vendor desktop policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/vendor-support.tf) | Real, in this repository |
| [The vendor support safes](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml) and [the vendor support group](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/roles.yaml) | Real, in this repository |
| The service desk workflow with its escalation timer, and the safes in the vault | Notional, would exist in a live system |

## How It Was Verified

- [The vendor support check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_vendor_support.py) fails if the levels exceed the account limit, if a session can exceed eight hours, or if escalation grants more than a team lead. It also fails if a vendor safe is not dual control, is Tier 0, or is approved by the wrong team.
- [The single sign-on test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/sso.tftest.hcl) proves vendors reach only the vendor desktop apps.
- [The privileged access check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), [the role check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_roles.py), and [the safe settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) pass with the new safes and group.
