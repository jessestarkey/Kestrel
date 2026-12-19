# AP-5.10.1: Vulnerability Disclosure Policy Publication and Researcher Intake Channel

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AP-5.10](https://github.com/jessestarkey/Kestrel/issues/673) |
| Issue | [#674](https://github.com/jessestarkey/Kestrel/issues/674) |
| Performed by | Security Team, with the Program Office (PMO ISSE) |
| Approved by | Configuration Control Board, [CCB-2027-138](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | RA-5(11) (full) |

## What Was Done

KESTREL's internet-reachable endpoints are enrolled in the DoD Vulnerability Disclosure Program, and the program record holds its terms. The PMO ISSE settled scope and authorization language with program counsel and the PSO, and DC3 confirmed the scope in [its delivery](delivery-dc3.md). Every name in the public zone is in scope, up to and including its sign-in page, and the check holds the scope to the zone. The DoD policy's authorization statement is the safe harbor, and KESTREL adds no terms of its own. Denial of service, social engineering, physical testing, and reaching data beyond what proves a flaw are never allowed.

A security.txt file under RFC 9116 points researchers to the DoD program and its policy. It names each host's well-known path as a Canonical URL and expires on 2029-08-31, less than a year ahead, as the RFC recommends. The public zone is not yet published, so no endpoint is reachable from the internet yet. The record names the Platform Team to serve the file on every host by 2029-03-31, since the edge serves no static content today.

DC3 relays each report to the Security Team's monitored Jira queue, which the Security Team lead owns and the on-call analyst reads each business day. ASP Section 6 records the policy. RFC 9116's Contact, Expires, Policy, Canonical, and Preferred-Languages fields, its well-known path, and its HTTPS rule were checked against the RFC. DC3's pages could not be read, so the policy terms are confirmed in DC3's delivery.

## Artifacts

| Artifact | Kind |
|---|---|
| [The program record](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/program.yaml) and [security.txt](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/security.txt), with [the check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/check.py) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/vdp/test_check.py) | Real, in this repository |
| [ASP, Section 6](https://github.com/jessestarkey/Kestrel/wiki/Application-Security-Plan#6-runtime-protection-and-vulnerability-disclosure) | Real, in this repository |
| [DC3's enrollment and scope confirmation](delivery-dc3.md) | Notional |
| security.txt served at each host's well-known path | Notional, would exist once the public zone is published |

## How It Was Verified

- The check confirms the scope is the public zone's names and that the never-allowed testing is listed. It confirms security.txt has a Contact, one Expires after the clock and within a year, the program's Policy, and a Canonical URL for every host. An unserved file needs a reason, an owner, and a due date after the clock.
- Its test rejects a public host left out of scope, denial of service allowed, no contact, and two expiry dates. It also rejects an expired file or one more than a year ahead, a missing host, a different policy, and an unserved file with no owner.
