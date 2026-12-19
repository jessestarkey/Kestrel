# ID-5.2.1: AMP-to-Configuration Reconciliation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [ID-5.2](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Platform Team (Tier 0 administrators) |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | CA-7 (partial) |

## What Was Done

Thirteen determinations now name each value the AMP sets and KESTREL configures, with the AMP sentence that states it, the repository file that configures it, and the export that shows it running. The reconciliation compares them in two ways. On every change, the workflow compares the AMP with the repository. Each month, a Tier 0 administrator compares four exports with the repository and writes a variance report. The exports are ScubaGear's provider settings for Entra ID, the entitlement management assignment policies from Microsoft Graph, the CyberArk safes with their members, and the domain password policy.

The comparisons cover the sign-in frequency and persistent browser setting, Tier 0 and Tier 1 PIM activation windows, Tier 0 approval, eligibility expiry, and the disabled methods. They also cover the Global Administrator holders, safe rotation and dual control, domain lockout, and the VDI access package reviews. The ground control stations' settings are listed for Phase 3.

The first run found four places where the AMP said less than the configuration enforces. These were Tier 0 approval, the disabled methods, four of the eight dual-control safes, and the VDI access package reviews. ID-5.2.2 closed each by revising the AMP.

## Artifacts

| Artifact | Kind |
|---|---|
| [The determinations](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp-reconciliation.yaml), [the reconciliation](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/amp_reconcile.py), and [its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/identity/test_amp_reconcile.py) | Real, in this repository |
| [AMP, Compliance Verification Cross-Reference](https://github.com/jessestarkey/Kestrel/wiki/Account-Management-Plan#compliance-verification-cross-reference) | Real, in this repository |
| Each month's exports and variance report | Notional, attached to the month's cycle issue |

## How It Was Verified

- The test builds exports that match the repository in each tool's shape and confirms a live run finds nothing. It then catches each of 13 drifts, such as a longer sign-in frequency, a third Global Administrator, dual control removed, and a missing export. It also confirms a stale AMP sentence and an unrecorded disagreement fail the change check.
- Verified against vendor documentation: ScubaGear's AAD provider export keys (`conditional_access_policies`, `privileged_roles` with `Rules`, `authentication_method`, `privileged_users`) from its source, Microsoft Graph's `signInFrequency` and `persistentBrowser` session controls, and the PIM rule IDs and fields from Microsoft Learn. The CyberArk Safes and Safe Members field names, the Graph assignment policy `reviewSettings` shape, the Global Administrator role names in ScubaGear's `privileged_users`, and the lockout properties of `Get-ADDefaultDomainPasswordPolicy` could not be confirmed from documentation and are confirmed on the first live run.
