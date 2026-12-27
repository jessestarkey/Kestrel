"""Prove drift.py finds, rates, and routes each kind of departure. DI-4.3.1 to DI-4.6.1.

The sample exports in fixtures/ hold one case of each kind. The STIG checklists are built
at run time from the real checklist in evidence/DI/DI-3/DI-3.1/DI-3.1.2, with two accepted rules turned
open in the latest scan. A second run with the first run's state proves a fixed finding
is written once as resolved and a standing one keeps its first-seen time.
Run from the repository root: python infra/drift/test_drift.py
"""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FX = os.path.join(HERE, 'fixtures')
sys.path.insert(0, HERE)
import drift  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


with tempfile.TemporaryDirectory() as tmp:
    ck = os.path.join(tmp, 'checklists')
    os.makedirs(ck)
    accepted = json.load(open(os.path.join(ROOT, 'evidence', 'DI', 'DI-3', 'DI-3.1', 'DI-3.1.2', 'dc-dns-01-rhel9-stig.cklb'), encoding='utf-8'))
    json.dump(accepted, open(os.path.join(ck, 'dc-dns-01.accepted.cklb'), 'w', encoding='utf-8'))
    latest = json.loads(json.dumps(accepted))
    flipped = [r for r in latest['stigs'][0]['rules'] if r['status'] == 'not_a_finding'][:2]
    for r in flipped:
        r['status'] = 'open'
    json.dump(latest, open(os.path.join(ck, 'dc-dns-01.latest.cklb'), 'w', encoding='utf-8'))
    # A host with an accepted checklist and no scan since.
    json.dump(accepted, open(os.path.join(ck, 'dc-app-01.accepted.cklb'), 'w', encoding='utf-8'))

    read = lambda n: json.load(open(os.path.join(FX, n), encoding='utf-8'))
    exports = {'policy-states': read('policy-states.json'), 'defender-assessments': read('defender-assessments.json'),
               'resource-properties': read('resource-properties.json'), 'listening-services': read('acas-services.json'),
               'stig-checklists': ck}
    inv = read('inventory.json')
    reg = drift.register()
    import datetime as dt
    t0 = dt.datetime(2028, 9, 1, 10, tzinfo=dt.timezone.utc)
    lines, state, plan = drift.run(reg, exports, inv, {}, t0)
    found = {(r['monitor'], r['asset'].rsplit('/', 1)[-1].split('.')[0], r['rule']): r for r in lines if r['kind'] == 'finding'}
    sev = lambda *k: (found.get(k) or {}).get('severity')

    expect('a production storage account open to public access is high', sev('storage', 'stkestrelevidence', 'kestrel-storage-public-network-disabled') == 'high')
    expect("a foundation model's public endpoint re-enabled is critical", sev('platform', 'oai-kestrel-ml-prod', 'kestrel-ai-public-network-disabled') == 'critical')
    expect('prompt logging back on is critical', sev('platform', 'oai-kestrel-ml-prod', 'ContentLogging') == 'critical')
    expect('an account with prompt logging off raises nothing', not any(k[1] == 'oai-kestrel-mt1-prod' for k in found))
    expect('a dev/test vault without its logging is low', sev('platform', 'kv-kestrel-mt1-devtest', 'kestrel-log-keyvault') == 'low')
    expect('a policy outside the platform baselines is left to its own outcome', not any(k[2] == 'kestrel-required-tags' for k in found))
    expect('storage encryption is left to the KMP', not any(k[2] == 'kestrel-sql-cmk' for k in found))
    expect('a cluster off its logging baseline is a compute finding', sev('compute', 'aks-mt1-prod', 'kestrel-log-aks-audit') == 'medium')
    expect('a VDI desktop failing a Defender recommendation is a compute finding',
           any(k[0] == 'compute' and k[1] == 'vdi-admin-01' for k in found))
    expect('an unwatched resource type is ignored', not any(k[1] == 'pip-x' for k in found))
    expect('each accepted STIG rule now open is drift', all(sev('compute', 'dc-dns-01', r['group_id']) == 'medium' for r in flipped))
    expect('a host with no scan since its accepted checklist is drift', sev('compute', 'dc-app-01', 'no-scan') == 'medium')
    expect('Telnet on a Tier 0 domain controller is high', sev('services', 'dc-adds-01', 'tcp/23') == 'high')
    expect("a domain controller's dynamic RPC port is allowed", ('services', 'dc-adds-01', 'tcp/50123') not in found)
    expect('a service its segment allows raises nothing', ('services', 'dc-dns-01', 'udp/53') not in found and ('services', 'dc-dns-01', 'tcp/22') not in found)
    expect('an unlisted port on a production host is medium', sev('services', 'dc-app-01', 'tcp/8080') == 'medium')
    expect('an unlisted port on a dev/test spoke is low', any(k[0] == 'services' and k[2] == 'tcp/9000' and r['severity'] == 'low' for k, r in found.items()))
    expect('a plugin outside port enumeration is ignored', sum(1 for k in found if k[2] == 'tcp/8080') == 1)
    expect('each finding names its owner and queue', all(r['owner_team'] and r['queue'] == reg['severities'][r['severity']]['queue'] for r in found.values()))
    expect('a high finding goes to the on-call analyst, a medium one to its owner',
           found[('services', 'dc-adds-01', 'tcp/23')]['queue'] == 'security-team-on-call' and found[('services', 'dc-app-01', 'tcp/8080')]['queue'] == 'asset-owners')
    expect('a high finding is due within 24 hours', found[('services', 'dc-adds-01', 'tcp/23')]['fix_by'] == '2028-09-02T10:00:00Z')
    expect('every new finding opens one request', len(plan['open']) == len(found))
    assets = {(r['monitor'], r['asset'].rsplit('/', 1)[-1]): r['open_findings'] for r in lines if r['kind'] == 'asset'}
    expect('a watched asset with nothing open counts as conforming', assets.get(('storage', 'sql-kestrel-portal')) == 0)
    expect('a watched asset counts its open findings', assets.get(('platform', 'oai-kestrel-ml-prod')) == 2)

    # The second run: the storage account is fixed, and everything else stands.
    exports['policy-states'] = [r for r in exports['policy-states'] if 'stkestrelevidence' not in r['resourceId']]
    t1 = dt.datetime(2028, 9, 1, 11, tzinfo=dt.timezone.utc)
    lines2, state2, plan2 = drift.run(reg, exports, inv, state, t1)
    resolved = [r for r in lines2 if r['kind'] == 'finding' and r['status'] == 'resolved']
    expect('a fixed finding is written once as resolved and closes its request',
           len(resolved) == 1 and 'stkestrelevidence' in resolved[0]['asset'] and len(plan2['close']) == 1)
    expect('a standing finding keeps its first-seen time and opens no second request',
           all(r['first_seen'] == '2028-09-01T10:00:00Z' for r in lines2 if r['kind'] == 'finding' and r['status'] == 'open') and not plan2['open'])

# The inventory export names tags as the schema does, and keeps retired records.
reg = drift.register(os.path.join(HERE, 'monitoring.yaml'))
ctx = drift.Context([{'id': '/x/vm-a', 'name': 'vm-a', 'owner-team': 'Data', 'environment': 'devtest', 'subscription': 'data-devtest', 'status': 'in service'},
                     {'id': '/x/vm-b', 'name': 'vm-b', 'owner-team': 'ML', 'status': 'retired'}], reg, {})
expect('an export tag named as the schema names it gives the owner', ctx.of('/x/vm-a')['owner_team'] == 'Data')
expect('a retired record gives no owner', ctx.of('/x/vm-b')['owner_team'] == 'Unowned')

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('every drift case held')
