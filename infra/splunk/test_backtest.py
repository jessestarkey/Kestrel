"""Prove backtest.py plans only new and changed rules and stops a noisy or broken one.
DE-1.3.6.

The live versions come from a copy of the real detections, and the head rule set is an
edited copy, both under a temporary directory outside the repository.
Run from the repository root: python infra/splunk/test_backtest.py
"""
import os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest as B  # noqa: E402

CFG = B.settings()
failures = []


def expect(name, cond):
    if not cond:
        failures.append(name)


tmp = tempfile.mkdtemp()
try:
    base_dir, head_dir = os.path.join(tmp, 'base'), os.path.join(tmp, 'head')
    shutil.copytree(os.path.join(HERE, 'detections'), base_dir)
    shutil.copytree(os.path.join(HERE, 'detections'), head_dir)
    p = B.plan(B.versions(B.rules(base_dir)), B.rules(head_dir), CFG)
    expect('an unchanged rule set plans no job', p['jobs'] == [] and p['removed'] == [])

    path = os.path.join(head_dir, 'correlation.yaml')
    doc = yaml.safe_load(open(path, encoding='utf-8'))
    doc['detections'][0]['search'] += ' | where domains >= 3'
    removed = doc['detections'].pop()
    doc['detections'].append(dict(removed, name='A new rule for the test', severity='low'))
    yaml.safe_dump(doc, open(path, 'w', encoding='utf-8'), sort_keys=False)
    p = B.plan(B.versions(B.rules(base_dir)), B.rules(head_dir), CFG)
    names = {j['rule'] for j in p['jobs']}
    expect('a changed rule is planned', doc['detections'][0]['name'] in names)
    expect('a new rule is planned', 'A new rule for the test' in names)
    expect('only the changed and new rules are planned', len(names) == 2)
    expect('a removed rule is listed for removal', p['removed'] == [removed['name']])
    expect('each job runs over the backtest window', all(j['job']['earliest_time'] == f"-{CFG['window_days']}d@d" for j in p['jobs']))
    expect('a generating search keeps its leading pipe', all(not j['job']['search'].startswith('search |') for j in p['jobs']))

    ok = {j['rule']: {'ran': True, 'rows': 0} for j in p['jobs']}
    expect('rules that ran quietly pass', B.judge(p, ok, CFG) == [])
    noisy = dict(ok, **{'A new rule for the test': {'ran': True, 'rows': (CFG['budget_per_day']['low'] + 1) * CFG['window_days']}})
    expect('a rule over its budget is stopped', any('over its budget' in x for x in B.judge(p, noisy, CFG)))
    broken = dict(ok, **{doc['detections'][0]['name']: {'ran': False, 'rows': 0}})
    expect('a rule that did not run is stopped', any('did not run' in x for x in B.judge(p, broken, CFG)))
    expect('a rule with no result is stopped', len(B.judge(p, {}, CFG)) == 2)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failures:
    sys.exit('test_backtest.py failed: ' + '; '.join(failures))
print('backtest.py passed all 11 cases')
