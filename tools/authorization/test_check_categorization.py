"""Prove check_categorization.py rejects a categorization that breaks one of its rules.

Each case edits a copy of categorization.yaml and runs the check on the copy.
Run from the repository root: python tools/authorization/test_check_categorization.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'categorization.yaml'), encoding='utf-8').read()
CASES = {
    'a level below the highest type value': ('  availability: { level: Moderate,', '  availability: { level: Low,'),
    'a level set by the wrong rows': ('  integrity: { level: High, set_by: [6, 8, 10, 13] }', '  integrity: { level: High, set_by: [6, 8, 13] }'),
    'a raised level with no rationale': ("    decision: Not raised\n    rationale: The combined", "    decision: Raised\n    rationale: ''\n    note: The combined"),
    'an adjustment with an unknown decision': ('    decision: Not lowered\n', '    decision: Kept\n'),
    'an older CCSD version evaluated': ("  ccsd_version: '1.1'\n  rows: 18\n  by:", "  ccsd_version: '1.0'\n  rows: 18\n  by:"),
    'fewer information types evaluated': ("  rows: 18\n  by:", "  rows: 17\n  by:"),
    'a first concurrence after the baseline': ('  - date: 2026-08-28\n', '  - date: 2026-10-10\n'),
    'a concurrence on a version that did not exist yet': ("  - date: 2026-08-28\n    ccsd_version: '0.1'", "  - date: 2026-08-28\n    ccsd_version: '0.2'"),
    'a concurrence after the demo clock': ('  - date: 2027-10-16\n', '  - date: 2099-10-16\n'),
    'a latest concurrence that misses row 18': ("    ccsd_version: '1.1'\n    rows: 18\n    by: the government AO", "    ccsd_version: '1.1'\n    rows: 17\n    by: the government AO"),
    'a reassessment that skips an interconnection': ('dns-feed, paging]\n    findings:\n      - No interconnection', 'dns-feed]\n    findings:\n      - No interconnection'),
    'a reassessment more than a year old': ('  - date: 2029-06-27\n    by: Jordan Ellery', '  - date: 2026-06-30\n    by: Jordan Ellery'),
    'a reassessment over an older CCSD': ("2029-06-27\n    by: Jordan Ellery, PMO ISSE\n    ccsd_version: '1.1'", "2029-06-27\n    by: Jordan Ellery, PMO ISSE\n    ccsd_version: '1.0'"),
    'a reassessment with no findings': ('    findings:\n      - No interconnection', '    notes:\n      - No interconnection'),
    'a reassessment cadence over a year': ('  every_days: 365\n', '  every_days: 730\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'categorization.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches categorization.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_categorization.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken records passed the check')
print(f'{len(CASES)} broken records rejected')
