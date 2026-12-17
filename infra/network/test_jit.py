"""Prove jit.py opens only valid windows and closes every expired one. NE-2.7.2.

The times are fixed in the cases, so no result depends on today's date.
Run from the repository root: python infra/network/test_jit.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jit import decide  # noqa: E402

NOW = '2028-07-10T14:00:00Z'
GOOD = {'key': 'JIT-2028-0001', 'links': [{'type': 'change', 'id': 'CHG-2028-0101'}],
        'target': {'spoke': 'vdi', 'subnet': 'pool-ml'}, 'source': '10.20.32.15/32',
        'start': '2028-07-10T13:30:00Z', 'end': '2028-07-10T15:30:00Z'}


def run(**changes):
    q = dict(GOOD, **changes)
    return decide({'now': NOW, 'requests': [q], 'rules': []})


failed = []


def expect(label, ok):
    print(('passed: ' if ok else 'FAILED: ') + label)
    if not ok:
        failed.append(label)


r = run()
expect('a valid request opens one rule', len(r['open']) == 1 and r['open'][0]['port'] == 3389 and r['open'][0]['destination'] == '10.20.34.0/24')
expect('the rule takes a priority from the JIT range', 3900 <= r['open'][0]['priority'] <= 3949)
expect('a request with no change or incident is refused', run(links=[])['refused'])
expect('a window over three hours is refused', run(end='2028-07-10T17:00:00Z')['refused'])
expect('a source outside the platform pool is refused', run(source='10.20.33.9/32')['refused'])
expect('a source wider than one address is refused', run(source='10.20.32.0/28')['refused'])
expect('a target that is not a JIT target is refused', run(target={'spoke': 'vdi', 'subnet': 'image-build'})['refused'])
expect('a record ID of the wrong form is refused', run(key='VSA-2028-0001')['refused'])
expect('a window not yet open opens nothing', not run(start='2028-07-10T15:00:00Z', end='2028-07-10T16:00:00Z')['open'])
closed = decide({'now': NOW, 'requests': [], 'rules': [
    {'name': 'jit-jit-2028-0002', 'priority': 3900, 'description': 'JIT-2028-0002 until 2028-07-10T13:59:00Z'},
    {'name': 'jit-jit-2028-0003', 'priority': 3901, 'description': 'no end recorded'},
    {'name': 'jit-jit-2028-0004', 'priority': 3902, 'description': 'JIT-2028-0004 until 2028-07-10T15:00:00Z'},
    {'name': 'fw-f17-cssp-pool-to-monitoring-tcp', 'priority': 300, 'description': ''}]})
expect('an expired window and one with no end are closed, and nothing else', closed['close'] == ['jit-jit-2028-0002', 'jit-jit-2028-0003'])

raw = decide({'now': NOW, 'fields': {'subnet': 's', 'source': 'a', 'start': 'b', 'end': 'c'},
              'issues': [{'key': 'JIT-2028-0005', 'fields': {'issuelinks': [{'type': {'name': 'Incident'}, 'outwardIssue': {'key': 'INC-2028-0042'}}],
                                                             's': 'pool-cssp', 'a': '10.20.32.20/32', 'b': GOOD['start'], 'c': GOOD['end']}}],
              'nsg_rules': [{'name': 'jit-jit-2028-0006', 'properties': {'priority': 3900, 'description': 'JIT-2028-0006 until 2028-07-10T12:00:00Z'}}]})
expect('the raw form from the playbook opens and closes the same way', len(raw['open']) == 1 and raw['open'][0]['priority'] == 3900 and raw['close'] == ['jit-jit-2028-0006'])

if failed:
    sys.exit(f'{len(failed)} JIT cases failed')
print('every JIT case behaved')
