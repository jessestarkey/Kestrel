# Delivery: DoD CAC Issuance for KESTREL Personnel

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold. This record is invented to show an outside delivery on the demo clock.

| Field | Value |
|---|---|
| Party | DoD, through DMDC's DEERS and RAPIDS and the DoD ID card offices that use them |
| Delivered | The CAC issuance path for KESTREL personnel: Trusted Agent appointments for the program office in DMDC's Trusted Associate Sponsorship System, and issuance of the first performer cards |
| Delivery date | DATE-PENDING |
| Received by | The Program Office, with IT Operations |
| Decision log | [CCB-PENDING](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |

## What DoD Delivered

DMDC appointed the program office's Trusted Agents in the Trusted Associate Sponsorship System, so the program office can sponsor each performer for a CAC. A DoD ID card office then proofs each sponsored person in person through RAPIDS, against their DEERS record, and issues the card. Government staff already hold their own component's card, and the CSSP and the penetration testing provider sponsor their own staff.

DoD issues, renews, and revokes every CAC. KESTREL issues none, as the credential register records. KESTREL's part begins when a card exists: it verifies the sponsorship, binds the card to the account by issuer and serial number for the domain and by principal name for Entra ID, and marks the account.

## What It Allows KESTREL to Build

- Identity Assurance Level Determination, since every CAC holder's proofing is in-person proofing at IAL3 that KESTREL relies on and does not repeat.
- Sponsor/Nomination and Identity Verification, since the card's sponsorship is the nomination KESTREL requires.
- Binding to Authoritative Source, since each card carries the DoD ID number that anchors the account.
- Address Confirmation, since the address of record comes from the authoritative record, not the enrollment.

## Limits and Open Terms

- The program office revokes a performer's sponsorship the same day as a departure, and DoD revokes the card. KESTREL removes the binding itself within 24 hours without waiting.
- A DoD ID card office outage stops new performers from being onboarded, while existing cards keep working.
- The CAC PIN reset workstations DMDC provisions to IT Operations' appointed trusted agents are delivered separately.
