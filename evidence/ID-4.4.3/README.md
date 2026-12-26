# ID-4.4.3: Privileged Session Recording and Monitoring

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2027-10-24, on the demo clock |
| Story | [ID-4.4](https://github.com/jessestarkey/Kestrel/issues/147) |
| Issue | [#150](https://github.com/jessestarkey/Kestrel/issues/150) |
| Performed by | Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board |
| Controls supported | AU-14 (partial), AU-14(3) (partial), SI-4(20) (partial), AC-17(4) (partial) |
| Revised | 2030-06-10, by Kendra Voss, ISSO. SI-4(20) (partial) and AC-17(4) (partial) were added to Controls supported on 2030-04-24 under POAM-2030-008, since recorded sessions are how remote privileged commands are monitored. The work and its date above are unchanged |

## What Was Done

The Master Policy records and saves every brokered session, and the recordings are kept in the vault under the safe's retention. ISSOs can watch any privileged session live from the PVWA and end it. The vault's and session manager's records go to Splunk through the CyberArk source in the source register, so privileged activity sits beside the rest of the audit trail.

## Artifacts

| Artifact | Kind |
|---|---|
| [The privileged access policy](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/privileged.yaml), [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/check_privileged.py), and [its test of broken policies](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_check_privileged.py) | Real, in this repository |
| [The CyberArk safes role](https://github.com/jessestarkey/Kestrel/tree/main/infra/ansible/roles/cyberark_safes), [its playbook](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/cyberark-safes.yml), and [its settings test](https://github.com/jessestarkey/Kestrel/blob/main/infra/ansible/tests/cyberark-safes-settings.yml) | Real, in this repository |
| [The source register](https://github.com/jessestarkey/Kestrel/blob/main/infra/splunk/sources.yaml), CyberArk entry | Real, in this repository |
| [AMP, Section 10, Privileged Access Management](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#10-privileged-access-management), version 1.3 | Real, in this repository |
| [Decision CCB-2027-027](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) in the Configuration Control Board decision log | Real, in this repository |
| The session recordings, and the CyberArk records in Splunk | Notional, would exist in a live system |

## How It Was Verified

- The privileged access check confirms the file matches AMP Section 10, and a test proves nine broken policies are rejected, including recording turned off. Both run in the Validate infrastructure workflow on every change.
