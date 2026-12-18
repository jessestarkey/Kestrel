"""Prove check_pacs.py rejects a broken physical access register, and pacs_roster.py builds
the roster AMP Section 4 describes.

Run from the repository root: python infra/identity/test_check_pacs.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pacs_roster import by_site, roster, to_csv  # noqa: E402

ORIG = open(os.path.join(HERE, 'pacs.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'} {name}")
    if not ok:
        failed.append(name)


CASES = {
    'a site with no system': ('  - site: os2\n    name: Operating site 2\n    operator: the PSO\n    delivery: evidence/ID-1.10.1/delivery-pso-pacs.md\n', ''),
    'a system KESTREL runs itself': ("    operator: the parent organization's facility\n", '    operator: KESTREL Platform Team\n'),
    'an operator with no delivery record': ('    delivery: evidence/ID-1.10.1/delivery-alternate-site-pacs.md\n', '    delivery: evidence/ID-1.10.1/delivery-facility.md\n'),
    'an area granted by an unknown bundle': ('bundles: [data-engineer]', 'bundles: [media-clerk]'),
    'an area nothing grants': ('name: Media intake room, bundles: [data-engineer] }', 'name: Media intake room }'),
    'a Tier 0 area a bundle grants': ('name: Tier 0 cage and privileged access workstation room, tiers: [tier0] }', 'name: Tier 0 cage and privileged access workstation room, bundles: [platform-operator], tiers: [tier0] }'),
    'a roster carrying citizenship': ('  fields: [dod_id, display_name, team, areas]', '  fields: [dod_id, display_name, team, areas, citizenship]'),
    'a roster without the anchor': ('  fields: [dod_id, display_name, team, areas]', '  fields: [display_name, team, areas]'),
    'an absence that keeps the areas': ('  absent_means: remove\n', '  absent_means: keep\n'),
}
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'pacs.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_pacs.py'), path], capture_output=True, text=True)
        expect(f'the check rejects {name}', r.returncode != 0)


def acct(sam, dod_id, **kw):
    a = {'sam': sam, 'dod_id': dod_id, 'display_name': f'CTR {sam}', 'team': 'Fleet Operations', 'enabled': True,
         'dn': f'CN={sam},OU=Fleet Operations,OU=Teams,DC=kestrel,DC=mil', 'bundles': [], 'privileged_tiers': []}
    a.update(kw)
    return a


rows = roster([
    acct('ana.vale', '1000000001', bundles=['uas-operator']),
    acct('owen.pritchard', '1000000002', team='Platform Team', bundles=['platform-operator']),
    acct('t0-owen.pritchard', '1000000002', team='Platform Team', privileged_tiers=['tier0']),
    acct('gone.person', '1000000003', bundles=['uas-operator'], enabled=False),
    acct('held.person', '1000000004', bundles=['uas-operator'], dn='CN=held,OU=Disabled,DC=kestrel,DC=mil'),
    acct('analyst.one', '1000000005', team='Mission Team 1', bundles=['imagery-analyst']),
])
people = {r['dod_id']: r for r in rows}
expect('an operator reaches both operating sites', people['1000000001']['areas'] == {'os1-stations', 'os1-launch', 'os2-stations', 'os2-launch'})
expect("a Tier 0 account adds the Tier 0 cage to its owner's badge", {'dc-floor', 'dc-tier0', 'alt-cage'} <= people['1000000002']['areas'])
expect("the person's own account names them, not the tier account", people['1000000002']['display_name'] == 'CTR owen.pritchard')
expect('a disabled account and a Disabled OU account give no badge', '1000000003' not in people and '1000000004' not in people)
expect('a role that grants no area gives no row', '1000000005' not in people)
sites = by_site(rows)
expect('each site roster holds only its own areas', [r['areas'] for r in sites['alternate-site']] == ['alt-cage'])
expect('the data center roster leaves out operators', [r['dod_id'] for r in sites['datacenter']] == ['1000000002'])
expect('a roster file carries only the allowed fields', to_csv(sites['os1']).splitlines()[0] == 'dod_id,display_name,team,areas')

if failed:
    sys.exit(f'{len(failed)} physical access cases failed')
print(f'{len(CASES)} broken registers rejected, and the roster matched AMP Section 4')
