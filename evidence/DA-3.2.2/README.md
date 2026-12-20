# DA-3.2.2: CNSA 2.0 Algorithm Transition Planning

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DA-3.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Program Office (PMO ISSE), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | None, since no SP 800-53 control covers post-quantum transition planning |

## What Was Done

The PMO ISSE dated the move to CNSA 2.0 for every use in the cryptographic inventory, in the [transition plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/transition.yaml). Each of the 25 uses has a step.

- **Category and deadline.** Each step names its CNSA 2.0 equipment category, and its target is no later than that category's deadline. Signing must be exclusive by 2030, networking equipment by 2030, and the rest by 2033.
- **Waves.** Five waves follow KMP Section 1's order: signing, the program PKI, the datalinks, network equipment, then TLS, SSH, and RDP. Within a wave, a use protecting long-lived data moves first.
- **Gates.** Each step names the provider item or supplier it waits on, such as the Key Vault post-quantum signing item, Entrust, Palo Alto Networks, or the aircraft manufacturer.
- **Hybrid bridges.** Where a product offers hybrid key exchange first, the step uses it.
- **A separate symmetric track.** Four steps take AES-128 and SHA-1 uses to AES-256 and SHA-384, each tied to its inventory mitigation.
- **Milestones.** Four milestones, from supplier answers by March 2029 to every use moved by the end of 2033.

KMP Section 1 now carries the waves and milestones. The PMO ISSE also reviewed the inventory's mitigations, M1 to M12, whose review dates had passed, and set each next review for 2029-03-01.

## Artifacts

| Artifact | Kind |
|---|---|
| [The transition plan](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/transition.yaml) | Real, in this repository |
| [The transition check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_transition.py) | Real, in this repository |
| [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/test_check_transition.py) | Real, in this repository |
| [The inventory, with mitigations re-reviewed](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml) | Real, in this repository |
| Each supplier's post-quantum roadmap answer | Notional, would exist in a live system |

## How It Was Verified

- The [transition check](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/check_transition.py) confirms every inventory entry has one step before its category deadline, every gate is a known provider item or supplier, and the waves start in order. It also confirms no target, milestone, or mitigation review has passed on the clock, and that KMP Section 1 states every milestone. Its test proves 10 broken plans are rejected.
- The category deadlines are NSA's CNSA 2.0 timeline. NSA's own pages refused automated download, so the PMO ISSE confirms them against NSA's October 2026 FAQ at the first review.
- The inventory and non-compliance checks still pass.
