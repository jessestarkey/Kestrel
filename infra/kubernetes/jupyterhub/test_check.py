"""Prove the workspace check passes the register and rejects each broken copy, and test reclaim.

Each broken copy changes one thing in a deep copy of the real register, with its dates
filled in, and must fail for its own reason. Reclaim runs on fixed dates, so nothing
depends on the real date or the demo clock.
Run from the repository root: python infra/kubernetes/jupyterhub/test_check.py
"""
import copy, datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402

REAL = yaml.safe_load(open(os.path.join(HERE, 'workspaces.yaml'), encoding='utf-8'))


def dated():
    reg = copy.deepcopy(REAL)
    for w in reg['workspaces']:
        w['opened'] = '2028-08-05'
        for g in w['grants']:
            g['attested'] = '2028-08-05'
    return reg


def broken(change):
    reg = dated()
    change(reg)
    return reg


def ws(reg, user):
    return next(w for w in reg['workspaces'] if w['user'] == user)


CASES = {
    'another namespace': (lambda r: r['hub'].update(namespace='mt1-portal'), 'flow map'),
    'an image by tag only': (lambda r: r['hub']['images'].update(notebook='artifactory.kestrel.mil/platform/ml-notebook:latest'), 'image notebook'),
    'an image from Docker Hub': (lambda r: r['hub']['images'].update(hub='docker.io/jupyterhub/k8s-hub:4.2.0@sha256:' + 'a' * 64), 'image hub'),
    'no idle culling': (lambda r: r['workspace'].update(idle_cull_seconds=0), 'culled'),
    'servers that never stop': (lambda r: r['workspace'].update(max_server_seconds=0), 'stop within a day'),
    'no memory limit': (lambda r: r['workspace'].update(memory_limit_gi=None), 'limits'),
    'a year-long line of work': (lambda r: r['workspace'].update(max_days=365), 'at most 120'),
    'downloads left on': (lambda r: r['workspace'].update(disabled_plugins=[]), 'turned off'),
    'GPU profiles before the quota': (lambda r: r['workspace'].update(gpu=True), 'gpu-quota'),
    'a line of work past its limit': (lambda r: ws(r, 'ana.ruiz').update(ends='2029-06-30'), 'more than'),
    'a workspace with no grant': (lambda r: ws(r, 'ana.ruiz').update(grants=[]), 'no grant'),
    'a grant on an unknown dataset': (lambda r: ws(r, 'ana.ruiz')['grants'][0].update(dataset='sigint-raw'), 'not a known dataset'),
    'a raw grant with no need': (lambda r: ws(r, 'sam.whitaker')['grants'][1].pop('need'), 'recorded need'),
    'a grant approved by the researcher': (lambda r: ws(r, 'ana.ruiz')['grants'][0].update(approved_by='Ana Ruiz'), 'ML Team lead'),
    'a working copy with no source': (lambda r: r['datasets'][0].pop('source'), 'raw source'),
    'a grant attested after the next attestation': (lambda r: ws(r, 'ana.ruiz')['grants'][0].update(attested='2029-01-15'), 'attested after'),
    'an attestation due before September': (lambda r: r['attestation'].update(next_due='2028-08-15'), 'each quarter'),
    'two lines of work for one user': (lambda r: r['workspaces'].append(copy.deepcopy(ws(r, 'ana.ruiz'))), 'two open lines'),
}

failed = []
found = check.check(dated(), rendered=False)
print(f"{'passed' if not found else 'FAILED'}: the register with its dates filled {found if found else ''}")
failed += ['the register'] if found else []
found = check.check(copy.deepcopy(REAL), rendered=False)
print(f"{'passed' if not found else 'FAILED'}: the register with dates pending")
failed += ['pending dates'] if found else []
for label, (change, expect) in CASES.items():
    found = check.check(broken(change), rendered=False)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}")
    failed += [] if ok else [label]

# Workspace identities, against copies of the workload register.
WL = yaml.safe_load(open(os.path.join(HERE, '..', '..', 'identity', 'workloads.yaml'), encoding='utf-8'))['identities']
for label, wl, expect in (
        ('a workspace with no identity', [i for i in WL if i['name'] != 'ws-ana-ruiz'], 'own workload identity'),
        ('a workspace identity on another cluster', [dict(i, cluster='test') if i['name'] == 'ws-ana-ruiz' else i for i in WL], 'own workload identity'),
        ('an identity left after its workspace', WL + [dict(next(i for i in WL if i['name'] == 'ws-ana-ruiz'), name='ws-old-user', service_account='ws-old-user')], 'that is gone')):
    found = check.check(dated(), rendered=False, workloads=wl)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}")
    failed += [] if ok else [label]

# Reclaim on fixed dates.
reg = dated()
for date, want in (('2028-11-01', 0), ('2028-11-16', 1), ('2029-01-02', 3)):
    out = check.reclaim(reg, dt.date.fromisoformat(date))
    ok = len(out) == want
    print(f"{'ok' if ok else 'WRONG'}: reclaim on {date} lists {len(out)}, expected {want}")
    failed += [] if ok else [f'reclaim {date}']
ws(reg, 'sam.whitaker')['ends'] = '2029-03-01'
out = check.reclaim(reg, dt.date.fromisoformat('2029-01-02'))
ok = sum('not re-attested' in o for o in out) == 2 and all('sam.whitaker' in o for o in out if 'not re-attested' in o)
print(f"{'ok' if ok else 'WRONG'}: an open line of work loses the grants the lapsed attestation did not renew")
failed += [] if ok else ['lapsed attestation']
ws(reg, 'sam.whitaker')['grants'][0]['attested'] = '2028-12-20'
out = check.reclaim(reg, dt.date.fromisoformat('2029-01-02'))
ok = sum('not re-attested' in o for o in out) == 1
print(f"{'ok' if ok else 'WRONG'}: a grant re-attested in the quarter is kept")
failed += [] if ok else ['re-attested grant']

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 10} cases behaved as expected')
