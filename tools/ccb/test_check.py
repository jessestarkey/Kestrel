"""Prove check.py rejects a decision log that breaks one of its rules.

Each case edits a copy of the log and runs the check on the copy.
Run from the repository root: python tools/ccb/test_check.py
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
row = lambda n: next(l for l in ORIG.splitlines() if l.startswith(f'| CCB-2027-{n:03d} |'))
r3, r4 = row(3), row(4)
CASES = {
    'a gap in the sequence': (r4 + '\n', ''),
    'a meeting before the decision above it': (r4, r4.replace('| 2027-02-10 |', '| 2027-01-01 |', 1)),
    'an unknown decision word': (r3, r3.replace('| Approved |', '| Probably |', 1)),
    'a source naming no activity': (r3, re.sub(r'\| DI-3\.1\.1, DI-3\.1\.4, and DI-3\.1\.5 \|', '| The CMP |', r3)),
    'a source naming an unknown activity': (r3, r3.replace('DI-3.1.1,', 'DI-9.9.9,', 1)),
    'a condition neither open nor closed': ('| CCB-2027-211 | Confirm Azure Government offers a dedicated', '| CCB-2027-999 | Confirm Azure Government offers a dedicated'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'log.md')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches the log'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken logs passed the check')
print(f'{len(CASES)} broken logs rejected')
