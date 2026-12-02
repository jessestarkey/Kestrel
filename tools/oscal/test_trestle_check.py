"""Prove trestle_check.py rejects a broken OSCAL plan.

Each case writes an edited copy of the plan and expects the check to fail.
Run from the kestrel repo root, with compliance-trestle installed:
    python tools/oscal/test_trestle_check.py
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = json.load(open(os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json'), encoding='utf-8'))


def drop_requirement(d):
    d['system-security-plan']['control-implementation']['implemented-requirements'].pop()


def stale_version(d):
    d['system-security-plan']['metadata']['version'] = '0.1'


def not_oscal(d):
    d['system-security-plan']['metadata']['title'] = None


CASES = {'a control with no requirement': drop_requirement, 'a stale version': stale_version,
         'a document trestle cannot load': not_oscal}
failed = []
for name, edit in CASES.items():
    d = json.loads(json.dumps(ORIG))
    edit(d)
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(d, f)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'trestle_check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken plans passed the check')
print(f'{len(CASES)} broken plans rejected')
