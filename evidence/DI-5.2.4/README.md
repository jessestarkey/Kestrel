# DI-5.2.4: Web Protection

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [DI-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team, with the Security Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-3 (partial) |

## What Was Done

Web protection now blocks malicious and phishing sites on every Windows host, and limits the administrative desktops to the sites they need. Web protection on Windows has three parts that work together. First, web threat protection blocks a malicious site in Edge through SmartScreen, which the Edge STIG enforces, and in every other process through network protection in block mode. Second, a web content filtering policy in the tenant blocks five categories on every device group, which the quarterly configuration review confirms against the register. Third, Edge on the privileged access workstations blocks every site but the administrative ones. The register lists the same kind of allowlist for the VDI desktops, which the host pool code takes when it is written.

Servers run no browser, and Linux web protection needs network protection in block mode, which Linux does not offer. RHEL hosts therefore rely on the hub firewalls' URL filtering and the DNS resolvers' filtering, as the register records. A web protection block raises the same Splunk finding as a network protection block.

Microsoft documents web content filtering under Defender for Endpoint Plan 1 and Plan 2, but does not state its availability in a DoD tenant. The register says so, and the first policy is confirmed in the portal before the review relies on it.

Items to confirm on a live system:
- That web content filtering is available in the DoD tenant, and the policy's categories as the portal shows them.
- A test phishing site blocked in Edge and in a second process on a privileged access workstation.

## Artifacts

| Artifact | Kind |
|---|---|
| [The host protection register](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/host-protection.yaml), its web content filtering policy and browser allowlists, and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/check_host_protection.py), with its test | Real, in this repository |
| [The PAW Edge allowlist](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/paw_baseline/defaults/main.yml) | Real, in this repository |
| [CMP, Section 7](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#7-endpoint-security-controls) | Real, in this repository |
| The tenant's web content filtering policy | Notional, would exist in a live system |

## How It Was Verified

- The host protection check fails if web protection on RHEL loses its reason or cover, if an allowlist in place names no file, if a planned one lists no sites or nothing left to do, or if the filtering policy blocks no category.
- Its test proves the last three.
