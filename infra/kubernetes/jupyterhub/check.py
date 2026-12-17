"""Check the experimentation workspaces against their rules. AI-3.1.1 and AI-3.1.2.

The rules:
  (1) The hub runs in the namespace the flow map gives the experimentation workspaces,
      reached only through the gateway, and every image comes from Artifactory by digest.
  (2) Each server is culled when idle within the hour and stopped at a set age, runs with
      CPU and memory limits, a read-only root, no privilege, and no capability, and the
      download plugins are off.
  (3) GPU profiles stay off while provider item gpu-quota is open, and the namespace is
      the one the accelerator admission rule allows.
  (4) Every line of work ends within max_days of opening, and every grant names a known
      dataset. A raw store is granted only with a recorded need and the ML Team lead's
      approval, and a working copy names the raw snapshot it came from.
  (5) Every grant was attested on or before the next quarterly attestation, which falls
      after 2028-08-31.
  (6) The rendered values, service accounts, and page configuration match the register.
  (7) Every workspace has its own identity in the workload register, on this cluster and
      namespace, and no identity is registered for a workspace that is gone.

reclaim(reg, date) lists what the hub's administrator removes on a given date: each
workspace whose line of work has ended, and each grant the last attestation has lapsed.

Run from the repository root: python infra/kubernetes/jupyterhub/check.py [workspaces.yaml]
List what to remove on a date: python infra/kubernetes/jupyterhub/check.py --reclaim DATE
"""
import datetime as dt, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
sys.path.insert(0, HERE)
import render  # noqa: E402

PENDING = 'DATE-PENDING'
DIGEST = re.compile(r'^artifactory\.kestrel\.mil/[\w./-]+:[\w.-]+@sha256:[0-9a-f]{64}$')


def day(v):
    return None if str(v) == PENDING else dt.date.fromisoformat(str(v))


def reclaim(reg, date):
    out = []
    due = day(reg['attestation']['next_due'])
    for w in reg['workspaces']:
        if day(w['ends']) < date:
            out.append(f"{w['user']}: line of work ended {w['ends']}, so delete the server and its home volume")
            continue
        if due and due < date:
            for g in w['grants']:
                a = day(g['attested'])
                if a is None or a <= due - dt.timedelta(days=92):
                    out.append(f"{w['user']}: grant on {g['dataset']} was not re-attested by {due}, so remove it")
    return out


