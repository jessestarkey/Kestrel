"""Checks the secrets register against the vaults, grants, manifests, and rotator. ID-3.6.

  (1) Every secret has a known class and rotation method that fit each other, and a
      cadence within the AMP's limits for its class and environment.
  (2) Each spoke's vault holds exactly the secrets the register places in it.
  (3) Every workload grant on a secret names a registered secret in that vault.
  (4) Every secret a SecretProviderClass mounts is registered in the vault it names.
  (5) No Kubernetes manifest carries a Secret with its value written in.
  (6) Every rotated secret belongs to a database pair, the rotator may write those
      secrets and no others, and may restart only each pair's workload.
  (7) Every Tier 0 root's state passphrase is in the CyberArk safe, every pipeline root's
      is in Platform Prod's vault, and the safe exists.
  (8) The rotator's ConfigMap is current.

A root argument points the check at a copy of the repository, for the tests.
"""

import glob
import os
import re
import sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
INFRA = os.path.join(ROOT, 'infra')
sys.path.insert(0, os.path.join(INFRA, 'identity'))
import build_rotation  # noqa: E402


def read(*p):
    return open(os.path.join(INFRA, *p), encoding='utf-8').read().replace('\r\n', '\n')


reg = yaml.safe_load(read('identity', 'secrets.yaml'))
errors = []
FITS = {'rotator': {'generated'}, 'pipeline': {'generated'}, 'owner': {'issued', 'certificate'}, 'renewal': {'certificate'}}
secrets = reg['secrets']
names = [s['name'] for s in secrets]
for n in {n for n in names if names.count(n) > 1}:
    errors.append(f'{n}: registered twice')

# (1) Class, method, and cadence.
renewal = read('crypto', 'pki', 'renewal.yaml')
for s in secrets + reg['cyberark']['secrets']:
    if s.get('rotation') not in FITS or s.get('class') not in FITS[s['rotation']]:
        errors.append(f"{s['name']}: a {s.get('class')} secret cannot be rotated by {s.get('rotation')}")
        continue
    limit = 365 if s['class'] != 'certificate' else 3650
    if s['rotation'] == 'rotator':
        limit = reg['defaults']['devtest_rotator_days' if s.get('vault', '').endswith('-devtest') else 'production_rotator_days']
    if not isinstance(s.get('cadence_days'), int) or not 0 < s['cadence_days'] <= limit:
        errors.append(f"{s['name']}: its cadence must be at most {limit} days, not {s.get('cadence_days')}")
    if s['rotation'] == 'renewal' and not re.search(rf"\b{re.escape(s['name'])}\b", renewal):
        errors.append(f"{s['name']}: renewed under DA-3.8, but the renewal register does not list it")
    if not s.get('owner'):
        errors.append(f"{s['name']}: needs an owner")
    if s['class'] != 'generated' and not s.get('issuer'):
        errors.append(f"{s['name']}: an issued secret or certificate needs its issuer")

# (2) Each vault against the register.
held = {}
for path in glob.glob(os.path.join(INFRA, 'landing-zone', 'spokes', '*.tfvars')):
    text = open(path, encoding='utf-8').read().replace('\r\n', '\n')
    if 'held_secrets = {' in text:
        block = text.split('held_secrets = {', 1)[1].split('\n}', 1)[0]
        held[os.path.basename(path)[:-len('.tfvars')]] = set(re.findall(r'^\s+([a-z0-9-]+)\s+=', block, re.M))
placed = {}
for s in secrets:
    placed.setdefault(s['vault'], set()).add(s['name'])
for v in sorted(set(held) | set(placed)):
    for n in sorted(held.get(v, set()) - placed.get(v, set())):
        errors.append(f'{v}: its vault holds {n}, which the register does not list')
    for n in sorted(placed.get(v, set()) - held.get(v, set())):
        errors.append(f'{v}: the register places {n} in its vault, which does not hold it')

# (3) Workload grants.
work = yaml.safe_load(read('identity', 'workloads.yaml'))
officer = set()
for w in work['identities']:
    for g in w.get('vault_grants', []):
        if g['kind'] != 'secret':
            continue
        if g['name'] not in placed.get(g['spoke'], set()):
            errors.append(f"{w['name']}: is granted {g['name']} in {g['spoke']}'s vault, which the register does not place there")
        if g['role'] == 'Key Vault Secrets Officer':
            officer.add((w['name'], g['name']))

