# GV-2.4.3: Non-Acknowledgment/Violation Escalation Workflow

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-06-30, on the demo clock |
| Story | [GV-2.4](https://github.com/jessestarkey/Kestrel/issues/1389) |
| Issue | [#1392](https://github.com/jessestarkey/Kestrel/issues/1392) |
| Performed by | Marcus Oyelaran, ISSM, with IT Operations for the playbook |
| Approved by | The government AO, for the charter's Section 7, recorded in [CCB-2027-118](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | PL-4 (partial) |

## What Was Done

The ISSM defined two escalation paths, one for a missed signature and one for a breach, and gave each an access consequence rather than a reminder loop. For a missed signature, the daily sweep holds the account the day after the due date and disables every account the person holds. It also opens a task for the person's ISSO. A Tier 0 account is left to the Tier 0 administrators through a task. The person signs the current version on a form their team lead attaches, since a held person cannot sign in. The ISSO records it, and the next sweep clears the hold. If an account stays held for 30 days, the ISSO refers it to the team lead and the PSO, who decide whether the person still needs access.

For a breach, the ISSM records a Rules of Behavior Violation in the service desk and may hold every account the person holds at once, through the sweep's suspend mode. A breach that looks deliberate also goes to insider threat analytics, and to incident response if information was exposed. The ISSM refers every violation to the PSO, who decides any sanction with the person's government supervisor or performer management. That referral is where the matter leaves the security organization. A violation hold carries a name no prerequisite uses, so no sweep clears it, and only the ISSM lifts it after the PSO's decision.

A held account comes back only when nothing else keeps it out. Release re-enables it only if no other hold remains, it carries no re-proofing flag, and it is not parked in the Disabled OU after a departure. A held account stays in its team's OU with its groups, so its roles return with it.

## Artifacts

| Artifact | Kind |
|---|---|
| [`prerequisites.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.yaml), its `escalation` block | Real, in this repository |
| [`verify-prerequisites.yml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/verify-prerequisites.yml), its sweep, suspend, and lift modes | Real, in this repository |
| [The decider](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/prerequisites.py), [the register check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_prerequisites.py), and their tests | Real, in this repository |
| [The Governance Program Charter](https://github.com/jessestarkey/Kestrel/wiki/Governance-Program-Charter), Section 7, Non-acknowledgment and Violations | Real, in this repository |
| Violation records and PSO referrals | Notional |

## How It Was Verified

- The decider's test confirms that a release with a violation hold left keeps the account disabled, and that the sweep never releases a violation hold. It also confirms that a hold 30 days old is referred, and that a lapse reaches the person's Tier 0 account through a task.
- The register check rejects a violation path that ends inside the security organization, a violation hold a sweep could clear, and a referral period the charter does not state.
- The playbook test confirms that release and lift re-enable only an account with no re-proofing flag outside the Disabled OU.
