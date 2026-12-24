# Delivery: Contract C19 for Contrast Assess and Contrast Protect

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real award from the program's contracting officer would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The program's contracting officer |
| Delivered | Contract C19 with Contrast Security for the self-hosted TeamServer and its Java, Python, and Node.js agents, under Assess and Protect licensing (notional) |
| Delivery date | DATE-PENDING |
| Received by | Platform Team, with the Security Team |
| Unblocks | AP-3.2.2, AP-5.9.1, AP-5.9.2 |

## What Was Delivered

The contracting officer executed C19 after the supplier assessment's conditions were met. The award carries the base and software clauses the contract register lists for a software supplier.

- **Licensing.** Assess licenses for each stage namespace, and Protect licenses for each production instance of the four internet-reachable applications.
- **Hosting.** The TeamServer runs in the data center security monitoring segment, so no agent reports outside the boundary.
- **Delivery.** Agent and operator images come through Artifactory's Docker Hub remote, and no release image carries an agent.

## What It Allows KESTREL to Build

- The stage agents and the IAST results job (AP-3.2.2).
- The production agents, the coverage report, and the protection policy (AP-5.9.1 and AP-5.9.2).

## Limits and Open Terms

- Go and Rust services cannot take an injected agent, so they stay uninstrumented and are recorded as such.
- The supplier's first compliance review is the award's verification. The next review falls due within a year.
