# SCTM Corrections of June 2030: POAM-2030-008 and POAM-2030-030

> **Notional system.** KESTREL is fictional. This record shows what the closure record for two SCTM corrections holds.

| Field | Value |
|---|---|
| Items | POAM-2030-008, milestone 2, and POAM-2030-030 |
| Findings | SAR-2030-007, ASR-2030-01-F06, CRI-2030-014-F04, and ASR-2030-01-F10 |
| Work dates | 2030-06-10 for the revision lines, 2030-06-24 for the present tense, and 2030-06-26 for the completeness report |
| Performed by | Kendra Voss, ISSO, for the revision lines, and Jordan Ellery, PMO ISSE, for the SCTM builder and its narratives |
| Verified by | Tomás Herrera, ISSO, on 2030-06-27, outside the SCTM work |
| Owner | Security Team, with Marcus Oyelaran, ISSM |

## What Was Done

The two items correct the SCTM so that each Implemented row rests on a dated record and describes the system as it runs. The work had three parts.

First, each evidence record re-tagged on 2030-04-24 now carries a dated revision line. The re-tags gave ID-1.2.1 IA-8 and IA-8(1), ID-1.2.2 IA-8(1), ID-1.2.3 IA-8, and ID-4.4.3 SI-4(20) and AC-17(4). Each revision line, dated 2030-06-10, names the controls added, the date of the re-tag, and the reason, and it leaves the work and its original date unchanged.

Second, NE-2.8.1 and NE-2.8.2 now name AC-18(1) in their Controls supported rows, each with a revision line dated 2030-06-10. The SCTM already names Telemetry, Tracking, and Command (TT&C) Link Security as the outcome that holds AC-18(1), since the datalinks are KESTREL's only wireless. The evidence check now accepts a control on a record that the SCTM's held-control list names for it, and it still rejects the same control on any other record.

Third, the narrative sources under `tools/sctm/narrative/` were rewritten in present tense on 2030-06-24, since every SIP activity is built. The status check now fails an Implemented row whose narrative says will or shall, and its test rejects a row written that way.

## The Completeness Report

The ISSO ran `python tools/evidence/completeness.py year-1-2029` on 2030-06-26. It reported 105 controls current, none with only stale evidence, and none with no evidence. AC-18(1), the last control the 2029-Q3 and 2029-Q4 quality reviews listed as missing, is now current through NE-2.8.1 and NE-2.8.2.

## How It Was Verified

Tomás Herrera verified both items on 2030-06-27 by the methods that found them. For POAM-2030-008, he reviewed each of the six revision lines against the records and reran the completeness report. For POAM-2030-030, he inspected the rebuilt matrix and found no Implemented row in future tense.

- `python tools/sctm/check_status.py` reports 352 Implemented controls, each linking evidence, showing its operating record, and reading in present tense.
- `python tools/sctm/test_check_status.py` rejects seven broken matrices, among them an Implemented row written in future tense.
- `python tools/evidence/check.py` passes, and `python tools/evidence/test_check.py` rejects a held control on a record the SCTM does not name for it.

## Limitations

The revision lines date the re-tags, but they cannot make the April records any older than they are. A reader can now tell when each claim was added, which is what CRI-2030-014-F04 asked for. Even so, the inspection team and the SCA judge whether the corrected rows satisfy their findings, and their answers come after this record.
