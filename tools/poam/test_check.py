"""Prove check.py accepts a sound POA&M and rejects one that breaks its procedure.

The test writes a sample register, an open item and a closed one, with a sample AI
Cyber T&E register and SAR for them to cite. The sample must pass, and each case breaks it one way and expects the check to fail.
Run from the repository root: python tools/poam/test_check.py
"""
import atexit, copy, datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(HERE, '..', 'clock.json'), encoding='utf-8'))['as_of'])


def d(days):
    """A date this many days from the demo clock, so the sample stays current as it advances."""
    return (CLOCK + datetime.timedelta(days=days)).isoformat()


OPEN = {
    'id': 'POAM-2027-001', 'weakness': 'A sample weakness that a T&E run found', 'source': {'kind': 'AI Cyber T&E', 'ref': 'JBF-2027-001'},
    'method': 'scan', 'controls': ['SI-2'], 'severity': 'High', 'owner': 'Platform Team', 'resources': 'Two days of Platform Team time',
    'opened': d(-31), 'milestones': [{'due': d(-17), 'action': 'Test the fix', 'done': d(-18)}, {'due': d(13), 'action': 'Deploy the fix'}],
    'scheduled_completion': d(18), 'status': 'Ongoing', 'rebaselines': [],
}
CLOSED = {
    'id': 'POAM-2027-002', 'weakness': 'A sample weakness that a test found', 'source': {'kind': 'SAR', 'ref': 'SAR-2027-007'},
    'method': 'test', 'controls': ['AC-2'], 'severity': 'Medium', 'owner': 'IT Operations', 'resources': 'One week of IT Operations time',
    'opened': d(-62), 'milestones': [{'due': d(-43), 'action': 'Fix it', 'done': d(-45)}],
    'scheduled_completion': d(-32), 'status': 'Completed',
    'rebaselines': [{'date': d(-53), 'field': 'scheduled_completion', 'from': d(-48), 'to': d(-32), 'reason': 'A change freeze'}],
    'closure': {'date': d(0), 'verified_by': 'Tomás Herrera', 'verifier_team': 'Security Team', 'method': 'test', 'evidence': 'evidence/DI/DI-3/DI-3.1/DI-3.1.2/README.md'},
}


def case(fn):
    items = [copy.deepcopy(OPEN), copy.deepcopy(CLOSED)]
    fn(*items)
    return items


CASES = {
    'an item with no resources': lambda o, c: o.pop('resources'),
    'a duplicate ID': lambda o, c: c.update(id=o['id']),
    'a source the procedure does not list': lambda o, c: o['source'].update(kind='Hallway conversation'),
    'a control outside the SCTM': lambda o, c: o.update(controls=['ZZ-99']),
    'an owner that is not a team': lambda o, c: o.update(owner='Someone'),
    'milestones out of order': lambda o, c: o['milestones'].reverse(),
    'a milestone after the scheduled completion': lambda o, c: o.update(scheduled_completion=d(8)),
    'a missed milestone never escalated': lambda o, c: o['milestones'][1].update(due=d(-12)),
    'a rebaseline recorded after the slip': lambda o, c: c['rebaselines'][0].update(date=d(-43)),
    'a moved completion still marked Ongoing': lambda o, c: o['rebaselines'].append({'date': d(-12), 'field': 'scheduled_completion', 'from': d(18), 'to': d(49), 'reason': 'Parts'}),
    'a VPMP finding opened after its deadline': lambda o, c: o['source'].update(kind='VPMP deadline', deadline=d(-48)),
    'a closure verified by the owning team': lambda o, c: c['closure'].update(verifier_team='IT Operations'),
    'a closure verified by someone with no ISSO appointment': lambda o, c: c['closure'].update(verified_by='Marcus Oyelaran'),
    'a closure dated before the ISSO was appointed': lambda o, c: (c.update(opened='2027-10-01'), c['closure'].update(date='2027-12-02')),
    'a closure by a different method': lambda o, c: c['closure'].update(method='review'),
    'a closure with no evidence filed': lambda o, c: c['closure'].update(evidence='evidence/NONE/README.md'),
    'a milestone a comma split into keys': lambda o, c: o['milestones'][1].update({'and deploy it': None}),
    'a source a comma split into keys': lambda o, c: c['source'].update({'the interconnection review': None}),
    'a past-due T&E finding with no item': lambda o, c: o['source'].update(kind='Continuous monitoring'),
    'a SAR finding with no item': lambda o, c: c['source'].update(ref='SAR-2027-008'),
}

# A T&E register with one finding past its due date and one validated in time, which
# needs no item, and a SAR with one finding. The sound sample cites both past-due ones.
TE_SAMPLE = {'findings': [{'id': 'JBF-2027-001', 'run': 'JBR-2027-001', 'due': d(-40), 'state': 'open'},
                          {'id': 'JBF-2027-002', 'run': 'JBR-2027-001', 'due': d(-40), 'state': 'fixed',
                           'validation': {'date': d(-41)}}]}
SAR_SAMPLE = {'record': 'A sample SAR', 'findings': [{'id': 'SAR-2027-007', 'controls': ['AC-2']}]}
SAMPLES = tempfile.mkdtemp()
atexit.register(shutil.rmtree, SAMPLES, ignore_errors=True)
for name, body in (('te.yaml', TE_SAMPLE), ('sar.yaml', SAR_SAMPLE)):
    with open(os.path.join(SAMPLES, name), 'w', encoding='utf-8') as f:
        yaml.safe_dump(body, f, sort_keys=False)
ENV = dict(os.environ, POAM_TE_REGISTERS=os.path.join(SAMPLES, 'te.yaml'), POAM_SARS=os.path.join(SAMPLES, 'sar.yaml'))


def run(items):
    with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=SAMPLES, suffix='.yaml') as f:
        yaml.safe_dump({'items': items}, f, sort_keys=False)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True, env=ENV)
    os.unlink(f.name)
    return r


good = run(case(lambda o, c: None))
if good.returncode:
    sys.exit(f'The sound sample failed the check:\n{good.stdout}')
print('accepted: the sound sample')
failed = []
for name, fn in CASES.items():
    r = run(case(fn))
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
