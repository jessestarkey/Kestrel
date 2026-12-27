# GV-5.8.4 Package Accuracy Attestation, Package PKG-2030-01

> **Notional system.** KESTREL is fictional. This attestation shows what a program's designated security authority asserts about its package, and how it discloses what the package cannot yet carry.

| Field | Value |
|---|---|
| Package | PKG-2030-01, for the ATO decision on KESTREL |
| Signed | 2030-04-14, on the demo clock, after the last artifact was packaged on 2030-04-10 |
| Signed by | Jordan Ellery, PMO ISSE, as the program's designated security authority |
| Sent to | The government AO, through eMASS (Notional), with the package on 2030-04-15 |
| Answers | Requirements R12 and R14, and item 10 of What the ATO Package Must Hold in [the decision on IATT-2028-EXT](../../GV-5.7/GV-5.7.4/decision-iatt-2028-ext.md) |
| Manifest | [PKG-2030-01](../GV-5.8.3/pkg-2030-01.yaml), which records the digest of every file packaged |

## What the PMO ISSE Attests

The PMO ISSE attests that KESTREL was implemented in accordance with its approved design, the SADD, except where the records named below show otherwise. The PMO ISSE also attests that the package holds the current approved revision of every artifact it lists, and that none was superseded between packaging on 2030-04-10 and this signature. The SAR records what the assessor found. This statement records what the program asserts, and each assertion below rests on a named artifact.

| Assertion | Artifact that shows it |
|---|---|
| The system as built matches the design, except for the gaps below | The SSP, the SCTM, and the SADD, as the manifest lists them |
| The categorization is current, with Section 1 pending | CCSD 1.1, with the proposed revision 1.2 beside it |
| Every SAR weakness not accepted is on the POA&M, with its full rebaseline history | The OSCAL POA&M, where each rebaseline is a risk log entry |
| The RAR's risks are entered and owned | The RAR, with the program's review response |
| The governing plans are current | The Continuous Monitoring Plan, the IRP, and the CP |
| Every interconnection has its agreement and every service is registered | The Interconnection Agreement Register and the Ports, Protocols, and Services Matrix |
| No component carries test traffic with an open board condition | The Open Board Conditions page, as it stood on 2030-04-10 |
| No AI use case is in operational use | The model evidence annex |

## Known Gaps

The package cannot yet carry five things. Each is named here with the date it will be produced, so the AO weighs it rather than finding it.

**GAP-2030-01, the penetration test.** No penetration test of production has reported. The full test runs in the SCA's annual security review, and POAM-2030-001 plans its report for 2030-05-29. Its Critical and High findings are planned for closure or acceptance by 2030-07-31. The ISSM reported this slip under C9 on 2030-03-13 and sent extension request IATT-2028-EXT2 with this package.

**GAP-2030-02, the CCSD revision.** The CCSD's Section 1 does not yet list the DNS threat feed or the paging service. The PMO ISSE sent revision 1.2 to the AO on 2030-03-27, and its approval is not recorded. The revision moves no level and no control selection.

**GAP-2030-03, the SCTM's overstated rows.** The SCTM in this package still carries the rows SAR-2030-007 names. CA-8 and CP-9 read Implemented, though no penetration test has reported and the backup work is not complete. AC-18(1) and CM-2(7) rest on activities not built, and seven Implemented rows link no evidence record. POAM-2030-008 holds the correction, and the AO should read each of those rows as planned until it is made.

**GAP-2030-04, the backups.** SAR-2030-004 found twelve systems with no backup job. The work runs to 2030-04-30 under POAM-2030-004, after packaging, so the package refers to its results under `infra/backup/` rather than carrying them. The CP in the package describes the design those backups follow.

**GAP-2030-05, the AI use cases.** No AI use case is certified. The model evidence annex shows each one out of operational use, and POAM-2030-002 plans the first certifications by 2030-12-18.

## Conditions on This Attestation

This attestation covers the package as packaged. It is reissued on any trigger Ongoing Authorization names, and whenever a known gap above closes, since closing one changes what the package asserts.
