"""Audit the secrets present in a deployed environment against what the vault issued.
AP-5.8.1, under ASP Section 6.

The runtime audit job runs this daily on each production cluster's export from
infra/pipeline/scripts/runtime_export.py. Source gates (Secret Scanning, AP-2.4) see only
the repository, so this reads the surfaces deployment adds: pod and job definitions,
the Kubernetes Secrets workloads mount, and the layers of every running image. It
reconciles them with the spoke's Key Vault and with the secrets register
(infra/identity/secrets.yaml), and correlates each vault secret with its last read.

Finding classes, each closed under ASP Section 6 by a disposition record (AP-5.8.2):
  literal-env         a container sets a secret-named variable to a written-in value
  unvaulted-secret    a pod mounts a Kubernetes Secret no SecretProviderClass syncs from
                      the vault and no cert-manager Certificate in the repository issues
  image-layer         Trivy finds a secret in a running image's layers
  unissued            the vault holds a secret the register does not record
  unmounted-object    a SecretProviderClass mounts an object the vault does not hold
  idle                nothing has read a vault secret since its last rotation, and the
                      rotation is older than the grace period

  python runtime_secrets.py EXPORT_DIR --findings f.json [--trivy DIR] [--as-of DATE] [--grace-days 30]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
SECRET_NAME = re.compile(r'(PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|CONN(ECTION)?_?STRING|CREDENTIAL)', re.I)


def load(p):
    return json.load(open(p, encoding='utf-8'))


def issued_certificates(root=INFRA):
    """(namespace, secret) pairs a cert-manager Certificate in the repository issues."""
    out = set()
    for f in glob.glob(os.path.join(root, 'kubernetes', 'certificates', '*.yaml')):
        for d in yaml.safe_load_all(open(f, encoding='utf-8')):
            if d and d.get('kind') == 'Certificate':
                out.add((d['metadata'].get('namespace'), d['spec']['secretName']))
    return out


def synced(spcs):
    """(namespace, secret) pairs a SecretProviderClass syncs from the vault, and the objects each mounts."""
    pairs, objects = set(), []
    for s in spcs:
        ns = s['metadata']['namespace']
        for so in s['spec'].get('secretObjects') or []:
            pairs.add((ns, so['secretName']))
        params = s['spec'].get('parameters') or {}
        objs = params.get('objects')
        objs = yaml.safe_load(objs) if isinstance(objs, str) else objs
        for o in (objs or {}).get('array', []) if isinstance(objs, dict) else []:
            o = yaml.safe_load(o) if isinstance(o, str) else o
            objects.append((ns, s['metadata']['name'], params.get('keyvaultName'), o['objectName']))
    return pairs, objects


def audit(exp, register, certs, trivy, today, grace):
    spoke = exp['pods']['spoke']
    pods, spcs, vault, reads = (exp[k]['items'] for k in ('pods', 'spcs', 'vault', 'reads'))
    pairs, objects = synced(spcs)
    found = []

    def add(cls, where, detail):
        found.append({'class': cls, 'spoke': spoke, 'where': where, 'detail': detail})

    for p in pods:
        ns, name = p['metadata']['namespace'], p['metadata']['name']
        spec = p.get('spec') or {}
        refs = set()
        for c in (spec.get('initContainers') or []) + (spec.get('containers') or []):
            for e in c.get('env') or []:
                if 'value' in e and e['value'] and SECRET_NAME.search(e['name']):
                    add('literal-env', f'{ns}/{name}/{c["name"]}', f"{e['name']} is written into the pod definition")
                ref = (e.get('valueFrom') or {}).get('secretKeyRef')
                if ref:
                    refs.add(ref['name'])
            for ef in c.get('envFrom') or []:
                if ef.get('secretRef'):
                    refs.add(ef['secretRef']['name'])
        for v in spec.get('volumes') or []:
            if v.get('secret'):
                refs.add(v['secret']['secretName'])
        for r in sorted(refs):
            if (ns, r) not in pairs and (ns, r) not in certs:
                add('unvaulted-secret', f'{ns}/{name}', f'mounts the Kubernetes Secret {r}, which nothing syncs from the vault')
    for path in sorted(trivy):
        rep = load(path)
        for res in rep.get('Results') or []:
            for s in res.get('Secrets') or []:
                add('image-layer', rep.get('ArtifactName', os.path.basename(path)), f"{s.get('RuleID')} in {res.get('Target')}")
    in_vault = {s['name']: s for s in vault}
    mine = {s['name'] for s in register['secrets'] if s['vault'] == spoke}
    for n in sorted(set(in_vault) - mine):
        add('unissued', f'kv-kestrel-{spoke}/{n}', 'the vault holds a secret the register does not record')
    for ns, spc, kv, obj in objects:
        if kv == f'kv-kestrel-{spoke}' and obj not in in_vault:
            add('unmounted-object', f'{ns}/{spc}', f'mounts {obj}, which {kv} does not hold')
    last = {r['object']: r['last_read'] for r in reads}
    for n, s in sorted(in_vault.items()):
        upd = s['attributes'].get('updated')
        if not upd or (s.get('managed')):
            continue
        rotated = dt.datetime.fromtimestamp(upd, dt.timezone.utc) if isinstance(upd, (int, float)) else dt.datetime.fromisoformat(str(upd))
        read = last.get(n)
        read = dt.datetime.fromisoformat(read.replace('Z', '+00:00')) if read else None
        if (today - rotated.date()).days > grace and (read is None or read < rotated):
            add('idle', f'kv-kestrel-{spoke}/{n}', f'not read since its rotation on {rotated.date()}')
    return found


def main(argv):
    if not argv:
        sys.exit(__doc__)
    d = argv[0]
    o = dict(zip(argv[1::2], argv[2::2]))
    exp = {k: load(os.path.join(d, f'{k}.json')) for k in ('pods', 'spcs', 'vault', 'reads')}
    register = yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))
    trivy = glob.glob(os.path.join(o['--trivy'], '*.json')) if o.get('--trivy') else []
    today = dt.date.fromisoformat(o.get('--as-of', str(dt.date.today())))
    found = audit(exp, register, issued_certificates(), trivy, today, int(o.get('--grace-days', 30)))
    json.dump(found, open(o['--findings'], 'w', encoding='utf-8'), indent=1)
    for f in found:
        print(f"{f['class']}: {f['where']}: {f['detail']}")
    print(f"{exp['pods']['spoke']}: {len(found)} runtime secret findings")
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
