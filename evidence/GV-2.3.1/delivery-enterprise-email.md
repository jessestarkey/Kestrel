# Delivery: Enterprise Email for Training Notices

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery would plausibly contain, so the activities that waited on it can be built.

| Field | Value |
|---|---|
| Parties | The parent organization's enterprise email service, through its messaging office, and the performer's enterprise email service, through its IT department |
| Delivered | A relay agreement from each organization that accepts KESTREL's training notices and delivers them to its staff's organizational addresses, attached to each interconnection agreement (notional) |
| Delivery date | DATE-PENDING |
| Received by | IT Operations, with the Security Team (ISSM) for the notice content |
| Decision log | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |

## What Each Organization Delivered

Each organization agreed to relay mail from one KESTREL sender, the service desk's notification address, to its own staff. Neither relays mail to anyone outside its staff, so each person's notices reach the address their personnel record carries.

- **Relay.** The service desk sends through each organization's relay over authenticated SMTP with TLS. Each relay accepts mail only from the service desk's sending host and only for its own domain.
- **What may be sent.** Training reminders, suspension and restoration notices, and the notice of proofing. A message names the course and its due date, and carries no CUI.
- **Phishing exercises.** Each organization runs simulated phishing exercises for its staff and agreed to exempt KESTREL's sender from its own blocking rules, so a real notice is not mistaken for an exercise.

## What It Allows KESTREL to Build

- Baseline Security Awareness Training, whose reminders reach each person before a course lapses.
- Training Completion Tracking and Enforcement, which suspends a lapsed account and tells the person why.
- Role-Based Specialized Training, whose curricula are announced and reminded through the same path.

## Limits and Open Terms

- Neither organization shares its phishing exercise results with KESTREL yet. Results that target follow-up training belong to Simulated Social Engineering Exercise in Phase 2, and need a further term in each agreement.
- A reminder is a courtesy. A relay outage delays a reminder, never a suspension.
- CSSP analysts and penetration testers receive notices at the addresses their own agreements name, and those organizations relay them under the same terms.
