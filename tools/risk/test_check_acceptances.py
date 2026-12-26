"""Prove check_acceptances.py passes the register and rejects each broken copy for its own reason.

Each case edits a parsed copy of acceptances.yaml, writes it to a temporary file, and runs
the check on it. A date still awaiting its decision is set to the demo clock first.
Run from the repository root: python tools/risk/test_check_acceptances.py
"""
import datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_acceptances.py')
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
D = dt.timedelta
MODELS = os.path.join(ROOT, 'threat-models', 'models')
TRACKING = os.path.join('modular-apps-repo', 'confluence', '08-risk-tracking.yml')
TOKEN = 'missing-token-binding@entra-id'


def base():
    text = open(os.path.join(HERE, 'acceptances.yaml'), encoding='utf-8').read()
    return yaml.safe_load(text.replace('DATE-PENDING', CLOCK.isoformat()))


def entry(reg, acc_id):
    return next(e for e in reg['acceptances'] if e['id'] == acc_id)


def setv(acc_id, **kw):
    def f(reg):
        entry(reg, acc_id).update(kw)
    return f


def overdue(reg):
    e = entry(reg, 'ACC-2028-006')
    e.update(status='granted', reopened=None, requested=CLOCK - D(100), decided=CLOCK - D(100), expires=CLOCK + D(200), reviews=[], extensions=[])


def expired(reg):
    e = entry(reg, 'ACC-2028-003')
    e.update(status='granted', requested=CLOCK - D(200), decided=CLOCK - D(200), expires=CLOCK - D(1), extensions=[],
             reviews=[{'date': CLOCK - D(10), 'by': 'AO', 'decision': 'continue', 'note': 'Notional'}])


def two_extensions(reg):
    e = entry(reg, 'ACC-2028-002')
    e['extensions'] = [{'date': CLOCK, 'by': 'PMO ISSE', 'expires': CLOCK + D(200), 'reason': 'Notional'},
                       {'date': CLOCK, 'by': 'PMO ISSE', 'expires': CLOCK + D(300), 'reason': 'Notional'}]


def kind(reg):
    entry(reg, 'ACC-2028-001')['source']['kind'] = 'Hallway conversation'


def finding(reg):
    entry(reg, 'ACC-2028-001')['source']['finding'] = 'missing-vault@retired-asset'


def drop(reg):
    reg['acceptances'] = [e for e in reg['acceptances'] if e['id'] != 'ACC-2028-002']


# No threat model finding is accepted since ACC-2028-001 and ACC-2028-002 expired, so the
# cases that need one grant ACC-2028-002 again and mark its finding accepted in a copy of
# the models, with the expiration given.
def granted(reg):
    entry(reg, 'ACC-2028-002').update(
        status='granted', reopened=None,
        reviews=[{'date': CLOCK - D(10), 'by': 'PMO ISSE', 'decision': 'extend', 'note': 'Notional'}],
        extensions=[{'date': CLOCK - D(10), 'by': 'PMO ISSE', 'expires': CLOCK + D(60), 'reason': 'Notional'}])


def accepted(expires=CLOCK + D(60)):
    def make(tmp):
        dst = os.path.join(tmp, 'models')
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(MODELS, dst)
        path = os.path.join(dst, TRACKING)
        data = yaml.safe_load(open(path, encoding='utf-8'))
        data['risk_tracking'][TOKEN] = {'status': 'accepted', 'ticket': 'ACC-2028-002', 'date': str(CLOCK),
                                        'justification': f'Notional, as ACC-2028-002. Expiration: {expires}.'}
        with open(path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, sort_keys=False)
        return dst
    return make


def both(*fs):
    def f(reg):
        for g in fs:
            g(reg)
    return f


AI = {'id': 'ACC-2099-001', 'request': 'RACC-99', 'source': {'kind': 'Assessment finding', 'ref': 'RTF-2099-001'},
      'risk': 'Notional', 'owner': 'Mission Team 2', 'blocks': 'Mission Team 2', 'ccsd_rows': [8], 'likelihood': 1, 'impact': 4,
      'rating': 'Low', 'scored_by': 'Marcus Oyelaran', 'compensating': ['Notional'], 'ends_when': 'Notional',
      'requested': CLOCK, 'granted_by': 'AO', 'decided': CLOCK, 'expires': CLOCK + D(300), 'status': 'granted', 'reviews': [], 'extensions': [],
      'reopened': None, 'ai_gate': {'gate': 'red-team', 'model_version': 'PRM-003 v1 on foundation 2024-11-20', 'certification': 'CERT-2099-002',
                                    'use_cases': ['AIUC-005'], 'finding': 'RTF-2099-001'}}


