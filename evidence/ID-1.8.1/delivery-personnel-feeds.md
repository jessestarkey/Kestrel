# Delivery: Personnel Feeds from the Parent Organization and the Performer

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. This record is invented to show an outside delivery on the demo clock.

| Field | Value |
|---|---|
| Parties | The parent organization's personnel office, for its personnel system, and the performer's human resources office, for its personnel system |
| Delivered | A signed daily full extract of KESTREL staff and a termination event for each separation, from each organization, under a feed agreement attached to each interconnection agreement (notional) |
| Delivery date | DATE-PENDING |
| Received by | IT Operations, with the Program Office for the agreements |
| Decision log | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |

## What Each Organization Delivered

Each organization agreed to send the same format, so one decider reads both. The parent organization covers government staff assigned to KESTREL, and the performer covers its own staff. Neither sends anyone else, and the CSSP and penetration testers have no feed.

- **Full extract.** A CSV file of every person currently assigned to KESTREL, delivered by 05:00 daily. The extract carries one row per person, with these fields: DoD ID number, surname, given name, team, affiliation, personnel category from DEERS, citizenship as an ISO 3166-1 alpha-3 code, organizational email address, state, and separation date.
- **Termination event.** A file in the same format, holding only the separated person's row, delivered within four hours of the organization recording the separation.
- **Signature.** Each file arrives with a detached CMS signature made with the sending office's DoD PKI certificate, and an unsigned or altered file is refused.

## What It Allows KESTREL to Build

- Authoritative Source Synchronization, which stages new people and writes changed records from the extract.
- Deprovisioning-on-Termination Automation, which disables a departed person's accounts within 24 hours of a termination event or an absence from the extract.
- Provisioning-on-Enrollment Automation, which needs a staged account before a card can be bound.

## Limits and Open Terms

- The performer's departure timeline in its interconnection agreement still governs when its staff must be reported, and four hours is the outer limit both offices accepted.
- The network path that carries the files to the data center is not yet built. It needs a flow in the system description, a transfer path, and a firewall rule before the first live extract.
- A person reassigned off KESTREL but still employed is reported by their absence from the next full extract, which the sync treats as a departure.
