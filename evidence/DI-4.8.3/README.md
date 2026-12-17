# DI-4.8.3: Patch Testing, Staged Rollout, and Rollback

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#266](https://github.com/jessestarkey/Kestrel/issues/266) |
| Performed by | IT Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2 (partial), CM-2(3) (partial) |

## What Was Done

VPMP Section 3 already set three rings and their soaks, but nothing said which host sat in which ring or how each host was patched. A ring register now places every one of the inventory's 55 hosts on one path. Windows hosts take a Configuration Manager phase, RHEL hosts take an Ansible ring, and appliances and management controllers take their vendor's image through the same rings.

The register encodes the design's ordering rules. The alternate site's standbys sit in ring 1, ahead of their data center counterparts, and production splits into first and second nodes so the second node of each pair waits for the first. Each Windows phase defers at least its ring's soak and needs 95 percent success in ring 0 and full success after it. Linux ring 2 runs one host at a time.

Configuration Manager cannot start a phased deployment from an automatic deployment rule, as Microsoft's documentation states. The rule therefore only builds each month's software update group, so the month's set stays fixed, and IT Operations starts the phased deployment from that group. The VPMP now says so.

Rollback keeps two monthly known-good points per asset class, so a backout stays possible until the next month's patch has proved itself. A check holds the register to the inventory and to Section 3's soak table, and its test rejects 10 broken copies.

## Artifacts

| Artifact | Kind |
|---|---|
| [The ring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/rings.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/check_rings.py) and its test | Real, in this repository |
| [VPMP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Vulnerability-and-Patch-Management-Plan#3-patch-testing-staged-rollout-and-rollback), rings as code | Real, in this repository |
| The phased deployments and collections in Configuration Manager | Notional, would exist in a live system |

## How It Was Verified

The ring check passes against the inventory and the VPMP, and its test rejects every broken copy. The automatic deployment rule and phased deployment behavior, including success percentage, deferral, and the rule's exclusion from phased deployments, were read from Microsoft Learn's Configuration Manager pages.
