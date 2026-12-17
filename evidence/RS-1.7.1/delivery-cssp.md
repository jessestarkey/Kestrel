# Delivery: the CSSP service agreement's KESTREL annex

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from the CSSP would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | The CSSP, KESTREL's designated cyber defense service provider |
| Delivered | The CSSP service agreement's KESTREL annex, countersigned (notional) |
| Delivery date | DATE-PENDING |
| Received by | Security Team (ISSM), Marcus Oyelaran |
| Unblocks | RS-1.7.1, RS-1.7.2, RS-1.7.3, DE-3.2.1, DE-3.2.2, DE-3.2.3 |

## What Was Delivered

The CSSP's certification and its base service agreement were already in the provider register. The annex adds the terms specific to KESTREL, which the CSSP had confirmed only in outline on 2028-02-02. It covers four subjects.

First, the responsibility division. The CSSP monitors around the clock, triages every alert first, supplies advisories and indicators, and runs the pre-approved containment playbooks when an incident cannot wait. It recommends declaration through the incident record. The Security Team declares incidents, and its direction prevails during one. The Security Team approves every other response action, and the CSSP reports to the DoD reporting chain while the ISSM reports to the AO.

Second, the telemetry terms. The CSSP accepts every Splunk index over its forwarding receiver, using Splunk forwarding over TLS 1.2 with acknowledgment and certificates issued by KESTREL's PKI. It names its receiver address and the certificate it presents. KESTREL alerts on a feed that sends nothing for 15 minutes and tells the CSSP's operations center how long it was down.

Third, reporting and directives. KESTREL notifies the CSSP's operations center at declaration through Jira Service Management, falling back to the secure phone. The CSSP reports onward within the timeline CJCSM 6510.01B sets for each category. The CSSP sends directives to the ISSM, who acknowledges each within 24 hours. A directive KESTREL cannot meet goes to the CSSP and the AO before its deadline.

Fourth, log retention. The CSSP keeps what it receives for 12 months. That copy supports the CSSP's own analysis and is not KESTREL's record.

## What It Allows KESTREL to Build

- The division in IRP Section 8, and the agreement record in `tools/cssp/agreement.yaml` with its check (RS-1.7.1).
- The forward of every index from the indexers to the CSSP, and the stall detection (RS-1.7.2 and DE-3.2.3).
- The directive handling and its record (RS-1.7.3).
- The retention design in CMP Section 13, which counts no outside copy (DE-3.2.1 and DE-3.2.2).

## Limits and Open Terms

- The CSSP's 12-month retention is shorter than KESTREL's 30 months, so KESTREL's own archive remains the record.
- The automated advisory feed and the support ticketing interface wait for Automated Provider Advisory and Assistance Access in Phase 2.
- The CSSP analysts' VDI access stays under POAM-2028-001 until their host pool has its own subnet and firewall rule.
- The annex is reviewed each year, and whenever KESTREL's boundary, reporting obligations, or telemetry change.
