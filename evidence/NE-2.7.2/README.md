# NE-2.7.2: JIT Network Port Access

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [NE-2.7](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CM-7 (partial) |

## What Was Done

No cloud subnet carries a standing SSH or RDP rule. The check fails any network security group rule that allows port 22 or 3389 outside the just-in-time range, apart from two listed machine paths: git over SSH and the vulnerability scanner.

A Platform Team member asks for a port through the service desk's JIT Port Access request, naming an approved change or an open incident. A Platform Team lead approves it. The jit-port-access playbook then reads the approved requests and the VDI network security group, and jit.py decides what to open and close.

Each opening admits one port from the platform VDI pool to one session host subnet, for at most 3 hours. Closing runs before opening, so an expired rule frees its priority first. The hourly run is the backstop, and a refused request is reported to the service desk.

Defender for Servers was the selected product, but CCB-2027-075 holds it. Ansible Automation Platform carries the work instead, and the SIP selection now names it.

Items to confirm on a live system:
- The JIT Port Access request type and its approval step exist in Jira Service Management. Platform Team, by 2028-08-31.
- The automation account can write the VDI network security group through the management API in Azure Government. Platform Team, by 2028-08-31.

## Artifacts

| Artifact | Kind |
|---|---|
| [The remote access register](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/remote-access.yaml) and [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/check_remote_access.py), with its test | Real, in this repository |
| [The decision script](https://github.com/jessestarkey/Kestrel/blob/main/infra/network/jit.py), with its test | Real, in this repository |
| [The JIT playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/jit-port-access.yml) and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/jit-port-access.yml) | Real, in this repository |
| [CMP Section 10](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Management-Plan) | Real, in this repository |
| The first approved requests and the rules they opened | Notional |

## How It Was Verified

- The remote access check passes, and its test rejects a standing management port and a window longer than 3 hours.
- The decision script's test passes on 11 cases, including expired rules, unapproved requests, and the raw service desk and network forms.
- The playbook test confirms closing runs before opening and every API call hides its token.
