# DI-4.8.4: Patching and Updates

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-05-12, on the demo clock |
| Story | [DI-4.8](https://github.com/jessestarkey/Kestrel/issues/263) |
| Issue | [#267](https://github.com/jessestarkey/Kestrel/issues/267) |
| Performed by | IT Operations, with the Platform Team |
| Approved by | Configuration Control Board, [CCB-2027-103](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SI-2 (partial) |

## What Was Done

An Ansible playbook and role now patch RHEL hosts one ring at a time. The playbook reads the ring's hosts from the ring register, so the hosts patched are the hosts the register lists. The role writes the month's frozen snapshot of the Red Hat repositories from Artifactory, with signature checking on, and installs from it alone. Every ring therefore installs the same packages ring 1 proved.

Before installing, the role records the host's last dnf transaction as its known-good point. After installing, it reboots when needs-restarting reports a kernel or core library change, and it fails the host if a service named for it is not running. In ring 2 the play runs one host at a time and stops at the first failure.

A second play updates management controller firmware through Redfish's SimpleUpdate, one controller at a time, from an image mirrored in Artifactory under the patch month. Windows updates go through Configuration Manager's phased deployment from the ring register. The register also names the other paths: AKS node image channels, container rebuilds, VDI image replacement, the provider's database windows, and Panorama for network devices.

Items to confirm on a live system:
- That each BMC model accepts SimpleUpdate with an HTTPS image URI.
- That Artifactory's snapshot repositories exist for each month before ring 1 starts.

## Artifacts

| Artifact | Kind |
|---|---|
| [The patch playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/patch-servers.yml) and [the os_patching role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/os_patching) | Real, in this repository |
| [Its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/os-patching-settings.yml) | Real, in this repository |
| [The ring register](https://github.com/jessestarkey/Kestrel/blob/main/infra/vpmp/rings.yaml)'s Windows phases, vendor images, and other paths | Real, in this repository |
| Each month's Ansible Automation Platform job runs and Configuration Manager deployment status | Notional, would exist in a live system |

## How It Was Verified

ansible-lint passes on the role and playbook, and the settings test confirms the snapshot repositories, signature checking, and one-host-at-a-time production. The Redfish SimpleUpdate parameters are those of community.general's redfish_command module.
