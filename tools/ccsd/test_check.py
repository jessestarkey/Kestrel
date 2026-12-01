"""Prove check.py rejects a CCSD that breaks one of its rules.

Each case edits a copy of the CCSD and runs the check on the copy, so the real file is
never touched. Run from the repository root: python tools/ccsd/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
CASES = {
    'a departure with no rationale': ('| 9 | Source code, infrastructure as code, and pipeline definitions | Moderate | Moderate | Low | L/M/L | Confidentiality is raised because the code reveals the capability and its defenses. |',
                                      '| 9 | Source code, infrastructure as code, and pipeline definitions | Moderate | Moderate | Low | L/M/L |  |'),
    'a departure claiming to match the catalog': ('| 12 | Credentials and security configuration | Moderate | Moderate | Low | L/M/L | Disclosed credentials open Moderate data, so confidentiality is raised to match. |',
                                                 '| 12 | Credentials and security configuration | Moderate | Moderate | Low | L/M/L | Matches catalog. |'),
    'a categorization that is not the high-water mark': ('| Confidentiality | High | High-water mark, set by row 13 alone |', '| Confidentiality | Moderate | High-water mark, set by row 13 alone |'),
    'a High objective naming the wrong rows': ('| Integrity | High | High-water mark, set by rows 6, 8, 10, and 13 |', '| Integrity | High | High-water mark, set by rows 6, 8, and 13 |'),
    'baseline columns that do not match': ('columns for High confidentiality, High integrity, and Moderate availability', 'columns for High confidentiality, High integrity, and High availability'),
    'a removed control the SCTM keeps': ('| 1 | SI-8 | Removed |', '| 1 | SI-12 | Removed |'),
    'a tailoring action with no AO decision': ('| Concur. | Approved |\n| 5 |', '| Concur. |  |\n| 5 |'),
    'an impact value that is not a level': ('| 15 | User identity and authentication records | Moderate | Moderate | Moderate |', '| 15 | User identity and authentication records | Moderate | Moderate | Medium |'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'ccsd.md')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches the CCSD'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken CCSDs passed the check')
print(f'{len(CASES)} broken CCSDs rejected')
