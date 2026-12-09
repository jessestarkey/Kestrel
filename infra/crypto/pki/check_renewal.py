"""Check how KESTREL's certificates renew and reach their services. DA-3.8.

The rules, from KMP Section 4 and the SADD's DA-3.8 activities:
  (1) Every certificate profile has a renewal method. A manual profile says why, and names
      the outcome that watches its expiry.
  (2) Each automatic profile's lead time is at least a tenth of its validity, and covers at
      least three tries at its method's longest wait between tries.
  (3) Every endpoint's profile allows its method, its binding is one its method supports,
      its hosts are in KESTREL's own zones, and a known site probes what it presents.
  (4) Every cert-manager endpoint has a Certificate that matches its profile in lifetime,
      lead time, key, uses, names, and issuer, with a new key at each renewal. Its issuer
      enrolls with the profile's authority and template, and signs in without a stored
      secret. A gateway in the same namespace presents the Certificate's secret.
  (5) Every orchestrator endpoint names a post-job command in the orchestrator's config that
      restarts a systemd unit.
  (6) Every program PKI certificate in the cryptographic inventory is renewed by an
      endpoint here or is named as outside DA-3.8's scope.
  (7) Every edge application live in the current phase, whose backend is in KESTREL's
      zones, has a registered endpoint, or a pending entry that names who watches it.

Run from the repository root: python infra/crypto/pki/check_renewal.py [renewal.yaml [k8s-dir]]
"""
import json, os, re, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PKI = os.path.join(ROOT, 'infra', 'crypto', 'pki')
reg_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKI, 'renewal.yaml')
k8s_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'infra', 'kubernetes', 'certificates')

