"""Prove the isolation check rejects a broken register, rule base, or playbook, and the
guards refuse what they must. RS-3.2.1.

Each case edits a copy of the inputs in memory and runs check_isolation.check on it. The
guard cases use the real registers and a fixed time far from the demo clock.
Run from the repository root: python infra/response/test_isolation.py
"""
import copy, datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_isolation as ci
import incident_block
import isolation_guard

y = ci.y
BASE = {
    'iso': y('infra', 'response', 'isolation.yaml'),
    'playbooks': y('infra', 'splunk', 'playbooks.yaml'),
    'rb': y('infra', 'network', 'rulebase.yaml'),
    'flows': y('infra', 'network', 'flows.yaml'),
    'segments': y('infra', 'network', 'segments.yaml')['segments'],
    'feed': y('infra', 'detection', 'ioc-feed.yaml'),
    'aci_tf': open(os.path.join(ci.ROOT, 'infra', 'network', 'aci', 'main.tf'), encoding='utf-8').read(),
    'irp': open(os.path.join(ci.ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read(),
    'collect_actions': set(y('infra', 'response', 'collection.yaml')['collect_actions']),
}


def rule(d, name):
    return next(r for r in d['rb']['rules'] if r['name'] == name)


def pb(d, pid):
    return next(p for p in d['playbooks']['playbooks'] if p['id'] == pid)


def move_last(d, name):
    r = rule(d, name)
    d['rb']['rules'].remove(r)
    d['rb']['rules'].insert(-1, r)


CASES = {
    'a containment with no guard': lambda d: d['playbooks']['actions']['aci-quarantine'].pop('guard'),
    'a fabric with no reversal': lambda d: d['iso']['enforcement_points']['fabric'].pop('release'),
    'a release playbook missing a reversal': lambda d: pb(d, 'PB-QUARANTINE-RELEASE').update(steps=['incident-enrich', 'aci-release']),
    'no dynamic group in the rule base': lambda d: d['rb'].pop('dynamic_groups'),
    'a quarantine deny after an allow': lambda d: move_last(d, 'deny-from-quarantine'),
    'an extra allow from quarantine': lambda d: rule(d, 'f29-quarantine-sensor').update(name='f29-quarantine-web'),
    'no deny into quarantine': lambda d: d['rb']['rules'].remove(rule(d, 'deny-to-quarantine')),
    'a fabric contract keeps_open does not name': lambda d: d['iso']['enforcement_points']['fabric']['consumes'].append('core-services'),
    'Tier 0 quarantinable': lambda d: d['iso']['enforcement_points']['fabric']['excluded'].pop(0),
    'an excluded segment from another site': lambda d: d['iso']['enforcement_points']['fabric']['excluded'].append({'segment': 'alt-tier0', 'reason': 'x', 'instead': 'y'}),
    'an ACI root that ignores the file': lambda d: d.update(aci_tf=d['aci_tf'].replace('response/isolation.yaml', 'elsewhere.yaml')),
    'an incident block below the block tier': lambda d: d['iso']['indicator_block'].update(confidence=70),
    'an incident block held a year': lambda d: d['iso']['indicator_block'].update(hold_days=365),
    'a gap with no stand-in': lambda d: d['iso']['not_automated'][1].pop('instead'),
    'a quarantine before collection': lambda d: pb(d, 'PB-DC-HOST-QUARANTINE').update(steps=['incident-enrich', 'workload-quarantine', 'evidence-collect', 'aci-quarantine']),
    'an IRP with no isolation paragraph': lambda d: d.update(irp=d['irp'].replace('**Network isolation.**', '**Isolation.**')),
}

failed = []
if ci.check(**copy.deepcopy(BASE)):
    failed.append('the real registers')
for name, edit in CASES.items():
    d = copy.deepcopy(BASE)
    edit(d)
    bad = ci.check(**d)
    print(f"{'rejected' if bad else 'ACCEPTED'}: {name}")
    if not bad:
        failed.append(name)

# The fabric guard.
iso, cont, segs = BASE['iso'], y('infra', 'response', 'containment.yaml'), BASE['segments']
app = next(s for s in segs if s['id'] == 'dc-app-hosts')
host = app['range'].split('/')[0].rsplit('.', 1)[0] + '.20'
GUARD = [
    (('aci-quarantine', 'app-host-01', host, 'dc-app-hosts', False), 'approval'),
    (('aci-quarantine', 'dc01', '10.0.0.5', 'dc-tier0', False), 'refuse'),
    (('aci-quarantine', 'app-host-01', '192.0.2.1', 'dc-app-hosts', False), 'refuse'),
    (('aci-quarantine', 'gs-bench-ise-01', host, 'dc-app-hosts', False), 'refuse'),
    (('aci-release', 'app-host-01', host, 'dc-app-hosts', False), 'refuse'),
    (('workload-release', 'app-host-01', host, 'dc-app-hosts', True), 'approval'),
    (('host-isolate', 'app-host-01', host, 'dc-app-hosts', True), 'refuse'),
]
for args, want in GUARD:
    got = isolation_guard.decide(*args, iso, cont, segs)['decision']
    print(f"{'guarded' if got == want else 'WRONG'}: {args[0]} {args[1]} in {args[3]} is {want}")
    if got != want:
        failed.append(f'guard {args}')

# The incident block.
import ioc_feed
fr, pub = ioc_feed.load_register(), ioc_feed.public_addresses()
now = datetime.datetime(2099, 1, 1, tzinfo=datetime.timezone.utc)
good = incident_block.build('INC-2099-0001', ['ipv4-addr:203.0.113.7', 'domain-name:Bad.Example'], iso, fr, pub, now)
if 'refuse' in good or len(good['objects']) != 2 or any(o['confidence'] != 100 or o['x_kestrel_source'] != 'incident:INC-2099-0001' or not o['valid_until'].startswith('2099-01-31') for o in good['objects']):
    failed.append('the bundle for two adversary observables')
else:
    feed = {}
    ioc_feed.merge(feed, good, now.date())
    out = ioc_feed.render(feed, fr, pub, 0)
    if '203.0.113.7' not in out['firewall'] or not any(v.startswith('bad.example.') for v in out['dns']):
        failed.append('the bundle reaching the firewall and DNS loads')
    else:
        print('blocked: two adversary observables reach the firewall list and the DNS zone')
for obs in (['ipv4-addr:10.1.2.3'], ['domain-name:portal.kestrel.mil'], ['ipv4-addr:203.0.113.7', 'file:abc'], []):
    if 'refuse' not in incident_block.build('INC-2099-0001', obs, iso, fr, pub, now):
        failed.append(f'an incident block of {obs}')
    else:
        print(f'refused: an incident block of {obs or "nothing"}')
if 'refuse' not in incident_block.build('SEC-1', ['ipv4-addr:203.0.113.7'], iso, fr, pub, now):
    failed.append('a block with no incident key')

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken inputs rejected, {len(GUARD)} guard decisions right, and the incident block refuses KESTREL\'s own names')
