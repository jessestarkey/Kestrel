"""Prove check_ssp.py catches every way the SCTM and the SSP can disagree.

Each case edits a copy of the SSP's OSCAL or the SCTM page and expects the check to fail.
Run from the kestrel repo root: python tools/sctm/test_check_ssp.py
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
SCTM = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
SSP = json.load(open(os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json'), encoding='utf-8'))
reqs = lambda d: d['system-security-plan']['control-implementation']['implemented-requirements']
req = lambda d, cid: next(r for r in reqs(d) if r['control-id'] == cid)
inherited = next(r['control-id'] for r in reqs(SSP) if any(p['value'] == 'inherited' for p in r['props']))


def drop(d):
    reqs(d).pop()


def designation(d):
    req(d, 'ac-2')['props'][0]['value'] = 'hybrid'


def status(d):
    req(d, 'ac-2')['by-components'][0]['implementation-status']['state'] = 'planned'


def provider_not_done(d):
    req(d, inherited)['by-components'][0]['implementation-status']['state'] = 'planned'


def outcome(d):
    c = req(d, 'ac-2')['by-components'][0]
    c['description'] = c['description'].replace('ID-1.3 (Currently Does)', 'ID-1.3 (Planned)')


def evidence(d):
    req(d, 'ac-2')['links'].append({'href': 'https://github.com/jessestarkey/Kestrel/blob/main/evidence/ID/ID-9/ID-9.9/ID-9.9.9/README.md', 'rel': 'evidence'})


CASES = {'a control missing from the SSP': drop, 'a different designation': designation, 'a different status': status,
         'an inherited control its provider has not implemented': provider_not_done,
         'an outcome named with a stale status': outcome, 'evidence that does not exist': evidence}
failed = []
for name, edit in CASES.items():
    d = json.loads(json.dumps(SSP))
    edit(d)
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(d, f)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ssp.py'), '', f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

# A matrix row whose status no longer matches the SSP. The row is found at run time, since
# a control's status changes as the work lands.
import re
old = re.search(r'^\| [A-Z]{2}-\d+ \| [^|]+ \| System-Specific \| Partially implemented \|', SCTM, re.M).group(0)
assert SCTM.count(old) == 1, 'the matrix case no longer matches the SCTM'
with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8') as f:
    f.write(SCTM.replace(old, old.replace('Partially implemented', 'Implemented')))
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ssp.py'), f.name], capture_output=True, text=True)
os.unlink(f.name)
if r.returncode == 0:
    failed.append('a matrix row with a stale status')
print(f"{'rejected' if r.returncode else 'ACCEPTED'}: a matrix row with a stale status")

if failed:
    sys.exit(f'{len(failed)} disagreements passed the check')
print(f'{len(CASES) + 1} disagreements rejected')
