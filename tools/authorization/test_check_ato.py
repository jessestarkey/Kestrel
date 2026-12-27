"""Prove check_ato.py rejects an authorization to operate record that breaks one of its rules.

Each case edits a copy of ato.yaml, the adjudication log, or iatt.yaml, runs the check on
the copies, and expects the check to name the broken rule. Each case edits loaded data
rather than text, so a new step or date in the record does not stale it. The committed
record must pass.
Run from the repository root: python tools/authorization/test_check_ato.py
"""
import copy, os, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = {k: yaml.safe_load(open(os.path.join(HERE, f), encoding='utf-8'))
        for k, f in (('ato', 'ato.yaml'), ('adj', 'adjudication.yaml'), ('iatt', 'iatt.yaml'))}


def cond(s, cid):
    return next(c for c in s['ato']['conditions'] if c['id'] == cid)


def entry(s, did):
    return next(d for d in s['adj']['decisions'] if d['id'] == did)


def first_open(s, cid):
    return next(p for p in cond(s, cid)['plan'] if p['status'] == 'open')


def first_done(s):
    return next(p for c in s['ato']['conditions'] for p in c['plan'] if p['status'] == 'done')


CASES = {
    'a decision after the demo clock': (lambda s: s['ato']['decision'].update(decided='2099-08-30', effective='2099-08-30'), '(1)'),
    'an end before the decision takes effect': (lambda s: s['ato']['decision'].update(ends='2030-08-01'), '(1)'),
    'a decision record that does not exist': (lambda s: s['ato']['decision'].update(record='evidence/GV/GV-5/GV-5.7/GV-5.7.2/missing.md'), "(1) the decision's record"),
    'a log that shows the decision under review': (lambda s: entry(s, 'ATO-2030').update(status='under review'), '(1) the adjudication log'),
    'a log with another end': (lambda s: entry(s, 'ATO-2030').update(ends='2033-08-31'), '(1) the adjudication log'),
    'an interim authorization not shown ended': (lambda s: s['iatt']['decision'].pop('ended'), '(2) the interim authorization record'),
    'an interim condition left open': (lambda s: s['iatt']['conditions'][0].update(status='Open'), 'are still open'),
    'an exclusion naming no condition of the record': (lambda s: s['ato']['exclusions'][0].update(condition='A99'), '(3) E1'),
    'a hold point released after the clock': (lambda s: s['ato']['hold_points'][0].update(released='2099-01-01', release_record='evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-2030.md'), '(3) H1'),
    'a duplicate condition': (lambda s: s['ato']['conditions'].append(copy.deepcopy(cond(s, 'A1'))), 'condition IDs are unique'),
    'an owner the SIP does not assign': (lambda s: cond(s, 'A2').update(owner='Contractor X'), 'not a team'),
    'a condition due after the authorization ends': (lambda s: cond(s, 'A20').update(due='2032-01-31'), 'due after the authorization ends'),
    'an open condition past due': (lambda s: cond(s, 'A12').update(due='2030-01-31'), 'past due with no closure'),
    'a closed condition with no closing date': (lambda s: cond(s, 'A12').update(status='Closed'), 'a closed condition needs'),
    'a POA&M item that does not exist': (lambda s: cond(s, 'A1').update(poam='POAM-2099-999'), 'not in the POA&M'),
    'a POA&M item finishing after its condition': (lambda s: cond(s, 'A2').update(due='2030-09-15'), 'scheduled to finish after'),
    'a step owned by no SIP team': (lambda s: first_open(s, 'A4').update(owner='Nobody'), 'each plan step'),
    'a step due after its condition': (lambda s: first_open(s, 'A4').update(due='2030-12-31'), 'each plan step'),
    'a step done with no record': (lambda s: first_done(s).update(record='evidence/GV/GV-5/GV-5.7/GV-5.7.2/missing.md'), 'a plan step done'),
    'a step done after the clock': (lambda s: first_done(s).update(done='2099-01-01'), 'a plan step done'),
    'an open step past its date': (lambda s: first_open(s, 'A4').update(due='2030-01-31'), 'past its date and not done'),
    'an accepted risk the register scores differently': (lambda s: s['ato']['accepted_risk']['named'][0].update(score='3 x 5'), '(6) AGG-1'),
    'an acceptance running past the authorization': (lambda s: s['ato']['accepted_risk']['named'][0].update(accepted_to='2032-01-31'), 'after the authorization ends'),
    'an acceptance ended with no record': (lambda s: s['ato']['accepted_risk']['named'][0].update(accepted_to='2030-01-31'), 'name the record that ended'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    paths = {k: os.path.join(tmp, f'{k}.yaml') for k in ORIG}

    def run(data):
        for k, v in data.items():
            with open(paths[k], 'w', encoding='utf-8') as f:
                yaml.safe_dump(v, f, sort_keys=False, allow_unicode=True)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_ato.py'), paths['ato'], paths['adj'], paths['iatt']],
                              capture_output=True, text=True)

    r = run(ORIG)
    if r.returncode:
        failed.append('the committed record')
        print(f'REJECTED: the committed record\n{r.stdout}')
    for name, (edit, says) in CASES.items():
        s = copy.deepcopy(ORIG)
        edit(s)
        r = run(s)
        ok = r.returncode != 0 and says in r.stdout
        if not ok:
            failed.append(name)
            print(r.stdout)
        print(f"{'rejected' if ok else 'NOT REJECTED AS EXPECTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'the committed record passes and {len(CASES)} broken records are rejected')
