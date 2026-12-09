"""Prove check.py accepts a sound appointment register and rejects one that breaks the charter.

The sound sample is the real register plus a worked personnel change: Kendra Voss
departs, and Tomás Herrera's letter is reissued to cover the fleet as well, the same
day. Each case breaks the sample one way and expects the check to fail.
Run from the repository root: python tools/appointments/test_check.py
"""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
REAL = yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))


def later(date, days):
    return (datetime.date.fromisoformat(str(date)) + datetime.timedelta(days=days)).isoformat()


def sample():
    reg = copy.deepcopy(REAL)
    by = {l['id']: l for l in reg['letters']}
    by['APPT-2027-003'].update(status='terminated', ended=CLOCK, departure=CLOCK)
    new = copy.deepcopy(by['APPT-2027-002'])
    new.update(id='APPT-2027-004', covers='The mission data center, the alternate site, and, as an interim appointment, the UAS fleet',
               issued=CLOCK, accepted=CLOCK, effective=CLOCK)
    by['APPT-2027-002'].update(status='superseded', superseded_by='APPT-2027-004', change={'date': CLOCK, 'reason': 'Kendra Voss departed'})
    reg['letters'].append(new)
    return reg


def by_id(reg, lid):
    return next(l for l in reg['letters'] if l['id'] == lid)


CASES = {
    "an ISSM signed by the ISSM": lambda r: by_id(r, 'APPT-2026-001').update(signed_by='ISSM'),
    'an ISSO signed by the program manager': lambda r: by_id(r, 'APPT-2027-001').update(signed_by='program manager'),
    "an ISSO signed before the ISSM's letter was in force": lambda r: by_id(r, 'APPT-2026-001').update(issued=CLOCK, accepted=CLOCK, effective=CLOCK),
    'a letter that names no boundary': lambda r: by_id(r, 'APPT-2027-001').pop('covers'),
    'a letter accepted before it was issued': lambda r: by_id(r, 'APPT-2027-001').update(accepted='2027-12-01'),
    'a letter taking effect after the demo clock': lambda r: by_id(r, 'APPT-2027-001').update(effective=later(CLOCK, 1)),
    'two current ISSMs': lambda r: r['letters'].append(dict(copy.deepcopy(by_id(r, 'APPT-2026-001')), id='APPT-2027-009', holder='Someone Else')),
    'no current ISSO': lambda r: [l.update(status='terminated', ended=CLOCK, departure=CLOCK) for l in r['letters'] if l['role'] == 'ISSO'],
    'a reissue more than 10 business days late': lambda r: by_id(r, 'APPT-2027-002')['change'].update(date=later(CLOCK, -20)),
    'a superseded letter with no change recorded': lambda r: by_id(r, 'APPT-2027-002').pop('change'),
    'a departure ended on the wrong day': lambda r: by_id(r, 'APPT-2027-003').update(ended=later(CLOCK, -1)),
    'a letter with no filed copy': lambda r: r['letters'].append(dict(copy.deepcopy(by_id(r, 'APPT-2027-001')), id='APPT-2027-010', holder='New Person')),
    'one holder with two current ISSO letters': lambda r: by_id(r, 'APPT-2027-001').update(holder='Tomás Herrera'),
}


def run(reg):
    tmp = tempfile.mkdtemp(dir=HERE)
    for l in reg['letters']:
        if l['id'] != 'APPT-2027-010':
            open(os.path.join(tmp, f"{l['id']}.md"), 'w').write('filed\n')
    path = os.path.join(tmp, 'register.yaml')
    yaml.safe_dump(reg, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path, tmp], capture_output=True, text=True)
    shutil.rmtree(tmp)
    return r


good = run(sample())
if good.returncode:
    sys.exit(f'The sound sample failed the check:\n{good.stdout}')
print('accepted: the sound sample, with a departure and a same-day reissue')
failed = []
for name, fn in CASES.items():
    reg = sample()
    fn(reg)
    r = run(reg)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
