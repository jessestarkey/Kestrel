# SCTM Build

KESTREL's Security Controls Traceability Matrix in [`docs/05-sctm/`](../../docs/05-sctm/index.md) is generated from the CCSD, the SADD, and hand-written dispositions in this folder.

- **`build.py`** writes the matrix page. The [SSP build](../ssp/README.md) imports it and carries the same rows into KESTREL's one OSCAL system security plan, `docs/06-ssp/kestrel-ssp.oscal.json`.
- **`dispositions.py`** holds the choices only a person can make. These are the providers KESTREL inherits from and what each covers, the selected controls that do not apply, and the unclaimed controls an outcome already holds.
- **`operating.py`** holds the operating record rule. A control whose outcomes are Done reads Implemented only when three things hold. An evidence record supports it, and each periodic activity behind that evidence has completed a cycle. Any record the control itself needs also exists, such as a reported penetration test or restore-tested backups (SAR-2030-007).
- **`determinations.yaml`** carries each control the SCA last determined Other Than Satisfied, copied from the SCA's delivery with its weakness and the items that track it. The build writes each one into its row's narrative and the Assessment Determinations table, since Implementation Status is not an assessment result (SCA-2030-07, observation O-1).
- **`check_status.py`** reads the built matrix and fails on any Implemented row that outruns its operating record or speaks in future tense, or a held control that does not name its owner. It also fails a row that drops its standing Other Than Satisfied determination, or a determination with no filed delivery. `test_check_status.py` proves it rejects broken copies.
- **`data/`** holds NIST's OSCAL High and privacy baseline profiles. They stand in for the CNSSI 1253 selection the CCSD names, which this notional example does not reproduce.

## Running it

From the kestrel repository root, after the SADD is built:

```
python tools/sctm/build.py
```

The build reports the controls in the set, the count of each designation, and the gaps it found.

## What the build decides

- **The set.** The NIST baselines, plus controls the CCSD's tailoring actions add, minus those it removes. A removed control takes its enhancements with it.
- **Designation.** A claimed control is System-Specific, or Hybrid when a provider covers part of it. An unclaimed control is Inherited when a provider covers it. A control in neither is Unassigned, and `NOT_APPLICABLE` overrides both.
- **Gaps.** An unclaimed control an outcome already holds, a control nobody holds, and a control resting only on narrow outcomes are each listed for the SADD's gap register.
- **Owners named outside the SADD.** `HELD_BY` in `dispositions.py` names the outcome the program holds a control through when the approved SADD's mapping does not yet list it. The row follows that outcome's status and evidence, and the gap register carries it to the next SADD revision.

Rebuild after any change to the CCSD's tailoring, the SADD's mapping, or the dispositions, then rebuild the SSP so its OSCAL carries the change.
