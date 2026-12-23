"""Prove check_register.py accepts the committed register and rejects broken copies.

The committed entries carry DATE-PENDING until the board records them, so the sound
sample dates them from the demo clock and adds one quarterly review. Each case breaks
the sample one way. Copies are written outside the repository.
Run from the repository root: python tools/risk/test_check_register.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_register.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()


def d(days):
    return (CLOCK + dt.timedelta(days=days)).isoformat()


def dated(reg):
    for e in reg['risks']:
        e['opened'] = d(-40)
        for u in e['updates']:
            u['date'] = d(-10)
    reg['reviews'] = [{'date': d(-5), 'attendees': sorted({e['owner'] for e in reg['risks']}), 'reported_to': ['Steering committee', 'ISSM'],
                       'rescored': [], 'closed': [], 'escalated': []}]
    return reg


def risk(r, rid):
    return next(e for e in r['risks'] if e['id'] == rid)


CASES = {
    'a source the intake does not name': lambda r: r['intake'].pop(0),
    'a route fed by an outcome outside the SIP': lambda r: r['intake'][1].update(outcomes=['ZZ-1.1']),
    'a duplicate ID': lambda r: risk(r, 'RISK-2028-002').update(id='RISK-2028-001'),
    'an entry missing its owner role': lambda r: risk(r, 'RISK-2028-003').pop('owner_role'),
    'a route that does not exist': lambda r: risk(r, 'RISK-2028-001')['source'].update(route='hallway'),
    'a control outside the SCTM': lambda r: risk(r, 'RISK-2028-002').update(controls=['ZZ-99']),
    'two open entries from one source record': lambda r: risk(r, 'RISK-2028-004').update(source={'route': 'poam', 'ref': 'POAM-2028-004'}),
    'a rating that does not match the score': lambda r: risk(r, 'RISK-2028-001').update(rating='Low'),
    'an accepted risk scored apart from its acceptance': lambda r: risk(r, 'RISK-2028-005').update(impact=2, rating='Low'),
    'a mitigated risk with no POA&M item': lambda r: risk(r, 'RISK-2028-001').update(poam=['POAM-1999-001']),
    'an accepted risk with no acceptance': lambda r: risk(r, 'RISK-2028-006').update(acceptance='ACC-1999-001'),
    'a closed risk whose acceptance is still granted': lambda r: (risk(r, 'RISK-2028-005').update(status='closed'), risk(r, 'RISK-2028-005')['updates'].append({'date': d(0), 'by': risk(r, 'RISK-2028-005')['owner'], 'status': 'closed', 'note': 'Notional'})),
    'a treatment outside the taxonomy': lambda r: risk(r, 'RISK-2028-002').update(treatment='ignore'),
    'a status the treatment does not allow': lambda r: risk(r, 'RISK-2028-002').update(status='accepted'),
    'a team as owner': lambda r: risk(r, 'RISK-2028-001').update(owner='Platform Team'),
    'a status kept by someone else': lambda r: risk(r, 'RISK-2028-002')['updates'].append({'date': d(-1), 'by': 'Marcus Oyelaran', 'status': 'treating', 'note': 'Swept'}),
    'a supplier risk assigned rather than escalated': lambda r: risk(r, 'RISK-2028-004').update(program_owned=False),
    'an owner silent for 35 days': lambda r: [u.update(date=d(-36)) for u in risk(r, 'RISK-2028-003')['updates']],
    'a review date passed': lambda r: risk(r, 'RISK-2028-006').update(review_date=d(-1)),
    'a status the owner did not record': lambda r: risk(r, 'RISK-2028-001').update(status='open'),
    'a first review past due': lambda r: (r.update(reviews=[]), r['review'].update(first_due=d(-1))),
    'a quarter with no review': lambda r: r['reviews'][0].update(date=d(-100)),
    'a review without an owner present': lambda r: r['reviews'][0]['attendees'].remove('Owen Pritchard'),
    'a review not reported to the steering committee': lambda r: r['reviews'][0].update(reported_to=['ISSM']),
}


def run(data):
    path = os.path.join(TMP, 'register.yaml')
    yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)


try:
    for name, data in (('the committed register', copy.deepcopy(BASE)), ('the dated sample', dated(copy.deepcopy(BASE)))):
        r = run(data)
        if r.returncode:
            sys.exit(f'{name} failed the check:\n{r.stdout}')
        print(f'accepted: {name}')
    failed = []
    for name, fn in CASES.items():
        x = dated(copy.deepcopy(BASE))
        fn(x)
        r = run(x)
        failed += [name] if r.returncode == 0 else []
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    if failed:
        sys.exit(f'{len(failed)} broken registers passed the check')
    print(f'{len(CASES)} broken registers rejected')
finally:
    shutil.rmtree(TMP, ignore_errors=True)
