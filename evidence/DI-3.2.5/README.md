# DI-3.2.5: Baseboard Management Controller (BMC) Hardening

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-08-26, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#231](https://github.com/jessestarkey/Kestrel/issues/231) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-6 (partial), IA-5 (partial), CM-2 (partial) |

## What Was Done

The bmc_hardening role brings each physical server's management controller to its baseline through the DMTF Redfish standard, so it does not depend on the server's vendor. It creates one KESTREL account whose password CyberArk holds and rotates, then disables the vendor's default account. It sets lockout after three failed sign-ins, and turns off IPMI, Telnet, SSH, HTTP, SSDP, SNMP, and virtual media, leaving only HTTPS.

Each controller is addressed on its site's out-of-band management network. The controllers keep the time settings they ship with, since the out-of-band networks have no path to the time servers yet.

## Artifacts

| Artifact | Kind |
|---|---|
| [The bmc_hardening role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/bmc_hardening), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-bmc.yml), and the controllers in [the inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/inventories/datacenter/hosts.yml) | Real, in this repository |
| [The settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/bmc-hardening-settings.yml) | Real, in this repository |
| [The compute baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/test_check.py) | Real, in this repository |
| [CMP, Section 4, Hardening Baselines and Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [Decision CCB-2027-015](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| Each controller's first run, and the vendor default password vaulted in CyberArk on receipt | Notional, would exist in a live system |

## How It Was Verified

- The settings test confirms every legacy service is off, accounts lock after three failures, and every controller is on its site's out-of-band network with its default account named.
- The compute check confirms each controller's address lies in its site's out-of-band range in the segment plan, and its test rejects a controller on a production network. They run in the Validate infrastructure workflow.
