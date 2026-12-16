"""Prove check.py passes the model and rejects each broken copy for its own reason.

Each case edits a parsed copy of the model, the override register, the ASP, or the risk
acceptance register, writes them to a temporary folder, and runs the check on them.
Run from the repository root: python infra/policy/release-risk/test_check.py
"""
import copy, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CHECK = os.path.join(HERE, 'check.py')
MODEL = yaml.safe_load(open(os.path.join(HERE, 'model.yaml'), encoding='utf-8'))
ASP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
REGISTER = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))
ACC = {'id': 'ACC-2028-900', 'status': 'granted', 'ccsd_rows': [10], 'source': {'kind': 'Vulnerability', 'ref': 'mt1/portal@v1.0.0'}}
GOOD = {'id': 'OVR-2028-001', 'project': 'mt1/portal', 'release': 'v1.0.0', 'acceptance': 'ACC-2028-900',
        'findings': ['dast|CWE-693|portal/']}


def run(model=MODEL, overrides=(), asp=ASP, accs=(ACC,)):
    d = tempfile.mkdtemp()
    try:
        reg = copy.deepcopy(REGISTER)
        reg['acceptances'] = list(reg.get('acceptances') or []) + list(accs)
        files = {'m.yaml': model, 'o.yaml': {'overrides': list(overrides)}, 'r.yaml': reg}
        for n, doc in files.items():
            yaml.safe_dump(doc, open(os.path.join(d, n), 'w', encoding='utf-8'))
        open(os.path.join(d, 'asp.md'), 'w', encoding='utf-8').write(asp)
        r = subprocess.run([sys.executable, CHECK] + [os.path.join(d, n) for n in ('m.yaml', 'o.yaml', 'asp.md', 'r.yaml')],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


def model(edit):
    m = copy.deepcopy(MODEL)
    edit(m)
    return m


def inp(m, i):
    return next(x for x in m['inputs'] if x['id'] == i)


CASES = {
    'points the ASP does not state': (dict(model=model(lambda m: m['points'].update(Medium=2))), 'differ from the ASP'),
    'a threshold the ASP does not state': (dict(model=model(lambda m: m.update(threshold=30))), 'differs from the ASP\'s threshold'),
    'an ASP threshold the model does not hold': (dict(asp=ASP.replace('scoring 20 or less', 'scoring 25 or less')), 'differs from the ASP\'s threshold'),
    'a High blocking list the ASP does not state': (dict(model=model(lambda m: m['disqualifying']['high_from'].remove('dast'))), 'differs from the ASP\'s blocking list'),
    'a scanner whose Criticals do not block': (dict(model=model(lambda m: m['disqualifying']['critical_from'].remove('iac'))), 'must name every input'),
    'an input with no SADD outcome': (dict(model=model(lambda m: inp(m, 'dast').update(outcome='AP-9.9'))), 'is not a SADD outcome'),
    'an input that drops a severity': (dict(model=model(lambda m: inp(m, 'sast')['map'].pop('Unknown'))), 'must map each'),
    'an input that maps off the scale': (dict(model=model(lambda m: inp(m, 'sast')['map'].update(Low='Trivial'))), 'is not on the scale'),
    'an override with no acceptance': (dict(overrides=[dict(GOOD, acceptance='ACC-2028-999')]), 'is not in the risk acceptance register'),
    'an override under another release\'s acceptance': (dict(overrides=[dict(GOOD, release='v2.0.0')]), 'its acceptance must be of kind Vulnerability'),
    'an override outside CCSD row 10': (dict(accs=[dict(ACC, ccsd_rows=[11])], overrides=[GOOD]), 'under CCSD row 10'),
    'an override carrying a secret': (dict(overrides=[dict(GOOD, findings=['secrets|Gitleaks|src/a.py'])]), 'which no override may carry'),
    'two overrides with one ID': (dict(overrides=[GOOD, GOOD]), 'needs a unique ID'),
}

rc, out = run()
assert rc == 0, out
rc, out = run(overrides=[GOOD])
assert rc == 0, out
failed = []
for name, (kw, expect) in CASES.items():
    rc, out = run(**kw)
    if rc == 0 or expect not in out:
        failed.append(f'{name}: expected a failure naming "{expect}", got {rc}: {out.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The release risk check passes the model and a valid override, and rejects all {len(CASES)} broken copies')
