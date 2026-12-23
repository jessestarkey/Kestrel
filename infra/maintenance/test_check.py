"""Prove check.py rejects broken maintenance registers, on a fixed date.

Each case edits a copy of one register in a temporary directory and runs the check on
that directory.
Run from the repository root: python infra/maintenance/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ('support.yaml', 'tools.yaml', 'workflow.yaml')
ORIG = {f: open(os.path.join(HERE, f), encoding='utf-8').read() for f in FILES}
AS_OF = '2028-03-27'
CASES = {
    'a supplier not in the register': ('support.yaml', '    supplier: microchip\n', '    supplier: meinberg\n'),
    'a spare that cannot meet a 4-hour objective': ('support.yaml', 'in the Tier 0 safe", swap_hours: 1 }', 'in the Tier 0 safe", swap_hours: 8 }'),
    'an objective the analysis does not set': ('support.yaml', '    objective: 24h\n    agreement: { level: "Four-hour', '    objective: 12h\n    agreement: { level: "Four-hour'),
    'no hardware agreement and no spare': ('support.yaml', '    spare: { held: "2 drives per repository at each site", swap_hours: 1 }\n', ''),
    'a tool approved by its own team': ('tools.yaml', '    exit: stays\n    approved: 2029-03-02\n    approved_by: Security Team\n\n  - id: blancco-media',
                                        '    exit: stays\n    approved: 2029-03-02\n    approved_by: IT Operations\n\n  - id: blancco-media'),
    'a tool past its yearly review': ('tools.yaml', '    exit: destroyed\n    approved: 2029-03-02\n', '    exit: destroyed\n    approved: 2027-02-20\n'),
    'a vendor laptop that simply leaves': ('tools.yaml', '    exit: exemption\n', '    exit: stays\n'),
    'a tool with no entry inspection': ('tools.yaml', '    entry: Visual inspection for added hardware\n', ''),
    'a record with no post-maintenance check': ('workflow.yaml', '    - A compliance scan shows each component on its baseline\n', ''),
    'removal without sanitization': ('workflow.yaml', '    - Every component removed has its sanitization certificate or destruction record attached\n', '    - The removal is noted\n'),
    'a record whose tools are optional': ('workflow.yaml', '{ name: Tools, required: true', '{ name: Tools, required: false'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    def run():
        return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), '--dir', tmp, '--as-of', AS_OF], capture_output=True, text=True)

    for f in FILES:
        shutil.copy(os.path.join(HERE, f), tmp)
    if run().returncode:
        failed.append('the registers as they stand')
    for name, (f, old, new) in CASES.items():
        assert ORIG[f].count(old) == 1, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(ORIG[f].replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(ORIG[f])
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: ' + ', '.join(failed))
print(f'{len(CASES)} broken registers rejected, and the registers as they stand accepted')
