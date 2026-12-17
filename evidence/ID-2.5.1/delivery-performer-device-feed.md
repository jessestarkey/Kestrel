# Delivery: the performer's managed egress and device posture attestation

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the performer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The performer, under interconnection security agreement KESTREL-ISA-2027-03 |
| Delivered | The device posture annex to the interconnection security agreement, countersigned, with the egress ranges it covers (notional) |
| Delivery date | DATE-PENDING |
| Received by | Program Office (PMO ISSE), Jordan Ellery, with ISSO Priya Raman |
| Unblocks | ID-2.5.1, ID-2.5.2 |

## What Was Delivered

The performer's laptops are managed by the performer, so KESTREL cannot read their compliance in its own tenant. The annex supplies the signal another way. It covers three subjects.

First, the egress. The performer routes every laptop's KESTREL traffic through its own managed egress, two published address ranges, whether the laptop is on the performer's network or remote. A laptop joins that egress only after the performer's network access control passes it. The annex lists both ranges, which KESTREL records as notional documentation addresses.

Second, the posture check. A laptop passes only when it is managed by the performer, its disk is encrypted, its operating system is supported and patched within 30 days, and its endpoint protection is running and current. These match CMP Section 5's terms for devices KESTREL does not own. A laptop that fails is moved off the egress within 15 minutes, and a lost laptop is reported within one hour, as the agreement already requires.

Third, change and evidence. The performer gives KESTREL 30 days' written notice before changing an egress range, and at once for an emergency change. It supplies its posture check's monthly pass and quarantine counts to the PMO ISSE, and its CMMC Level 2 assessment remains the evidence for the laptops' own controls.

## What It Allows KESTREL to Build

- The performer's named location and the Conditional Access policy that refuses a performer sign-in to the proxy or the desktops from anywhere else (ID-2.5.1).
- The decision table's first row in AMP Section 7, and the register that holds it (ID-2.5.2).

## Limits and Open Terms

- The signal is the network a sign-in comes from, not the laptop's own compliance state. A compliant laptop's session cannot be told apart from another device on the same egress, so the performer's network access control carries that part.
- Continuous access evaluation's strict location enforcement, which would end a session when its address leaves the egress, waits on confirmation in Azure Government.
- The annex is reviewed with the agreement each year, by 2028-12-30.
