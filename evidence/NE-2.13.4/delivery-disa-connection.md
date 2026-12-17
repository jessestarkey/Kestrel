# Delivery: DISA's connection approval for the Boundary Cloud Access Point

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real connection approval from DISA would plausibly contain, on the demo clock. No DISA document number is real.

| Field | Value |
|---|---|
| Party | DISA, as the Boundary Cloud Access Point's operator |
| Delivered | The connection approval for KESTREL's IL5 enclave behind the Boundary Cloud Access Point (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team, ISSO Priya Raman, for the ISSM, Marcus Oyelaran |
| Unblocks | NE-2.13.4, and the DNS zone publication NE-3.3.3 waits on |

## What Was Delivered

KESTREL asked for the connection with its interim authorization to test, its PPSM Registry tracking identifier, and its CSSP alignment. DISA's approval covers three things.

First, the connection itself. KESTREL's cloud enclave may exchange traffic with DISN and the internet through the Boundary Cloud Access Point at IL5. The approval names the two internet-reachable address blocks behind the access point, the DMZ's edge and its VDI broker endpoints, and HTTPS inbound on 443 only.

Second, the registered services. The approval lists the PPSM entries KESTREL registered on 2028-03-01, each with its boundary and direction, and confirms the Category Assurance List category KESTREL read for each. It also records the zone transfer path from KESTREL's hidden primary to DISA's secondaries, so the public zone may be delegated.

Third, the conditions. KESTREL keeps its registration current whenever an exposed address, a boundary service or port, its impact level, or an interconnection changes, and it does so before the change accepts traffic. The approval follows KESTREL's authorization, so it lapses if the authorization does, and DISA reviews it at each reauthorization.

## What It Allows KESTREL to Build

- The registration record in `infra/network/access-point.yaml`, set to approved, and its check (NE-2.13.4).
- The DMZ accepting user traffic through the access point.
- The publication of KESTREL's signed public zone through DISA's secondaries (NE-3.3.3).

## Limits and Open Terms

- The approval covers IL5 only. IL6 products keep arriving through the enterprise cross domain solution under its own agreement.
- A new internet-reachable application at the edge needs an updated registration before its listener accepts traffic, which the Security Impact Analysis flags.
- The approval holds for the interim authorization to test and is renewed with the ATO.
