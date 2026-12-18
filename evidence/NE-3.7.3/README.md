# NE-3.7.3: Leaked Credential and Exposed Secret Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-3.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AU-13 (partial), AU-13(1) (partial) |

## What Was Done

GitGuardian's public monitoring watches public GitHub commits, public gists, and public Docker Hub image layers for KESTREL's secrets. Its perimeter matches the kestrel.mil email domain and the program's name. GitGuardian sets the perimeter through its support desk, so the attack surface register records what was asked for, and the delivery below records what was set.

GitGuardian does not watch paste sites, breach and combolist dumps, or criminal marketplaces. The SIP's tailoring had said it did, and it is corrected. Those sources are covered by the CSSP's threat intelligence, whose reports of KESTREL credentials the Security Team enters by hand.

The intake job reads GitGuardian's public incidents each hour and opens a ticket for each new one as a leaked credential. That class takes the VPMP's forensic triage tier, 3 days, because the credential may already have been used. The ticket tells the owner to revoke and rotate it within 24 hours under the KMP first.

Items to confirm on a live system:
- GitGuardian's public incidents endpoint and fields, which the job reads as placeholders until confirmed, owned by the Security Team, by 2028-11-30.

## Artifacts

| Artifact | Kind |
|---|---|
| [The attack surface register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/attack-surface.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_attack_surface.py) | Real, in this repository |
| [The intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/exposure.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/test_exposure.py) | Real, in this repository |
| [GitGuardian's perimeter setting](delivery-gitguardian-perimeter.md) and [the CSSP's leak reporting](delivery-cssp-leak-reporting.md) | Notional deliveries |
| [VPMP, Section 1](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#1-remediation-timeframes-by-asset-class) | Real, in this repository |
| GitGuardian's incidents and the resulting tickets | Notional, would exist in a live system |

## How It Was Verified

- The intake job's test confirms a leaked token becomes a leaked credential ticket for the Security Team, due in 3 days and naming the 24-hour revocation, and that a finding seen twice opens one ticket.
- The attack surface check's test rejects a leaked credential on a slower tier or revoked later than a day, and a leak perimeter on another domain.
- GitGuardian's documentation confirms public monitoring reads public GitHub commits, gists, and Docker Hub layers, that its perimeter is set from company names, email domains, and organizations through support, and that its API is at api.gitguardian.com.
