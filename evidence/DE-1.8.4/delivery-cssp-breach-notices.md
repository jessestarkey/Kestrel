# Delivery: Breach source credential notices from the CSSP

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the program's cyber defense service provider would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, under its existing service agreement |
| Delivered | A credential notice in each STIX bundle the CSSP sends when a breach or combolist source holds a KESTREL address, with the address and the source named (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team |
| Unblocks | DE-1.8.4 |

## What Was Delivered

The CSSP now checks the breach and combolist collections it already holds for KESTREL's email domains. Each match arrives in its regular bundle as a notice naming the address, the source, and the date the source was first seen.

- A notice names an address, never the password or hash found with it.
- A notice that names no address still arrives, so the Security Team can identify whose credential it is.

## What It Allows KESTREL to Build

- The credential exposure records the indicator playbook writes to the app index for each notice (DE-1.8.4).
- The detection that raises a notice not matched to any account.

## Limits and Open Terms

- The CSSP checks its collections daily, so a match may be a day old when it arrives.
- The notice format is confirmed against the first bundle that carries one.
