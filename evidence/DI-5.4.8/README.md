# DI-5.4.8: EDR Sensor Deployment

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-01-07, on the demo clock |
| Story | [DI-5.4](https://github.com/jessestarkey/Kestrel/issues/293) |
| Issue | [#301](https://github.com/jessestarkey/Kestrel/issues/301) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | SI-4 (partial) |

## What Was Done

Every server and privileged access workstation onboards to Defender for Endpoint in the Microsoft 365 DoD tenant, straight over F29. The RHEL image installs the sensor from Microsoft's repository, mirrored in Artifactory, and sets its engine, but never onboards. Each server onboards when it is provisioned, so no two servers share the image's device identity. Windows Server and Windows 11 carry the sensor already, so they only onboard. Ansible Automation Platform holds the onboarding packages as credential files.

The SIP selected Azure Arc and Defender for Servers to reach the data center. Microsoft's documentation confirms Defender for Endpoint supports a DoD tenant directly, but does not confirm Defender for Cloud in Azure Government reporting to one, or Arc in the US Gov regions. CCB-2027-075 holds Arc and Defender for Cloud until it does.

Two classes are not onboarded yet. The VDI session hosts onboard in their host pool build, which has not happened. AKS nodes cannot run the server sensor, and their runtime sensor is Defender for Containers, which DE-2.3 decides. Firewalls, HSMs, management controllers, and Infoblox appliances take no agent, and the baseline records what covers each.

## Artifacts

| Artifact | Kind |
|---|---|
| [The defender_endpoint role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/defender_endpoint), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/onboard-defender.yml), and [the RHEL image playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/image-rhel9.yml) | Real, in this repository |
| [The endpoint coverage baseline](https://github.com/jessestarkey/Kestrel/blob/main/infra/endpoint/coverage.yaml) | Real, in this repository |
| [The SIP's DI-5.4 record](https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/03-device-and-infrastructure.md), version 0.20 | Real, in this repository |
| The device inventory in the DoD tenant's portal | Notional, would exist in a live system |

## How It Was Verified

- The endpoint coverage check fails if an inventory host belongs to no class or exclusion, or if the onboarding playbook misses a host a class onboards at provisioning.
- It fails if the RHEL image would onboard, so a cloned server would share its identity.
- ansible-lint passes on the role, and the Packer template validates with the image playbook.
