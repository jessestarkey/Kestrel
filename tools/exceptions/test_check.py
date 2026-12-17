"""Prove check.py rejects a policy exception register that breaks one of its rules.

Each case changes a copy of register.yaml, a copy of the risk acceptance register, or a
notional tool register written for the test, and runs the check on the copies. The base
copy adds one valid policy exception and one notional tool register, so every rule has an
entry to act on. Dates are fixed relative to the demo clock, so no case depends on the
day it runs.
Run from the repository root: python tools/exceptions/test_check.py
"""
import copy, datetime as dt, json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))
ACC = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
d = lambda n: (CLOCK + dt.timedelta(days=n)).isoformat()

ACCEPTANCE = {'id': 'ACC-2099-001', 'request': 'RACC-99', 'source': {'kind': 'Policy exception', 'ref': 'PEX-2099-001'},
              'status': 'granted', 'decided': d(-30), 'expires': d(300), 'extensions': []}
POLICY = {'id': 'PEX-2099-001', 'request': 'PEXR-1', 'requirement': {'document': 'amp', 'section': 'Section 4'},
          'scope': 'One notional account', 'reason': 'Notional reason', 'compensating': 'Notional measure', 'owner': 'IT Operations',
          'blocks': 'IT Operations', 'acceptance': 'ACC-2099-001', 'approved': d(-30), 'ends': d(200), 'renewals': 0, 'status': 'granted'}
TOOL = {'items': [{'name': 'T-1', 'why': 'Notional', 'instead': 'Notional measure', 'who': 'ISSM', 'on': d(-10), 'until': d(60)}]}


def tool_register(path):
    return {'id': 'notional-tool', 'title': 'Notional tool exceptions', 'outcome': 'GV-2.2', 'file': path, 'path': 'items',
            'owner': 'Platform Team', 'fields': {'id': 'name', 'reason': 'why', 'compensating': 'instead', 'approver': 'who',
                                                 'approved': 'on', 'ends': 'until'}}


def policy(**kw):
    return lambda r, a, t: r['exceptions'][0].update(kw)


def tool(**kw):
    return lambda r, a, t: t['items'][0].update(kw)


CASES = {
    'a tool register that does not exist': lambda r, a, t: r['registers'][0].update(file='infra/gitlab/no-such-file.yaml'),
    'a tool register path the file does not hold': lambda r, a, t: r['registers'][1].update(path='waiver_list'),
    'a tool register dropped from the index': lambda r, a, t: r['registers'].pop(0),
    'a key listed as no exception without a reason': lambda r, a, t: r['not_exceptions'][0].pop('why'),
    'a tool register with no end date mapped': lambda r, a, t: r['registers'][-1]['fields'].pop('ends'),
    'a tool exception past its end': tool(until=d(-1)),
    'a tool exception longer than a year': tool(on=d(-10), until=d(400)),
    'a tool exception with no compensating measures': tool(instead=None),
    'a tool exception with no owner': lambda r, a, t: r['registers'][-1].pop('owner'),
    'an unmapped reason without a citing approver': lambda r, a, t: r['registers'][-1]['fields'].pop('reason'),
    'a policy exception with no requirement': policy(requirement={'document': 'handbook', 'section': '2'}),
    'a policy exception past its acceptance': policy(ends=d(320)),
    'a policy exception on a refused acceptance': lambda r, a, t: a['acceptances'][-1].update(status='refused'),
    'a policy exception on another kind of acceptance': lambda r, a, t: a['acceptances'][-1]['source'].update(kind='Threat model'),
    'a policy exception approved off its acceptance date': policy(approved=d(-29)),
    'a policy exception past its end': policy(ends=d(-1)),
    'an ended policy exception with no outcome': policy(status='remediated'),
    'an expired policy exception that names no finding': policy(status='expired', outcome='It lapsed'),
    'a policy exception with an unknown status': policy(status='paused'),
    'a policy exception renewed twice without the committee': policy(renewals=2),
    'two policy exceptions with one ID': lambda r, a, t: r['exceptions'].append(copy.deepcopy(r['exceptions'][0])),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    paths = {k: os.path.join(tmp, k + '.yaml') for k in ('register', 'acceptances', 'tool')}
    for name, change in [('the valid copies', None)] + list(CASES.items()):
        r, a, t = copy.deepcopy(REG), copy.deepcopy(ACC), copy.deepcopy(TOOL)
        r['registers'].append(tool_register(paths['tool']))
        r['exceptions'] = [copy.deepcopy(POLICY)]
        a['acceptances'].append(copy.deepcopy(ACCEPTANCE))
        if change:
            change(r, a, t)
        for k, v in (('register', r), ('acceptances', a), ('tool', t)):
            yaml.safe_dump(v, open(paths[k], 'w', encoding='utf-8'), sort_keys=False)
        res = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), paths['register'], paths['acceptances']],
                             capture_output=True, text=True)
        if bool(res.returncode) != bool(change):
            failed.append(name)
            print(res.stdout)
        print(f"{'rejected' if res.returncode else 'accepted'}: {name}")

    # A tool exception within the notice period passes, and is reported.
    r, a = copy.deepcopy(REG), copy.deepcopy(ACC)
    r['registers'].append(tool_register(paths['tool']))
    yaml.safe_dump(r, open(paths['register'], 'w', encoding='utf-8'), sort_keys=False)
    yaml.safe_dump(a, open(paths['acceptances'], 'w', encoding='utf-8'), sort_keys=False)
    t = copy.deepcopy(TOOL)
    t['items'][0].update(until=d(20), renewals=1)
    r['registers'][-1]['fields']['renewals'] = 'renewals'
    yaml.safe_dump(r, open(paths['register'], 'w', encoding='utf-8'), sort_keys=False)
    yaml.safe_dump(t, open(paths['tool'], 'w', encoding='utf-8'), sort_keys=False)
    res = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), paths['register'], paths['acceptances']],
                         capture_output=True, text=True)
    ok = res.returncode == 0 and 'notional-tool T-1' in res.stdout and 'steering committee' in res.stdout
    print(f"{'reported' if ok else 'NOT REPORTED'}: an exception ending within the notice period, renewed once")
    if not ok:
        failed.append('the notice')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken registers rejected, the valid copies pass, and the notice is reported')
