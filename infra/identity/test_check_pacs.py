"""Prove check_pacs.py rejects a broken physical access register, and pacs_roster.py builds
the roster AMP Section 4 describes.

Run from the repository root: python infra/identity/test_check_pacs.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pacs_roster import by_site, roster, to_csv  # noqa: E402
from pacs_reconcile import reconcile  # noqa: E402

ORIG = open(os.path.join(HERE, 'pacs.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'} {name}")
    if not ok:
        failed.append(name)


CASES = {
    'a site with no system': ('  - site: os2\n    name: Operating site 2\n    operator: the PSO\n    delivery: evidence/ID/ID-1/ID-1.10/ID-1.10.1/delivery-pso-pacs.md\n', ''),
    'a system KESTREL runs itself': ("    operator: the parent organization's facility\n", '    operator: KESTREL Platform Team\n'),
    'an operator with no delivery record': ('    delivery: evidence/ID/ID-1/ID-1.10/ID-1.10.1/delivery-alternate-site-pacs.md\n', '    delivery: evidence/ID/ID-1/ID-1.10/ID-1.10.1/delivery-facility.md\n'),
    'an area granted by an unknown bundle': ('bundles: [data-engineer]', 'bundles: [media-clerk]'),
    'an area nothing grants': ('name: Media intake room, bundles: [data-engineer] }', 'name: Media intake room }'),
    'a Tier 0 area a bundle grants': ('name: Tier 0 cage and privileged access workstation room, tiers: [tier0] }', 'name: Tier 0 cage and privileged access workstation room, bundles: [platform-operator], tiers: [tier0] }'),
    'a roster carrying citizenship': ('  fields: [dod_id, display_name, team, areas]', '  fields: [dod_id, display_name, team, areas, citizenship]'),
    'a roster without the anchor': ('  fields: [dod_id, display_name, team, areas]', '  fields: [display_name, team, areas]'),
    'an absence that keeps the areas': ('  absent_means: remove\n', '  absent_means: keep\n'),
    # ID-1.10.2 to ID-1.10.4.
    'a removal slower than the account disable': ('  removal_within_hours: 4\n', '  removal_within_hours: 48\n'),
    'a removal sent by a playbook that does not send it': ('  sent_by: sync-personnel.yml\n', '  sent_by: enroll-person.yml\n'),
    'badge events from a source that does not exist': ('  source: badge-events\n', '  source: badge-feed\n'),
    'badge events without the direction': ('  fields: [time, dod_id, site, area, reader, direction, result]\n', '  fields: [time, dod_id, site, area, reader, result]\n'),
    'a console whose detection does not exist': ('detection: Station sign-in with no badge-in at that site }', 'detection: Station sign-in with no badge }'),
    'a console area the detection does not compare': ('areas: [dc-tier0], detection:', 'areas: [dc-floor], detection:'),
    'an uncorrelated site with no reason': ('  not_correlated:\n    - { site: alternate-site, reason:', '  not_correlated:\n    - { site: alternate-site, why:'),
    'a reconciliation finding kind the script never raises': ('    extra-area: The badge holds', '    stale-area: The badge holds'),
    'a reconciliation finding left open past its limit': ('reconciliations:\n', 'reconciliations:\n  - { id: PR-2001-1, date: 2001-01-02, sites: [os1], findings: [{ dod_id: "1000000009", kind: no-identity, request: KSD-1 }] }\n'),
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

# ID-1.10.4. The reconciliation, on the same accounts as the roster cases.
accts = [
    acct('ana.vale', '1000000001', bundles=['uas-operator']),
    acct('gone.person', '1000000003', bundles=['uas-operator'], enabled=False),
    acct('analyst.one', '1000000005', team='Mission Team 1', bundles=['imagery-analyst']),
    acct('owen.pritchard', '1000000002', team='Platform Team', bundles=['platform-operator']),
]
out = reconcile(accts, {
    'os1': [{'dod_id': '1000000001', 'areas': ['os1-stations'], 'card_status': 'active'},
            {'dod_id': '1000000003', 'areas': ['os1-stations'], 'card_status': 'active'},
            {'dod_id': '1000000009', 'areas': ['os1-launch'], 'card_status': 'active'},
            {'dod_id': '1000000008', 'areas': ['os1-launch'], 'card_status': 'revoked'}],
    'datacenter': [{'dod_id': '1000000002', 'areas': ['dc-floor', 'dc-tier0'], 'card_status': 'active'}],
})
kinds = {(f['site'], f['dod_id']): f['kind'] for f in out['findings']}
expect('a badge no account holds is a no-identity finding', kinds.get(('os1', '1000000009')) == 'no-identity')
expect('a disabled person still badged is not-authorized', kinds.get(('os1', '1000000003')) == 'not-authorized')
expect('a Tier 0 area beyond the roster row is an extra-area finding', kinds.get(('datacenter', '1000000002')) == 'extra-area')
expect('a revoked card is skipped', ('os1', '1000000008') not in kinds)
expect('a roster area missing from a badge is pending, not a finding',
       {'site': 'os1', 'dod_id': '1000000001', 'areas': ['os1-launch']} in out['pending'] and ('os1', '1000000001') not in kinds)

if failed:
    sys.exit(f'{len(failed)} physical access cases failed')
print(f'{len(CASES)} broken registers rejected, and the roster matched AMP Section 4')
