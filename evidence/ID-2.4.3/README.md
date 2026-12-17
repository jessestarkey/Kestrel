# ID-2.4.3: Custom Non-Privileged Roles

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-2.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-3 (partial), AC-3(7) (partial), AC-6 (partial) |

## What Was Done

Three applications define their own authorization, so each now has a custom role with only the permissions its users need. The non-privileged baseline lists every permission each application offers and marks the administrative ones.

The analyst portal and the workbench each carry one Entra app role, held only by their own mission team's bundle group. The Entra root builds each registration with assignment required, so no default role exists.

The partner API's reader role is enforced in API Management, which maps each partner system's certificate to its nation. No custom role carries an administrative permission, and every permission left out has a recorded reason.

Items to confirm on a live system:
- The analyst portal and the workbench refuse a token without their app role, owned by Mission Team 1 and Mission Team 2, by 2028-09-30.
- The two applications move into the single sign-on register with their roles claim, owned by the Platform Team, by 2028-10-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The non-privileged baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/non-privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_non_privileged.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_non_privileged.py) | Real, in this repository |
| [The custom roles in the Entra root](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/custom-roles.tf) and [their test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/entra/tests/non-privileged.tftest.hcl) | Real, in this repository |
| The app role assignments in the tenant | Notional, would exist in a live system |

## How It Was Verified

- The non-privileged check passes, and its test rejects thirty broken models, including an administrative permission in a custom role and a team role held by another team.
- The Entra root's test confirms each app role is held only by its own team's group.