def ai(**gate):
    def f(reg):
        e = dict(AI, ai_gate=dict(AI['ai_gate'], **{k: v for k, v in gate.items() if k in AI['ai_gate'] or k == 'gate'}))
        e.update({k: v for k, v in gate.items() if k not in AI['ai_gate'] and k != 'gate'})
        reg['acceptances'].append(e)
    return f


CASES = {
    'an AI gate acceptance with an unknown gate': (ai(gate='vibes'), 'names AI gate vibes'),
    'an AI gate acceptance with no certification record': (ai(certification=None), 'names its CERT record'),
    'an AI gate acceptance restating its finding': (ai(finding='The agent followed a planted report'), 'not a restatement'),
    'an AI gate acceptance outside rows 8 and 10': (ai(ccsd_rows=[11]), 'row 8 or 10'),
    'an AI gate acceptance at AL 4 granted by the PMO ISSE': (ai(likelihood=1, impact=1, rating='Very Low', granted_by='PMO ISSE'), "AO's to grant"),
    'an AI gate acceptance naming an unknown use case': (ai(use_cases=['AIUC-099']), 'does not hold'),
    'no compensating measure': (setv('ACC-2028-001', compensating=[]), 'missing compensating'),
    'scored by someone other than the ISSM': (setv('ACC-2028-001', scored_by='Jordan Ellery'), 'scored by the ISSM'),
    'a rating that does not match the score': (setv('ACC-2028-003', rating='Low'), 'rates Moderate, not Low'),
    'a delegate accepting above the ladder': (setv('ACC-2028-003', status='granted', granted_by='PMO ISSE'), 'to accept, not the PMO ISSE'),
    'a flight safety row in a delegated acceptance': (setv('ACC-2028-006', ccsd_rows=[11, 13], status='granted', reopened=None), 'to accept, not the PMO ISSE'),
    'a never-carried risk accepted': (setv('ACC-2028-003', status='granted', likelihood=5, impact=5, rating='Very High'), 'never carried'),
    'an authority accepting what blocks its own team': (setv('ACC-2028-001', blocks='Program Office (PMO ISSE)'), 'blocks its own team'),
    'an expiry more than a year out': (setv('ACC-2028-001', expires=CLOCK + D(400)), 'within a year'),
    'a decision before its request': (setv('ACC-2028-001', requested=CLOCK + D(1)), 'on or after its request'),
    'a decision after the clock': (setv('ACC-2028-001', requested=CLOCK, decided=CLOCK + D(5)), 'not after the clock'),
    'a quarterly re-review overdue': (overdue, 'quarterly re-review is overdue'),
    'an expired acceptance still granted': (expired, 'is still granted'),
    'an expired acceptance with nothing reopened': (setv('ACC-2028-002', reopened=None), 'names no open finding'),
    'a second extension not by the AO': (two_extensions, 'goes to the AO'),
    'a review by someone not entitled': (setv('ACC-2028-001', reviews=[{'date': CLOCK, 'by': 'ISSM', 'decision': 'continue'}]), 'not entitled'),
    'an accepted threat model finding with no acceptance': (drop, 'cites no granted acceptance', accepted()),
    'a source finding that does not exist': (finding, 'does not hold'),
    'an expiration the threat model does not state': (granted, f'Expiration: {CLOCK + D(60)}', accepted(CLOCK + D(90))),
    'a source of no listed kind': (kind, 'listed kinds'),
    'a duplicate ID': (setv('ACC-2028-002', id='ACC-2028-001'), 'unique ID'),
    'a closed acceptance whose finding is still accepted': (both(granted, setv('ACC-2028-002', status='closed')), 'still marked accepted', accepted()),
}


def run(reg, path, models=None):
    with open(path, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, CHECK, path] + ([models] if models else []), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'acceptances.yaml')
    code, out = run(base(), path)
    if code != 0:
        failed.append('the register: ' + out)
    sound = base()
    ai()(sound)
    code, out = run(sound, path)
    if code != 0:
        failed.append('a sound AI gate acceptance: ' + out)
    sound = base()
    ai(gate='robustness', use_cases=['AIUC-002'], likelihood=1, impact=1, rating='Very Low', granted_by='PMO ISSE', blocks='ML Team')(sound)
    code, out = run(sound, path)
    if code != 0:
        failed.append('a Very Low AL 3 acceptance by the PMO ISSE: ' + out)
    sound = base()
    granted(sound)
    code, out = run(sound, path, accepted()(tmp))
    if code != 0:
        failed.append('a granted acceptance whose finding is accepted: ' + out)
    for name, case in CASES.items():
        edit, expect = case[:2]
        reg = base()
        edit(reg)
        code, out = run(reg, path, case[2](tmp) if len(case) > 2 else None)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The register passes, and {len(CASES)} broken copies are rejected')
