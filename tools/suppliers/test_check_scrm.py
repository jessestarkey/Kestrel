"""Prove check_scrm.py accepts the committed plan and record and rejects broken copies.

The sound sample dates the approval and the pending trigger event from the demo clock, so
no case depends on a calendar date. Copies are written outside the repository.
Run from the repository root: python tools/suppliers/test_check_scrm.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_scrm.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'scrm.yaml'), encoding='utf-8'))
PLAN = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Supply-Chain-Risk-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()


def d(days):
    return (CLOCK + dt.timedelta(days=days)).isoformat()


def sound():
    r = copy.deepcopy(BASE)
    r['review']['approved'] = d(-1)
    ev = next((e for e in r['events'] if e['decided'] == 'DATE-PENDING'), None)
    if ev:
        ev.update(date=d(-10), decided=d(-2))
    return r


def ev(r, eid):
    return next(e for e in r['events'] if e['id'] == eid)


REC = {
    'a team position the plan lacks': (lambda r: r['team'].append('records officer'), 'the team table names'),
    'a recipient outside security given the full plan': (lambda r: r['distribution'][3].update(copy='full'), 'gets an extract'),
    'an extract that does not exist': (lambda r: r['distribution'][4].update(extract='evidence/none.md'), 'does not exist'),
    'a reviewer the page omits': (lambda r: r['review']['reviewers'].append('privacy officer'), 'privacy officer is a reviewer'),
    'an annual review overdue': (lambda r: r['review'].update(approved=d(-400)), 'annual review was due'),
    'an event with no reason': (lambda r: ev(r, 'SCRM-T-001').pop('reason'), 'needs a disposition'),
    'an event decided late': (lambda r: ev(r, 'SCRM-T-004').update(decided=d(-1), date=d(-60)), 'outside its window'),
    'an event left undecided': (lambda r: ev(r, 'SCRM-T-004').update(decided='DATE-PENDING', date=d(-60)), 'still pending'),
    'a new parent with no trigger event': (lambda r: r['events'].remove(ev(r, 'SCRM-T-002')), 'nozomi: the register records a new parent'),
}
PAGE = {
    'a section that drops a trace': (lambda p: p.replace('GV-3.4.2, GV-3.4.3, and GV-3.4.4', 'GV-3.4.2 and GV-3.4.4'), 'GV-3.4.3: a Phase 2'),
    'a trace the SIP lacks': (lambda p: p.replace('*Traces to GV-3.4.5.*', '*Traces to GV-3.4.5 and GV-3.9.9.*'), 'GV-3.9.9, which the SIP lacks'),
    'no marking paragraph': (lambda p: p.replace('**Marking and storage.**', '**Storage.**'), 'how the plan is marked'),
    'a team row the record lacks': (lambda p: p.replace('| ML Team lead | Brings AI suppliers and model publishers |', '| ML Team lead | Brings AI suppliers |\n| Records officer | Keeps records |'), 'the team table names'),
    'an approval by someone else': (lambda p: p.replace('**Approved By:** The Configuration Control Board', '**Approved By:** The program manager'), 'approves the plan'),
}


def run(r, p=PLAN):
    rp, pp = os.path.join(TMP, 'scrm.yaml'), os.path.join(TMP, 'plan.md')
    with open(rp, 'w', encoding='utf-8') as f:
        yaml.safe_dump(r, f, sort_keys=False, allow_unicode=True)
    with open(pp, 'w', encoding='utf-8') as f:
        f.write(p)
    return subprocess.run([sys.executable, CHECK, rp, pp], capture_output=True, text=True, cwd=ROOT)


failures = []
try:
    if subprocess.run([sys.executable, CHECK], capture_output=True, text=True, cwd=ROOT).returncode != 0:
        failures.append('the committed plan and record fail the check')
    res = run(sound())
    if res.returncode != 0:
        failures.append(f'the sound sample fails: {res.stdout.strip()}')
    for name, (break_it, expect) in REC.items():
        r = sound()
        break_it(r)
        res = run(r)
        if res.returncode == 0 or expect not in res.stdout:
            failures.append(f'{name}: not rejected as expected ({res.stdout.strip()[:200]})')
    for name, (break_it, expect) in PAGE.items():
        p = break_it(PLAN)
        if p == PLAN:
            failures.append(f'{name}: the case changed nothing on the page')
            continue
        res = run(sound(), p)
        if res.returncode == 0 or expect not in res.stdout:
            failures.append(f'{name}: not rejected as expected ({res.stdout.strip()[:200]})')
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_scrm.py accepts the committed plan and rejects all {len(REC) + len(PAGE)} broken copies')
