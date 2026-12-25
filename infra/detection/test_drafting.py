"""Prove drafting.py verifies drafts and holds the review record. DE-1.3.8.

Each case runs drafting.py on an invented report and answer, or on a copy of the review
record and detections written under a temporary folder outside the repository.
Run from the repository root: python infra/detection/test_drafting.py
"""
import copy, datetime, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import drafting  # noqa: E402

REPORT = ('The actor sprays passwords against federated sign-in pages using T1110.003, a few tries per account.\n\n'
          'It then registers a new MFA device on each account it opens.')
RECS = drafting.records(REPORT, 'ADV-TEST-1')
GOOD = '\n'.join([
    'RULE: Spray across many accounts from one address',
    'BEHAVIOR: Failed sign-ins across many accounts from one address [rec:ADV-TEST-1-p1] "sprays passwords against federated sign-in pages using T1110.003"',
    'TECHNIQUE: T1110.003',
    'SEVERITY: medium',
    'SEARCH: index=azure Type=SigninLogs ResultType!=0 | stats dc(UserPrincipalName) AS accounts BY IPAddress | where accounts > 20',
    'FIRES ON: {"Type": "SigninLogs", "ResultType": "50126", "IPAddress": "198.51.100.7"}',
    'QUIET ON: {"Type": "SigninLogs", "ResultType": "0", "IPAddress": "198.51.100.7"}',
    'END RULE',
])
failures = []


def expect(name, ok):
    print(('ok: ' if ok else 'FAILED: ') + name)
    if not ok:
        failures.append(name)


def one(answer):
    return drafting.verify(answer, RECS)[0]


expect('the report is split by paragraph', [r['id'] for r in RECS[:2]] == ['ADV-TEST-1-p1', 'ADV-TEST-1-p2'])
expect('the collected data and existing rules travel with it', {'collected-data', 'existing-rules'} <= {r['id'] for r in RECS})
body = drafting.review_assist.request('rule-drafting', RECS, prompt_file='rule-drafting.md')[0]
expect('the request carries the rule drafting prompt', 'detection rule drafting assistant' in body['messages'][0]['content'])
expect('a well-formed draft verifies', one(GOOD)['verified'])
BAD = {
    'a quote the report does not hold': GOOD.replace('sprays passwords against', 'brute forces'),
    'a citation outside the request': GOOD.replace('[rec:ADV-TEST-1-p1]', '[rec:ADV-OTHER-p1]'),
    'a technique the report does not give': GOOD.replace('TECHNIQUE: T1110.003', 'TECHNIQUE: T1078'),
    'an index Splunk does not collect': GOOD.replace('index=azure', 'index=nowhere'),
    'a search that writes': GOOD.replace('| where accounts > 20', '| outputlookup sprayers.csv'),
    'a severity routing does not know': GOOD.replace('SEVERITY: medium', 'SEVERITY: urgent'),
    'no event to stay quiet on': GOOD.replace('QUIET ON: {"Type": "SigninLogs", "ResultType": "0", "IPAddress": "198.51.100.7"}\n', ''),
    'a citation only of the data list': GOOD.replace('[rec:ADV-TEST-1-p1] "sprays passwords against federated sign-in pages using T1110.003"', '[rec:collected-data] "index=azure"'),
}
for name, answer in BAD.items():
    expect(f'unverified: {name}', not one(answer)['verified'])

# The review record and the drafted rules.
reg = drafting.review_assist.load('tools', 'ai', 'use-cases.yaml')
prompts = drafting.review_assist.load('infra', 'prompts', 'register.yaml')
today = datetime.date(2099, 6, 10)
p = one(GOOD)
entry = drafting.run_entry('ADV-TEST-1', [p], '2099-06-01', 'test-model', 1)
tmp = tempfile.mkdtemp()
try:
    det_dir = os.path.join(tmp, 'detections')
    shutil.copytree(drafting.DET_DIR, det_dir)

    def run(items, rule=None):
        e = copy.deepcopy(entry)
        e['date'] = datetime.date(2099, 6, 1)
        e['items'][0].update(items)
        open(os.path.join(tmp, 'drafts.yaml'), 'w', encoding='utf-8').write(yaml.safe_dump({'runs': [e]}, sort_keys=False))
        if rule:
            open(os.path.join(det_dir, 'zz-drafted.yaml'), 'w', encoding='utf-8').write(yaml.safe_dump({'detections': [rule]}, sort_keys=False))
        elif os.path.exists(os.path.join(det_dir, 'zz-drafted.yaml')):
            os.remove(os.path.join(det_dir, 'zz-drafted.yaml'))
        return drafting.check(os.path.join(tmp, 'drafts.yaml'), det_dir, deciders={'Priya Raman'}, reg=reg, prompts=prompts, today=today)

    iid = entry['items'][0]['id']
    rule = {'name': 'Spray across many accounts from one address', 'drafted_from': iid}
    accepted = {'disposition': 'accepted', 'decided_by': 'Priya Raman', 'decided': datetime.date(2099, 6, 2), 'change': '!412',
                'rule': 'Spray across many accounts from one address'}
    expect('an accepted draft that became its rule passes', run(accepted, rule) == [])
    expect('a pending draft inside its window passes', run({}, None) == [])
    CASES = {
        'a draft pending past its window': ({}, None, '(4)'),
        'an accepted draft with no rule': (accepted, None, '(3)'),
        'an accepted draft with no merge request': (dict(accepted, change='by hand'), rule, '(3)'),
        'a decider outside the Security Team code owners': (dict(accepted, decided_by='Jordan Ellery'), rule, '(3)'),
        'an unverified draft accepted': (dict(accepted, verified=False, unverified_because='x'), rule, '(3)'),
        'a rule that claims a draft no one accepted': ({'disposition': 'rejected', 'decided_by': 'Priya Raman', 'decided': datetime.date(2099, 6, 2), 'reason': 'duplicate'}, rule, '(6)'),
    }
    for name, (items, r, rule_no) in CASES.items():
        if name == 'a draft pending past its window':
            e = copy.deepcopy(entry)
            e['date'] = datetime.date(2099, 1, 1)
            open(os.path.join(tmp, 'drafts.yaml'), 'w', encoding='utf-8').write(yaml.safe_dump({'runs': [e]}, sort_keys=False))
            errs = drafting.check(os.path.join(tmp, 'drafts.yaml'), det_dir, deciders={'Priya Raman'}, reg=reg, prompts=prompts, today=today)
        else:
            errs = run(items, r)
        expect(f'rejected: {name}', any(x.startswith(rule_no) for x in errs))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

expect('the real review record passes', drafting.check(deciders=drafting.security_team()) == [])
if failures:
    sys.exit(f'{len(failures)} drafting cases failed')
print('drafting.py verifies drafts and holds the review record in every case')
