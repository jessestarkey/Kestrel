# Delivery: GitGuardian's public monitoring perimeter for KESTREL

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from GitGuardian would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | GitGuardian, under KESTREL's public monitoring subscription |
| Delivered | The perimeter KESTREL asked for, set by GitGuardian's support desk (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSO), Priya Raman |
| Unblocks | NE-3.7.3 |

## What Was Delivered

GitGuardian's support desk set KESTREL's perimeter as the attack surface register records it. The perimeter matches commits whose author email is in the kestrel.mil domain, and developer profiles that name KESTREL as their company. KESTREL owns no public GitHub organization, so none is listed. The perimeter now shows in the workspace's public monitoring settings, read-only to KESTREL.

## What It Allows KESTREL to Build

- The intake job's hourly read of public incidents, and the leaked credential tickets (NE-3.7.3 and NE-3.7.4).

## Limits and Open Terms

- Public monitoring reads public GitHub and Docker Hub only. Paste sites and breach dumps stay with the CSSP.
- A change to the perimeter goes through GitGuardian's support desk again, and the register is updated in the same change.