# (4) and (5) Manifests.
paths = glob.glob(os.path.join(INFRA, 'kubernetes', '**', '*.yaml'), recursive=True) + glob.glob(os.path.join(INFRA, 'pipeline', 'manifests', '*.yaml'))
for path in paths:
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    for d in yaml.safe_load_all(open(path, encoding='utf-8')):
        if not isinstance(d, dict) or 'kind' not in d:
            continue
        if d['kind'] == 'Secret' and (d.get('data') or d.get('stringData')):
            errors.append(f"{rel}: Secret {d['metadata'].get('name')} carries its value in the manifest")
        if d['kind'] == 'SecretProviderClass':
            p = d['spec'].get('parameters', {})
            vault = p.get('keyvaultName', '').replace('kv-kestrel-', '', 1)
            for o in yaml.safe_load(p.get('objects', '') or '{}').get('array', []):
                o = yaml.safe_load(o)
                if o.get('objectType') == 'secret' and o['objectName'] not in placed.get(vault, set()):
                    errors.append(f"{rel}: mounts {o['objectName']} from {p.get('keyvaultName')}, which the register does not place there")

# (6) The rotator.
rotated = {s['name'] for s in secrets if s['rotation'] == 'rotator'}
paired = set()
for name, p in reg['database_pairs'].items():
    for k in ('username_secret', 'password_secret'):
        s = next((x for x in secrets if x['name'] == p[k]), None)
        if not s or s['rotation'] != 'rotator' or s.get('pair') != name:
            errors.append(f"pair {name}: {p[k]} must be a rotator secret marked with this pair")
        paired.add(p[k])
    if len(p.get('roles', [])) != 2 or p['roles'][0] == p['roles'][1]:
        errors.append(f'pair {name}: needs two different database roles')
for n in sorted(rotated - paired):
    errors.append(f'{n}: rotated by the rotator, but no database pair holds it')
if {n for _, n in officer} != rotated or {w for w, _ in officer} - {'secret-rotator'}:
    errors.append(f'only secret-rotator may write secrets, and exactly the rotated ones, not {sorted(officer)}')
rotator = [d for d in yaml.safe_load_all(open(os.path.join(INFRA, 'kubernetes', 'secret-rotation', 'rotator.yaml'), encoding='utf-8')) if d]
roles = {(d['metadata']['namespace'], r['resources'][0], n) for d in rotator if d['kind'] == 'Role' for r in d['rules'] for n in r.get('resourceNames', [])}
wanted = {(p['restart']['namespace'], p['restart']['kind'] + 's', p['restart']['name']) for p in reg['database_pairs'].values()}
if roles != wanted:
    errors.append(f'the rotator may restart exactly {sorted(wanted)}, not {sorted(roles)}')
for d in rotator:
    if d['kind'] == 'Role' and any(set(r['verbs']) - {'get', 'patch'} or not r.get('resourceNames') for r in d['rules']):
        errors.append(f"rotator.yaml: Role in {d['metadata']['namespace']} may only get and patch named workloads")

# (7) State passphrases.
deploy = yaml.safe_load(read('landing-zone', 'deploy.yaml'))
safe_names = {s['name'] for s in reg['cyberark']['secrets']}
for r in deploy['roots']:
    want = 'tofu-state-' + r['path'].rsplit('/', 1)[1]
    if r['applied_by'] == 'paw' and want not in safe_names:
        errors.append(f"{r['path']}: a Tier 0 root whose passphrase {want} is not in the CyberArk safe")
    if r['applied_by'] == 'pipeline' and want not in placed.get('plat-prod', set()):
        errors.append(f"{r['path']}: a pipeline root whose passphrase {want} is not in Platform Prod's vault")
priv = yaml.safe_load(read('identity', 'privileged.yaml'))
if reg['cyberark']['safe'] not in {s['name'] for s in priv['cyberark']['safes']}:
    errors.append(f"the CyberArk safe {reg['cyberark']['safe']} does not exist in privileged.yaml")

# (8) The rendered ConfigMap.
want = build_rotation.render(reg, read('identity', 'rotate_secrets.py'))
if read('kubernetes', 'secret-rotation', 'config.yaml') != want:
    errors.append('infra/kubernetes/secret-rotation/config.yaml is stale: run infra/identity/build_rotation.py')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(secrets)} vaulted secrets and {len(safe_names)} Tier 0 passphrases registered, "
      f"{len(rotated)} rotated daily in {len(reg['database_pairs'])} database pairs, every grant and mount registered")