def check(reg, flows=None, constraint=None, providers=None, rendered=None, workloads=None):
    errors = []
    if workloads is None:
        workloads = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'workloads.yaml'), encoding='utf-8'))['identities']
    if flows is None:
        flows = yaml.safe_load(open(os.path.join(INFRA, 'network', 'flows.yaml'), encoding='utf-8'))
    if constraint is None:
        constraint = yaml.safe_load(open(os.path.join(INFRA, 'kubernetes', 'admission', 'policies', 'constraints', 'accelerator-scope.yaml'), encoding='utf-8'))
    if providers is None:
        providers = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'inherited', 'providers.yaml'), encoding='utf-8'))
    hub, w = reg['hub'], reg['workspace']

    # (1) Namespace, reach, and images.
    apps = {}
    for spoke in (flows.get('spokes') or {}).values():
        for app in spoke.get('apps', []) or []:
            apps[app['name']] = app
    app = apps.get(hub['namespace'])
    if not app:
        errors.append(f"{hub['namespace']}: not an application namespace in the flow map")
    elif app.get('ingress') != ['gateway']:
        errors.append(f"{hub['namespace']}: must be reached only through the gateway")
    for name, ref in hub['images'].items():
        if not DIGEST.match(str(ref)):
            errors.append(f'image {name}: must come from Artifactory, pinned by tag and digest')

    # (2) Server limits.
    if not 0 < w.get('idle_cull_seconds', 0) <= 3600:
        errors.append('servers must be culled within an hour of going idle')
    if not 0 < w.get('max_server_seconds', 0) <= 86400:
        errors.append('servers must stop within a day, idle or not')
    if not (w.get('cpu_limit') and w.get('memory_limit_gi') and w.get('home_gi')):
        errors.append('servers need CPU, memory, and home volume limits')
    if not 0 < w.get('max_days', 0) <= 120:
        errors.append('a line of work may last at most 120 days')
    for p in ('@jupyterlab/docmanager-extension:download', '@jupyterlab/filebrowser-extension:download'):
        if p not in w.get('disabled_plugins', []):
            errors.append(f'{p}: must be turned off')
    vals = render.values(reg)
    sc = vals['singleuser']['containerSecurityContext']
    if not (sc['readOnlyRootFilesystem'] and not sc['allowPrivilegeEscalation'] and sc['capabilities']['drop'] == ['ALL']):
        errors.append('notebook servers need a read-only root, no privilege escalation, and no capabilities')

    # (3) Accelerators.
    gpu = next((p for p in providers.get('open_items', []) if isinstance(p, dict) and p.get('id') == 'gpu-quota'), None)
    if w.get('gpu') and (gpu is None or gpu.get('status') != 'confirmed'):
        errors.append('GPU profiles wait on provider item gpu-quota, which is not confirmed')
    if hub['namespace'] not in constraint['spec']['parameters']['namespaces']:
        errors.append(f"{hub['namespace']}: the accelerator admission rule does not allow it")

    # (4) Lines of work and grants.
    data = {d['id']: d for d in reg['datasets']}
    for d in reg['datasets']:
        if d['kind'] == 'working-copy' and (data.get(d.get('source'), {}).get('kind') != 'raw' or not d.get('reduction')):
            errors.append(f"{d['id']}: a working copy must name its raw source and how it was reduced")
        if d['kind'] not in ('working-copy', 'raw'):
            errors.append(f"{d['id']}: kind must be working-copy or raw")
    due = day(reg['attestation']['next_due'])
    users = set()
    for x in reg['workspaces']:
        if x['user'] in users:
            errors.append(f"{x['user']}: has two open lines of work")
        users.add(x['user'])
        opened, ends = day(x['opened']), day(x['ends'])
        if opened and (ends - opened).days > w['max_days']:
            errors.append(f"{x['user']}: line of work runs {(ends - opened).days} days, more than {w['max_days']}")
        if not x['grants']:
            errors.append(f"{x['user']}: a workspace with no grant has no line of work")
        for g in x['grants']:
            d = data.get(g['dataset'])
            if not d:
                errors.append(f"{x['user']}: grant on {g['dataset']}, which is not a known dataset")
                continue
            if d['kind'] == 'raw' and (not g.get('need') or g.get('approved_by') != 'ML Team lead'):
                errors.append(f"{x['user']}: a raw store grant needs a recorded need and the ML Team lead's approval")
            if g.get('approved_by') != 'ML Team lead':
                errors.append(f"{x['user']}: grant on {g['dataset']} must be approved by the ML Team lead")
            a = day(g['attested'])
            # (5) Attestation.
            if a and due and a > due:
                errors.append(f"{x['user']}: grant on {g['dataset']} attested after the next attestation date")
    if reg['attestation'].get('cadence') != 'Periodic (Quarterly)' or not due or due <= dt.date(2028, 8, 31):
        errors.append('grants are re-attested each quarter, with the next attestation after 2028-08-31')

    # (6) Rendered files.
    if rendered is None:
        for path, text in render.render(reg).items():
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
                errors.append(f'{os.path.basename(path)}: out of date, run python infra/kubernetes/jupyterhub/render.py')

    # (7) Workspace identities.
    want = {'ws-' + x['user'].replace('.', '-') for x in reg['workspaces']}
    have = {i['name']: i for i in workloads if i.get('namespace') == hub['namespace']}
    for name in sorted(want):
        i = have.get(name)
        if not i or i.get('mechanism') != 'aks-workload-identity' or i.get('service_account') != name or (i.get('spoke'), i.get('cluster')) != ('ml-devtest', hub['cluster'].rsplit('-', 1)[-1]):
            errors.append(f'{name}: each workspace needs its own workload identity in ml-devtest\'s {hub["cluster"]} cluster')
    for name in sorted(set(have) - want):
        errors.append(f'{name}: an identity registered for a workspace that is gone')
    return errors


if __name__ == '__main__':
    if sys.argv[1:2] == ['--reclaim']:
        reg = yaml.safe_load(open(os.path.join(HERE, 'workspaces.yaml'), encoding='utf-8'))
        for line in reclaim(reg, dt.date.fromisoformat(sys.argv[2])):
            print(line)
        sys.exit(0)
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'workspaces.yaml')
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    found = check(reg)
    if found:
        print('\n'.join(found))
        sys.exit(1)
    grants = sum(len(x['grants']) for x in reg['workspaces'])
    print(f"{len(reg['workspaces'])} experimentation workspaces with {grants} grants, each server culled within the hour, "
          f"and the next attestation due {reg['attestation']['next_due']}")
