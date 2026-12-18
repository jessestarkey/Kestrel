"""Prove check_consumers.py rejects a broken point-of-use register or a DMP that disagrees.

Each case edits a copy of consumers.yaml or the DMP and runs the check on the copies.
Run from the repository root: python infra/catalog/test_check_consumers.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = os.path.join(HERE, 'consumers.yaml')
DMP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')

CASES = {
    'training snapshots that only flag': ('reg', '    stores: [kestrel-ml-training]\n    on_unverified: block\n    phase: 2\n', '    stores: [kestrel-ml-training]\n    on_unverified: flag\n    phase: 2\n'),
    'partner releases that only flag': ('reg', '    stores: [kestrel-shared-reports]\n    on_unverified: block\n', '    stores: [kestrel-shared-reports]\n    on_unverified: flag\n'),
    'an action other than block or flag': ('reg', '    stores: [kestrel-shared-reports]\n    on_unverified: flag\n', '    stores: [kestrel-shared-reports]\n    on_unverified: warn\n'),
    'a store not in the register': ('reg', '    stores: [kestrel-mt1-data-lake, kestrel-mt2-data-lake, kestrel-shared-reports]', '    stores: [kestrel-mt1-data-lake, kestrel-mt3-data-lake, kestrel-shared-reports]'),
    'a point with no place it runs': ('reg', '    runs_in: The report index\'s ingest job, before a report is indexed for retrieval\n', ''),
    'a point missing from the DMP': ('dmp', '| Analyst workbenches | Flags, and shows the record as unverified |', '| Analyst desktops | Flags, and shows the record as unverified |'),
    'a DMP that blocks where the register flags': ('dmp', '| Analyst workbenches | Flags,', '| Analyst workbenches | Blocks,'),
    'a DMP that no longer names the verifier': ('dmp', 'asks [`verify_use.py`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/verify_use.py)', 'asks the verifier'),
    'a verifier that may write the ledger': ('reg', 'verifier_principal: provenance-verifiers', 'verifier_principal: ingest-gate'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    reg, dmp = os.path.join(tmp, 'consumers.yaml'), os.path.join(tmp, 'dmp.md')
    for name, (which, old, new) in CASES.items():
        texts = {'reg': read(REG), 'dmp': read(DMP)}
        assert texts[which].count(old) == 1, f'{name}: the case no longer matches'
        texts[which] = texts[which].replace(old, new)
        open(reg, 'w', encoding='utf-8').write(texts['reg'])
        open(dmp, 'w', encoding='utf-8').write(texts['dmp'])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_consumers.py'), reg, dmp], capture_output=True, text=True)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
