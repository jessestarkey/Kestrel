"""Prove status.py builds the compliance store and alerts only on change. CO-1.2.1 and CO-1.2.2.

The test feeds status.py the real STIG checklist and ARF from the DI-3.1.2 trial, then a
second checklist built from the first with one passing rule now open and one open rule
now passing. It also feeds notional Azure Policy states, kube-bench output in both of its
shapes, and a fleet result entered by hand. Each step's events must match what the rules
in schedule.yaml require. Everything is written outside the repository.
Run from the repository root: python infra/compliance/test_status.py
"""
import copy, datetime as dt, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import status  # noqa: E402

EV = os.path.join(ROOT, 'evidence', 'DI', 'DI-3', 'DI-3.1', 'DI-3.1.2')
INVENTORY = json.load(open(os.path.join(ROOT, 'infra', 'drift', 'fixtures', 'inventory.json'), encoding='utf-8'))
INVENTORY.append({'name': 'gcs-01', 'class': 'ground-control-station', 'owner_team': 'Fleet Operations'})
NOW = status.stamp('2026-12-02T00:00:00Z')
TMP = tempfile.mkdtemp()
failures = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    failures.extend([] if ok else [name])


def kinds(events, kind):
    return [e for e in events if e['kind'] == kind]


try:
    cklb = json.load(open(os.path.join(EV, 'dc-dns-01-rhel9-stig.cklb'), encoding='utf-8'))
    rules = cklb['stigs'][0]['rules']
    opened = sorted(r['group_id'] for r in rules if r['status'] == 'open')
    passing = sorted(r['group_id'] for r in rules if r['status'] == 'not_a_finding')

    # First run: the trial's real results. Every failure is a newly covered rule.
    store = {}
    arf = status.from_arf(os.path.join(EV, 'stig-rhel9-arf.xml.gz'))
    first = arf + status.from_cklb(os.path.join(EV, 'dc-dns-01-rhel9-stig.cklb'))
    ev = status.run(first, store, INVENTORY, NOW)
    arf_fails = sum(r['status'] == 'fail' for e in arf for r in e['rules'].values())
    expect('the real ARF yields its failed rules', arf_fails == 4)
    expect('every failure on a first evaluation alerts as a new rule', len(kinds(ev, 'alert')) == arf_fails + len(opened)
           and all(a['transition'] == 'new-rule-fails' for a in kinds(ev, 'alert')))
    expect("alerts go to the asset's owning team", all(a['owner_team'] == 'Network' for a in kinds(ev, 'alert')))
    expect('the checklist is keyed to its STIG release', any(e['baseline'] == 'RHEL_9_STIG V2R10' for e in kinds(ev, 'status')))
    stale = {(e['asset'], e['surface']) for e in kinds(ev, 'stale')}
    expect('an asset with no result reads stale', ('dc-app-01', 'hosts') in stale and ('dc-dns-01', 'hosts') not in stale)
    expect('the fleet is not judged by the clock', not any(s == 'fleet' for _, s in stale))

    # Second run: the same checklist a week later, one rule regressed and one fixed.
    later = copy.deepcopy(cklb)
    for r in later['stigs'][0]['rules']:
        r['updatedAt'] = '2026-12-08T10:00:00.000Z'
        if r['group_id'] == passing[0]:
            r['status'] = 'open'
        elif r['group_id'] == opened[0]:
            r['status'] = 'not_a_finding'
    path = os.path.join(TMP, 'later.cklb')
    json.dump(later, open(path, 'w', encoding='utf-8'))
    ev = status.run(status.from_cklb(path), store, INVENTORY, status.stamp('2026-12-08T12:00:00Z'))
    alerts = kinds(ev, 'alert')
    expect('only the regressed rule alerts', [(a['rule'], a['transition']) for a in alerts] == [(passing[0], 'passed-now-fails')])
    expect('the fixed rule resolves', [e['rule'] for e in kinds(ev, 'resolved')] == [opened[0]])
    expect('a standing failure keeps its first-failed time', store['dc-dns-01|RHEL_9_STIG V2R10']['rules'][opened[1]]['first_failed'].startswith('20'))

    # The same result again changes nothing.
    ev = status.run(status.from_cklb(path), store, INVENTORY, status.stamp('2026-12-08T16:00:00Z'))
    expect('a repeated result raises nothing', not kinds(ev, 'alert') and not kinds(ev, 'resolved'))

    # Azure Policy states, then a later state where one compliant definition fails.
    states = [{'resourceId': '/subscriptions/x/resourcegroups/rg/providers/microsoft.sql/servers/sql-kestrel-portal', 'complianceState': c,
               'policyDefinitionId': f'/providers/x/policydefinitions/{d}', 'policyAssignmentId': '/providers/x/policyassignments/kestrel-il5',
               'timestamp': '2026-12-01T06:00:00Z'} for d, c in (('sql-tls', 'Compliant'), ('sql-public-off', 'Compliant'), ('sql-audit', 'Exempt'))]
    p1 = os.path.join(TMP, 'states1.json')
    json.dump(states, open(p1, 'w'))
    status.run(status.from_policy_states(p1, '2026-12-01T06:00:00Z'), store, INVENTORY, NOW)
    states[1]['complianceState'], states[1]['timestamp'] = 'NonCompliant', '2026-12-02T06:00:00Z'
    json.dump(states, open(p1, 'w'))
    ev = status.run(status.from_policy_states(p1, '2026-12-02T06:00:00Z'), store, INVENTORY, status.stamp('2026-12-02T07:00:00Z'))
    expect('a policy that passed and now fails alerts the owner', [(a['rule'], a['owner_team']) for a in kinds(ev, 'alert')] == [('sql-public-off', 'Platform')])
    expect('an exempt state is not evaluated', 'sql-audit' not in store['sql-kestrel-portal|azure-policy kestrel-il5']['rules'])

    # kube-bench, as one benchmark's controls and as a wrapped list.
    one = {'id': '4', 'version': 'cis-1.9', 'text': 'Worker Node Security Configuration', 'node_type': 'node',
           'tests': [{'section': '4.1', 'results': [{'test_number': '4.1.1', 'status': 'PASS'}, {'test_number': '4.1.2', 'status': 'FAIL'},
                                                    {'test_number': '4.1.3', 'status': 'WARN'}]}]}
    for shape, body in (('single', one), ('wrapped', {'Controls': [one], 'Totals': {}})):
        p2 = os.path.join(TMP, f'{shape}.json')
        json.dump(body, open(p2, 'w'))
        evs = status.from_kube_bench(f'aks-mt1-prod={p2}', '2026-12-02T01:00:00Z')
        expect(f'kube-bench {shape} output yields one pass and one fail, and skips the warning',
               len(evs) == 1 and sorted(r['status'] for r in evs[0]['rules'].values()) == ['fail', 'pass'])

    # A fleet result entered after a maintenance window alerts, and corrects nothing.
    p3 = os.path.join(TMP, 'fleet.json')
    json.dump({'asset': 'gcs-01', 'baseline': 'GCS manufacturer baseline 3.2', 'time': '2026-12-01T20:00:00Z',
               'rules': {'GCS-12': {'status': 'fail', 'severity': 'medium'}}}, open(p3, 'w'))
    ev = status.run(status.from_manual(p3), store, INVENTORY, NOW)
    fa = kinds(ev, 'alert')
    expect('fleet drift alerts its owner with no automated correction',
           len(fa) == 1 and fa[0]['owner_team'] == 'Fleet Operations' and fa[0].get('automated_correction') is False)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
if failures:
    sys.exit(f'{len(failures)} expectations failed')
print('status.py: every expectation held')
