# DA-2.3.2: SSH/RDP Hardening for Remote Management Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DA-2.3](https://github.com/jessestarkey/Kestrel/issues/1013) |
| Issue | [#1015](https://github.com/jessestarkey/Kestrel/issues/1015) |
| Performed by | Platform Team, with the Tier 0 administrators |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | AC-17(2) (partial) |

## What Was Done

The STIGs already set most of SSH and RDP, but left three gaps against the KMP. First, the STIG's FIPS crypto policy still let SSH use AES-128, SHA-256 MACs, and curves other than P-384, which the cryptographic inventory carried as mitigation M6. Second, SSH still accepted passwords where the STIG allows them. Third, RDP had no Network Level Authentication requirement and used a self-signed certificate.

A new Ansible role, `remote_access_hardening`, closes them, and runs after the STIG role on every RHEL 9 server and both golden images.
- On RHEL 9, it adds a crypto policy module and sets `FIPS:KESTREL-CNSA`. SSH then offers only AES-256 in GCM or CTR mode, SHA-512 MACs, ECDH on P-384, and the 4096-bit and 8192-bit Diffie-Hellman groups. It adds a P-384 host key, since RHEL's default ECDSA key is P-256.
- Its sshd drop-in sorts ahead of Red Hat's own and turns off password and keyboard-interactive sign-in, root login, and agent, TCP, and X11 forwarding. It also sets `LogLevel VERBOSE`, so each sign-in records the key used.
- On each run it reads the generated OpenSSH configuration and `sshd -T`, and fails a host offering anything else.
- On Windows Server, it sets NLA, TLS as the security layer, no clipboard or printer redirection, and a certificate from the `KESTRELWorkloadTLS` profile. It also asserts the four Remote Desktop rules the STIG GPOs set, WN22-CC-000350 to WN22-CC-000380. A new playbook applies it to every running Windows server, and the Windows image takes it too.

The narrower SSH lists fail the exact-list comparisons in RHEL-09-255065 and RHEL-09-255075, and the bare-FIPS policy rule. The STIG role's tailoring now deselects those three rules for every server, each with its reason, pending the board's approval. The role's own verification checks the lists in their place.

The cryptographic inventory now records SSH as CNSA 1.0, and its check fails if the role ever allows more. It adds RDP as a residual entry with mitigation M12, because Schannel's default suites still include AES-128 and P-256. KMP Section 1 now records both the SSH and the RDP settings.

Items to confirm on a live system:
- That `update-crypto-policies --set FIPS:KESTREL-CNSA` yields only the expected ciphers, MACs, and key exchanges in `opensshserver.config`, and leaves no group exchange.
- That the SCAP Security Guide's rule IDs for the three deviations match the installed data stream, and that `enable_fips_mode` accepts the policy.
- That CyberArk holds an SSH key for every RHEL account it brokers, before password sign-in is turned off.
- That `UserAuthentication`, `SecurityLayer`, and `CertTemplateName` under the Remote Desktop policy key take effect, and that each server enrolls its certificate.

## Artifacts

| Artifact | Kind |
|---|---|
| [The `remote_access_hardening` role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/remote_access_hardening), with [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/remote-access-settings.yml) | Real, in this repository |
| [The RHEL 9 STIG role's shared deviations](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/roles/stig_rhel9/defaults/main.yml) | Real, in this repository |
| [The RDP playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/harden-rdp.yml) | Real, in this repository |
| [The cryptographic inventory](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/inventory.yaml), entries `rhel-ssh` and `windows-rdp` | Real, in this repository |
| The first verification run across every RHEL 9 server, and the first RDP read-back | Notional |

## How It Was Verified

The settings test renders the crypto policy module and the sshd drop-in, and asserts the CNSA lists, key-only sign-in, and the RDP values. It also asserts the three deviations, and that every RHEL 9 playbook and image runs the role after the STIG. ansible-lint passes on the whole Ansible tree with no warnings. The SSH and RDP rule IDs and values were checked against the DISA RHEL 9 STIG V2R10 and Windows Server 2022 STIG V2R11, through stigviewer.com's copies. The crypto policy module syntax was checked against the upstream crypto-policies manual.