reg = yaml.safe_load(open(reg_path, encoding='utf-8'))
pki = yaml.safe_load(open(os.path.join(PKI, 'certificate-profiles.yaml'), encoding='utf-8'))
orch = json.load(open(os.path.join(PKI, 'orchestrator-config.json'), encoding='utf-8'))
inventory = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'crypto', 'inventory.yaml'), encoding='utf-8'))['entries']
edge_tf = open(os.path.join(ROOT, 'infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
issues_py = open(os.path.join(ROOT, 'tools', 'github', 'issues.py'), encoding='utf-8').read()
PHASE = int(re.search(r'^CURRENT_PHASE = (\d+)', issues_py, re.M).group(1))

profiles = {p['id']: p for p in pki['profiles']}
cas = {a['id']: a for a in pki['authorities']}
methods = reg.get('methods', {})
errors = []
ZONE = re.compile(r'^[a-z0-9-]+(\.[a-z0-9-]+)*\.kestrel\.mil$')
EKU = {'server_auth': 'server auth', 'client_auth': 'client auth', 'code_signing': 'code signing'}

# (1) and (2)
for pid, p in profiles.items():
    r = reg.get('profiles', {}).get(pid)
    if not r or not r.get('methods'):
        errors.append(f'{pid}: no renewal method')
        continue
    for m in r['methods']:
        if m not in methods:
            errors.append(f'{pid}: unknown method {m}')
            continue
        if m == 'manual':
            if not r.get('reason') or not r.get('monitored_by'):
                errors.append(f'{pid}: a manual profile needs a reason and the outcome that watches its expiry')
            continue
        if methods[m].get('built_in'):
            continue
        lead, valid, retry = p.get('renewal_days', 0), p['validity_days'], methods[m].get('retry_hours')
        if retry is None:
            errors.append(f'{m}: no longest wait between tries')
        elif lead * 24 < 3 * retry:
            errors.append(f'{pid}: a {lead}-day lead time covers fewer than three tries by {m}')
        if lead * 10 < valid:
            errors.append(f'{pid}: a {lead}-day lead time is under a tenth of its {valid}-day validity')

# Kubernetes documents
docs = []
for f in sorted(os.listdir(k8s_dir)):
    if f.endswith('.yaml') and not f.endswith('-values.yaml'):
        docs += [d for d in yaml.safe_load_all(open(os.path.join(k8s_dir, f), encoding='utf-8')) if d]
certs = {(d['metadata'].get('namespace'), d['metadata']['name']): d for d in docs if d['kind'] == 'Certificate'}
issuers = {d['metadata']['name']: d for d in docs if d['kind'] == 'ClusterIssuer'
           and d['apiVersion'].startswith('command-issuer.keyfactor.com/')}
gateways = [d for d in docs if d['kind'] == 'Gateway']
post_jobs = {c['Name']: c for c in orch.get('PostJobCommands', [])}


def hours(days):
    return f'{days * 24}h'


covered, hosts_registered = set(), set()
for e in reg.get('endpoints', []):
    eid, pid, m = e['id'], e.get('profile'), e.get('method')
    # (3)
    if pid not in profiles:
        errors.append(f'{eid}: unknown profile {pid}')
        continue
    if m not in reg['profiles'].get(pid, {}).get('methods', []):
        errors.append(f'{eid}: {pid} does not renew by {m}')
        continue
    if e.get('binding') not in methods[m].get('bindings', []):
        errors.append(f'{eid}: {m} does not bind by {e.get("binding")}')
    if e.get('hosts') and e.get('probe_from') not in reg.get('probe_sites', {}):
        errors.append(f'{eid}: no known site probes what it presents')
    for h in e.get('hosts', []):
        if not ZONE.match(h):
            errors.append(f'{eid}: {h} is not in a KESTREL zone')
        hosts_registered.add(h)
    covered.update(e.get('inventory', []))
    p = profiles[pid]
    # (4)
    if m == 'cert-manager':
        ns, _, name = e.get('certificate', '').partition('/')
        c = certs.get((ns, name))
        if not c:
            errors.append(f'{eid}: no Certificate {e.get("certificate")}')
            continue
        s = c['spec']
        want = {
            'duration': hours(p['validity_days']),
            'renewBefore': hours(p['renewal_days']),
            'privateKey.algorithm': p['key']['algorithm'],
            'privateKey.size': p['key'].get('size'),
            'privateKey.rotationPolicy': 'Always',
            'issuerRef.group': 'command-issuer.keyfactor.com',
            'issuerRef.kind': 'ClusterIssuer',
            'issuerRef.name': p['issuer'],
        }
        for k, v in want.items():
            got = s
            for part in k.split('.'):
                got = (got or {}).get(part)
            if got != v:
                errors.append(f'{eid}: {k} is {got}, the {pid} profile needs {v}')
        uses = set(s.get('usages', [])) - {'digital signature'}
        if uses != {EKU[x] for x in p['eku']}:
            errors.append(f'{eid}: usages {sorted(uses)} do not match the profile\'s {p["eku"]}')
        if sorted(s.get('dnsNames', [])) != sorted(e['hosts']) or any('*' in n for n in s.get('dnsNames', [])):
            errors.append(f'{eid}: dnsNames must be exactly its hosts, with no wildcard')
        iss = issuers.get(p['issuer'])
        ca = cas[p['issuer']]
        if not iss:
            errors.append(f'{eid}: no ClusterIssuer {p["issuer"]}')
        else:
            i = iss['spec']
            if i.get('certificateAuthorityLogicalName') != ca.get('adcs_name') or i.get('certificateAuthorityHostname') != ca.get('host'):
                errors.append(f'{eid}: the issuer does not enroll with {ca.get("adcs_name")} on {ca.get("host")}')
            if i.get('certificateTemplate') != p['template']['name']:
                errors.append(f'{eid}: the issuer uses template {i.get("certificateTemplate")}, not {p["template"]["name"]}')
            if i.get('commandSecretName') or not i.get('scopes'):
                errors.append(f'{eid}: the issuer must sign in by workload identity, with scopes and no stored secret')
        if not any(g['metadata'].get('namespace') == ns and any(
                srv.get('tls', {}).get('credentialName') == s.get('secretName')
                and set(e['hosts']) <= set(srv.get('hosts', [])) for srv in g['spec'].get('servers', []))
                for g in gateways):
            errors.append(f'{eid}: no gateway in {ns} presents {s.get("secretName")} for its hosts')
    # (5)
    if m == 'keyfactor-renewal-handler':
        cmd = post_jobs.get(e.get('post_job'), {}).get('Command', '')
        if not re.match(r'^systemctl (restart|reload) \S+$', cmd):
            errors.append(f'{eid}: post-job command {e.get("post_job")!r} does not restart a systemd unit')
        if (e.get('store') or {}).get('type') != 'RFPEM':
            errors.append(f'{eid}: an orchestrator endpoint needs its RFPEM store')

# (6)
outside = reg.get('outside_scope', {})
for x in inventory:
    if x.get('certificate') == 'program PKI' and x['id'] not in covered and x['id'] not in outside:
        errors.append(f'{x["id"]}: a program PKI certificate with no renewal endpoint')

# (7)
pending = {p['host']: p for p in reg.get('pending', [])}
for name, host, backend, phase in re.findall(r'^\s*([a-z0-9-]+)\s*=\s*\{\s*host\s*=\s*"([^"]+)",\s*backend\s*=\s*"([^"]+)".*?phase\s*=\s*(\d+)', edge_tf, re.M):
    if int(phase) > PHASE or not ZONE.match(backend) or backend in hosts_registered:
        continue
    pe = pending.get(backend)
    if not pe or not pe.get('reason') or not pe.get('monitored_by'):
        errors.append(f'{name}: the edge backend {backend} is live in phase {phase} but has no renewal endpoint')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
auto = sum(1 for r in reg['profiles'].values() if 'manual' not in r['methods'])
print(f'Renewal: {len(profiles)} profiles, {auto} renewing on their own; {len(reg["endpoints"])} endpoints, '
      f'each bound to its service; {len(pending)} pending; every program PKI certificate covered')
