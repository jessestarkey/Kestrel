# DI-3.2.1: Virtual Desktop Golden Image

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-09-02, on the demo clock |
| Story | [DI-3.2](https://github.com/jessestarkey/Kestrel/issues/226) |
| Issue | [#227](https://github.com/jessestarkey/Kestrel/issues/227) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board |
| Controls supported | CM-2 (partial), CM-7 (partial) |

## What Was Done

One Windows 11 Enterprise multi-session image serves every host pool, and each pool adds only its own tools. Packer cannot place a cloud build VM on a dedicated host, so a build script makes a short-lived VM on the VDI spoke's dedicated hosts, in its own build subnet, with no public address.

Run Command hardens the VM through the Azure control plane, so it accepts no inbound connection. It fetches DISA's STIG GPO package and the LGPO tool from Artifactory over flow F41, refuses either if its checksum differs, and applies the Windows 11, Defender, firewall, and Edge STIG GPOs. It then removes the build account, generalizes the VM, and captures it as a new version in the VDI gallery. The VM, its disk, and its interface are deleted whatever the result.

The first build waits on the provider confirming the Windows 11 multi-session image and session hosts on dedicated hosts in Azure Government, which the inherited control check tracks.

## Artifacts

| Artifact | Kind |
|---|---|
| [The build script, its manifest, and its two Run Command scripts](https://github.com/jessestarkey/Kestrel/tree/main/infra/images/vdi) | Real, in this repository |
| [The VDI gallery and image definition](https://github.com/jessestarkey/Kestrel/tree/main/infra/landing-zone/vdi-images) | Real, in this repository |
| [Rule f41-vdi-image-build](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml), and flow F41 in [the system description](https://github.com/jessestarkey/Kestrel/blob/main/docs/01-system-description.md) | Real, in this repository |
| [The compute baseline check](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/check.py) and [its test of broken baselines](https://github.com/jessestarkey/Kestrel/blob/main/infra/images/test_check.py) | Real, in this repository |
| [CMP, Section 4, Hardening Baselines and Frameworks](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan#4-hardening-baselines-and-frameworks) | Real, in this repository |
| [Decision CCB-2027-016](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log), which meets the condition on CCB-2027-015 | Real, in this repository |
| The first build's log, the captured gallery version, and its SCAP Compliance Checker results in STIG Manager | Notional, would exist in a live system |

## How It Was Verified

- The compute check confirms the build VM runs on the dedicated hosts in the build subnet with no public address, the hardening checks each checksum, and only that subnet reaches Platform Prod, for F41. Its test rejects seven broken VDI builds.
- ShellCheck lints the build script, and the gallery's tests confirm its definition holds generalized images and is not shared. They run in the Validate infrastructure workflow.
