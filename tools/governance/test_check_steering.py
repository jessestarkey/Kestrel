"""Prove check_steering.py accepts the committed log and rejects broken copies.

The committed meeting carries DATE-PENDING until the coordinator records it, so the sound
sample dates it from the demo clock. Each case breaks the sample one way and names text
the check's error must contain. Copies are written outside the repository.
Run from the repository root: python tools/governance/test_check_steering.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_steering.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'steering.yaml'), encoding='utf-8'))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()


def d(days):
    return (CLOCK + dt.timedelta(days=days)).isoformat()


def dated(s):
    for m in s['meetings']:
        if m.get('date') == 'DATE-PENDING':
            m['date'] = d(-5)
    return s


def item(s, iid):
    return next(i for i in s['items'] if i['id'] == iid)


def awaiting(s, iid):
    """The item as it stood while its request for a later date waited on the AO.

    The AO answered the committed log's last such requests on 2030-08-30, so each case on
    the awaiting state builds one from the demo clock first."""
    it = item(s, iid)
    it.pop('ao_answer', None)
    it.update(due=d(-30), awaiting_ao={'sent': d(-20), 'asks': d(60), 'record': 'evidence/GV/GV-1/GV-1.4/GV-1.4.3/2030-07.md',
                                       'awaits': 'The AO\'s concurrence with a later date', 'answer_due': d(1)})
    return it


def second_meeting(s, carried):
    s['meetings'].append({'id': f"SC-2028-{len(s['meetings']) + 1:02d}", 'date': d(-1), 'present': list(s['meetings'][0]['present']),
                          'carried': carried})


CASES = {
    'a member named as a person': (lambda s: s['charter']['members'].append({'position': 'Ruth Castellanos', 'role': 'Engineer'}), 'reads as a person'),
    'a quorum position that is not a member': (lambda s: s['charter']['quorum']['all_of'].append('contracting officer'), 'not a member position'),
    'no AO-retained authorities': (lambda s: s['charter'].pop('ao_retains'), 'ao_retains'),
    'the committee accepting risk': (lambda s: s['authority']['risk'].update(accepts='Low'), 'accepts no risk'),
    'a schedule tier with no threshold': (lambda s: s['authority']['schedule'].pop('decides_up_to_days'), 'schedule tier'),
    'an item out of sequence': (lambda s: item(s, 'GOV-2028-003').update(id='GOV-2028-009'), 'out of sequence'),
    'a team as owner': (lambda s: item(s, 'GOV-2028-002').update(owner='Platform Team'), 'named person'),
    'an unknown source kind': (lambda s: item(s, 'GOV-2028-007')['source'].update(kind='hallway'), 'its source must be'),
    'a closed item with no outcome': (lambda s: item(s, 'GOV-2028-005').pop('outcome'), 'closed item'),
    'an acceptance the register lacks': (lambda s: item(s, 'GOV-2028-007').update(acceptance='ACC-1999-001'), 'acceptance register lacks'),
    'a meeting after the clock': (lambda s: s['meetings'][0].update(date=d(3)), 'after the demo clock'),
    'a meeting without quorum': (lambda s: s['meetings'][0].update(present=['program manager', 'ISSM', 'Platform Team']), 'quorum'),
    'an open item dropped from the next meeting': (lambda s: second_meeting(s, ['GOV-2028-002', 'GOV-2028-003']), 'did not carry forward open item GOV-2028-008'),
    'a closed item carried': (lambda s: second_meeting(s, ['GOV-2028-001', 'GOV-2028-002', 'GOV-2028-003', 'GOV-2028-004', 'GOV-2028-007']), 'not open when it met'),
    'an open item past due': (lambda s: item(s, 'GOV-2028-008').update(due='2000-01-31'), 'open past its due date'),
    'a supplier escalation with no item': (lambda s: item(s, 'GOV-2028-004')['source'].update(ref='SCRM-99'), 'SCRM-16: escalated'),
    'an item past due with no request to the AO': (lambda s: awaiting(s, 'GOV-2029-024').pop('awaiting_ao'), 'GOV-2029-024: open past its due date'),
    'an AO answer window that has passed': (lambda s: awaiting(s, 'GOV-2029-024')['awaiting_ao'].update(answer_due=d(-1)), 'so record it'),
    'a request sent after the clock': (lambda s: awaiting(s, 'GOV-2029-025')['awaiting_ao'].update(sent=d(2), answer_due=d(10)), 'the date sent, on or before the clock'),
    'a request record not on file': (lambda s: awaiting(s, 'GOV-2029-025')['awaiting_ao'].update(record='evidence/GV/GV-1/GV-1.4/GV-1.4.3/no-such-record.md'), 'which exists'),
    'a request asking for no later date': (lambda s: awaiting(s, 'GOV-2029-026')['awaiting_ao'].update(asks=item(s, 'GOV-2029-026')['due']), 'after the due date'),
    'a closed item awaiting the AO': (lambda s: item(s, 'GOV-2028-005').update(awaiting_ao=dict(awaiting(s, 'GOV-2029-024')['awaiting_ao'])), 'only an open item awaits the AO'),
}


def run(s):
    p = os.path.join(TMP, 'steering.yaml')
    with open(p, 'w', encoding='utf-8') as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, cwd=ROOT)


try:
    failures = []
    if run(BASE).returncode != 0:
        failures.append('the committed log fails the check')
    sound = dated(copy.deepcopy(BASE))
    r = run(sound)
    if r.returncode != 0:
        failures.append(f'the dated sample fails: {r.stdout.strip()}')
    for name, (break_it, expect) in CASES.items():
        s = copy.deepcopy(sound)
        break_it(s)
        r = run(s)
        if r.returncode == 0 or expect not in r.stdout:
            failures.append(f'{name}: not rejected as expected ({r.stdout.strip()[:200]})')
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_steering.py accepts the committed log and rejects all {len(CASES)} broken copies')
