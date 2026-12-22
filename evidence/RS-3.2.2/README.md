# RS-3.2.2: Account and Access Control Automation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-12-31, on the demo clock |
| Story | [RS-3.2](https://github.com/jessestarkey/Kestrel/issues/1257) |
| Issue | [#1259](https://github.com/jessestarkey/Kestrel/issues/1259) |
| Performed by | Security Team, with IT Operations |
| Approved by | Configuration Control Board, [CCB-2027-159](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-2(3) (partial), AC-2(13), IR-4 (partial), IR-4(2) |

## What Was Done

Splunk SOAR now contains a person's account through three new playbooks. The account containment register sets two triggers, each recorded by the incident lead. A compromised account is contained alone. A holder identified as a significant risk loses every account carrying their DoD ID number, which meets AC-2(13)'s defined period of 1 hour from the determination.

Every person account is synchronized from Active Directory, which is its source of authority. Batch 14's playbook disabled the account in Entra ID, which a synchronized account does not allow. The disable now runs in Active Directory through the contain-account job template in Ansible Automation Platform, which marks each account with its incident. SOAR then revokes the Entra ID sessions and refresh tokens, and strips every eligible and active administrative group membership through PIM for Groups. A Tier 0 account becomes a task for the Tier 0 administrators within the same hour.

SOAR's Entra identity gave up User.EnableDisableAccount.All and gained the two PIM for Groups Remove permissions. Those delete a membership schedule and cannot create one, so the identity can strip a privilege but never grant one. The Ansible Automation Platform account SOAR uses may execute the containment job template and nothing else.

Reinstatement belongs to IT Operations, on the incident lead's release and after eradication's rotation. The job re-enables only accounts marked with the same incident, so it never undoes the personnel sync or dormancy. Administrative memberships return only through a new access request.

The seven SOAR identities are now in the non-person entity inventory, with an owner and their credentials, which meets the first open condition of CCB-2027-155. The identity guard reads SOAR's identities from the inventory rather than from a fixed list. Every incident record pattern now reads INC-YYYY-NNNN, which meets the second condition. The evidence store, the change record's privileged citation, its PIM detection, and the improvement register all moved to it, and a new check holds the five patterns together.

This activity does not depend on the Panorama quarantine group, which network isolation uses.

Microsoft Learn was checked for each Graph call. PIM for Groups schedule requests take the adminRemove action and are available in the US Government L5 (DOD) cloud. PrivilegedEligibilitySchedule.Remove.AzureADGroup and PrivilegedAssignmentSchedule.Remove.AzureADGroup are described as deleting schedules only. The user update page states that the source of authority limits what can change on a synchronized user.

Items to confirm on a live system:
- That the job template's survey accepts only the four answers, and that SOAR's Ansible Automation Platform app launches it with them.
- That a session revocation on a synchronized account takes effect in Defender XDR and every single sign-on application within the hour.

## Artifacts

| Artifact | Kind |
|---|---|
| [The account containment register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/account-containment.yaml), [its decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/account_containment.py), and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_account_containment.py), with its test | Real, in this repository |
| [The contain-account job template](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/contain-account.yml), with [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/contain-account.yml) | Real, in this repository |
| [The playbook register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/playbooks.yaml), with the three account playbooks and the Entra and Ansible identities | Real, in this repository |
| [The non-person entity inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/workloads.yaml), application identities section | Real, in this repository |
| [The incident ID check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_incident_ids.py) | Real, in this repository |
| [IRP Section 5](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#5-containment-authorities), containing an account | Real, in this repository |
| The job template and the SOAR identities in the live tenant | Notional, would exist in a live system |

## How It Was Verified

- The account containment check confirms each trigger has its playbook and scope, each playbook disables before it revokes and revokes before it strips, and the period is 1 hour.
- It confirms the Entra identity holds only the Remove schedule permissions and every SOAR identity is in the inventory.
- Its test confirms 13 decisions, including a Tier 0 account sent to a task and another incident's containment left alone, and rejects 11 broken copies.
- The playbook check, its test, the guard test, and the non-person entity governance check pass with the changes.
