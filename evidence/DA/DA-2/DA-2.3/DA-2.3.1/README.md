# DA-2.3.1: SFTP/FTPS/HTTPS Enforcement

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-03-27, on the demo clock |
| Story | [DA-2.3](https://github.com/jessestarkey/Kestrel/issues/1013) |
| Issue | [#1014](https://github.com/jessestarkey/Kestrel/issues/1014) |
| Performed by | Platform Team, with the Data Team and Fleet Operations |
| Approved by | Configuration Control Board, [CCB-2027-098](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SC-8 (partial), SC-8(1) (partial) |

## What Was Done

KESTREL had no list of the paths its files travel, so nothing showed that each one used HTTPS or SFTP. A transfer register now names every data flow in the system description that carries files, sixteen in all. Twelve carry files in Phase 1, and four wait on the ground segment and the cross domain gateway in Phase 3. Each path names its protocol, the product that moves the files, and the phase it starts in.

Two paths use a product's own protocol. Veeam's data mover runs inside TLS, and the HSMs' remote file system moves security world files the HSMs have already encrypted. The register records why HTTPS or SFTP cannot replace either. Government media over F28 is not a network transfer, so Media Protection governs it instead.

No plaintext transfer was found to migrate, so no listener had to be turned off. The rule base already allowed no FTP, TFTP, or Telnet. To keep it that way, a check in the Validate infrastructure workflow has five rules:
1. Every path is a listed data flow over HTTPS or SFTP, or a recorded TLS product protocol.
2. Where the rule base carries a path's flow, it allows that protocol, and no rule or service allows FTP, TFTP, or Telnet.
3. Every Phase 1 path names Splunk sources, and says where each required field comes from.
4. SFTP paths rely on the SFTP subsystem's logging, and Ansible moves files to hosts only by SFTP.
5. The payload processing workstation's exception stays inactive and dated no later than 2028-12-31.

Its test proves that 12 broken copies of the register are rejected. Ansible's configuration now sets SFTP as its only transfer method, so the release pushes over F35 are logged like any other SFTP session.

Managed services in the cloud carry the same rule as the transfer paths. New Azure Policy definitions, written under DI-3.4.1, deny plain HTTP on App Service and function apps and report any whose FTP endpoint is not disabled. The feedback endpoints' functions will meet them when they arrive in Phase 3. Storage already denied plain HTTP under the cryptographic baseline initiative.

Items to confirm on a live system:
- That Ansible Automation Platform's execution environments read `transfer_method = sftp` from the project's `ansible.cfg`.
- That each Phase 3 path's protocol holds once the ground segment staging servers and the transfer gateway are built.

## Artifacts

| Artifact | Kind |
|---|---|
| [The transfer register](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/paths.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/transfer/check.py) and its test | Real, in this repository |
| [Ansible's configuration](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/ansible.cfg), with SFTP as the only transfer method | Real, in this repository |
| [The FTP](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-web-ftp-disabled.json) and [HTTPS-only](https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/azure/definitions/kestrel-web-https-only.json) policy definitions | Real, in this repository |
| A first Corelight review confirming no plaintext file transfer on the network | Notional |

## How It Was Verified

The check passes on the register and rejects each broken copy in its test. It reads the system description's flow table, the shared rule base, Splunk's source register, and the SSH hardening role's settings directly, so a change to any of them that breaks a rule fails the workflow.
