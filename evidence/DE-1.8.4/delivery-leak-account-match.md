# Delivery: Monitored perimeter and account matching from the leak monitoring service

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the program's exposure and leak monitoring service would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | GitGuardian, the exposure and leak monitoring service the SIP selects (notional) |
| Delivered | KESTREL's monitored perimeter configured with its email domains, and the matched account added to each public incident the service reports (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team |
| Unblocks | DE-1.8.4 |

## What Was Delivered

The service now monitors public sources for the kestrel.mil and kestrel.onmicrosoft.us email domains, along with the program's repositories and token prefixes. Each public incident it reports names the matched email address when the leaked secret sits beside one.

- The matched address appears in each incident record the exposure intake job already reads.
- An incident with no address beside the secret carries no account, and stays an EXPO ticket only.

## What It Allows KESTREL to Build

- The credential exposure records the exposure intake job writes for each leaked credential that names an account (DE-1.8.4).
- The exposure signal in the detection that raises an account with two or more compromise indications.

## Limits and Open Terms

- The field name for the matched address is confirmed against the service's API on a live system before the job is enabled.
- The service sees only public sources. Breach and combolist sources come from the CSSP's notices.
