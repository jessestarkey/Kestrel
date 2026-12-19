# RS-1.4.1: Cloud-Native Threat Protection Platform Security Contact Configuration

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | CLOCK-PENDING, on the demo clock |
| Story | [RS-1.4](https://github.com/jessestarkey/Kestrel/issues/STORY-PENDING) |
| Issue | [#ISSUE-PENDING](https://github.com/jessestarkey/Kestrel/issues/ISSUE-PENDING) |
| Performed by | Security Team (ISSM), with the Platform Team |
| Approved by | Configuration Control Board, [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | IR-7(2) (partial) |

## What Was Done

Defender for Cloud's security contact on the hub and on every spoke subscription is now set in code. Each root names the Security Team's monitored address and the CSSP's operations center, with a shared phone number, and mails alerts to them rather than to the subscription's owners, who are named people. Microsoft's REST reference accepts only the contact name default and separates addresses with a semicolon in its examples, so the roots join the addresses that way.

The contact register records every contact KESTREL keeps with an outside provider. Beside the subscriptions, it lists the Entra ID tenant's technical and security notification contact, the Azure support agreement's security contact, Splunk's and Palo Alto Networks' advisory subscriptions, and the CSSP annex's contact. Each names only role addresses, whose members and monitors are recorded. The azuread provider cannot set the tenant's contacts, so a Tier 0 administrator sets them in the Entra admin center.

Microsoft limits Defender for Cloud's alert mail to four high-severity messages a day for each address. The contact is therefore a second path, since every Defender alert already reaches Splunk through the security workspace.

Items to confirm on a live system:
- The contact on each subscription, and whether the provider version in use accepts two addresses joined by a semicolon.
- The tenant and support agreement contacts, at the first review.

## Artifacts

| Artifact | Kind |
|---|---|
| [The hub's](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/hub/defender.tf) and [each spoke's](https://github.com/jessestarkey/Kestrel/blob/main/infra/landing-zone/spoke/defender.tf) security contact, with their tests | Real, in this repository |
| [The contact register](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/contacts.yaml), with [its check](https://github.com/jessestarkey/Kestrel/blob/main/infra/response/check_contacts.py) and its test | Real, in this repository |
| [IRP Section 3](https://github.com/jessestarkey/Kestrel/wiki/Incident-Response-Plan#3-reporting-notification-and-external-communications) | Real, in this repository |
| The contacts in the tenant and the vendor portals | Notional, would exist in a live system |

## How It Was Verified

- The hub and spoke tests confirm the contact is named default, mails alerts, does not mail the owners, and names at least the two role addresses.
- The contact check confirms every contact names only monitored role addresses, the roots' values match the register, and each root mails the contact rather than the owners. Its test rejects a person's mailbox, an unmonitored role address, a spoke contact that differs, a hub with no contact, and a root that mails the owners.
