"""Prove deploy_detections.py sends only the planned rules, in their rendered form. DE-1.3.6.

Run from the repository root: python infra/splunk/test_deploy_detections.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deploy_detections as D  # noqa: E402

text = open(D.CONF, encoding='utf-8').read()
conf = D.stanzas(text)
failures = []


def expect(name, cond):
    if not cond:
        failures.append(name)


plan = {'jobs': [{'rule': 'Findings from several security domains on one entity', 'new': True},
                 {'rule': 'Password spray against the directory', 'new': False}],
        'removed': ['A rule that was removed']}
reqs = D.requests(plan, text)
expect('one request per planned rule and per removal', len(reqs) == 3)
expect('a new rule is created by name', reqs[0][0] == 'POST' and reqs[0][1] == D.ENDPOINT and reqs[0][2]['name'] == 'KESTREL - Findings from several security domains on one entity')
expect('a changed rule is updated at its own path', reqs[1][1].endswith('KESTREL%20-%20Password%20spray%20against%20the%20directory'))
expect('a rule carries its rendered search and version', 'kestrel_rule_version' in reqs[1][2]['search'])
expect('a removed rule is deleted', reqs[2][0] == 'DELETE' and reqs[2][2] is None)
expect('every request writes only to the detection app', all('/kestrel_detections/' in p for _, p, _ in reqs))
try:
    D.requests({'jobs': [{'rule': 'Not rendered', 'new': True}], 'removed': []}, text)
    failures.append('a rule missing from the rendered app is refused')
except SystemExit:
    pass

if failures:
    sys.exit('test_deploy_detections.py failed: ' + '; '.join(failures))
print('deploy_detections.py passed all 7 cases')
