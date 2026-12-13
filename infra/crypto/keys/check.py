"""Check KESTREL's customer-managed key register. DA-3.5.1 to DA-3.5.3.

The rules, from KMP Sections 2 and 3:
  (1) Every key is generated in the nShield HSMs as an RSA-HSM key of at least 3072
      bits, rotates within a year, and gives 30 days' notice before it expires.
  (2) Every spoke with AKS clusters has an etcd key and a disk key, named as the AKS
      module expects and covering exactly the clusters its values file builds.
  (3) Every managed service holding data at rest has a key in its own spoke, or an
      exemption that says why it needs none. ML Dev/Test's data always has a key. The
      recovery key network sits in Platform Prod's subscription, so a service there
      takes a Platform Prod key, read from Platform Prod's recovery vault.
  (4) Every spoke with keys builds a recovery vault in US Gov Arizona, and the key
      import rule reaches the spoke and the recovery key network.
  (5) No command link key appears, since row 13 keys never leave the HSMs.

Run from the repository root: python infra/crypto/keys/check.py [path-to-register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
services = yaml.safe_load(open(os.path.join(INFRA, 'network', 'service-integration.yaml'), encoding='utf-8'))['services']
rb = yaml.safe_load(open(os.path.join(INFRA, 'network', 'rulebase.yaml'), encoding='utf-8'))
aks = open(os.path.join(INFRA, 'landing-zone', 'modules', 'aks', 'variables.tf'), encoding='utf-8').read()
spoke_root = open(os.path.join(INFRA, 'landing-zone', 'spoke', 'main.tf'), encoding='utf-8').read()
errors = []

d = reg['defaults']
if d['type'] != 'RSA-HSM' or d['size'] < 3072:
    errors.append('keys must be RSA-HSM of at least 3072 bits, under CNSA')
if d['rotate_days'] > 365 or d['notify_days'] < 30:
    errors.append('keys rotate within a year and give at least 30 days of notice (KMP, Section 3)')
if d['source'] != 'nshield':
    errors.append('customer-managed keys come only from the nShield HSMs (KMP, Section 3)')

keys = reg['keys']
seen = set()
for k in keys:
    ident = (k['spoke'], k['name'])
    if ident in seen:
        errors.append(f'{k["spoke"]}/{k["name"]}: listed twice')
    seen.add(ident)
    for f in ('protects', 'data_class', 'owner'):
        if not k.get(f):
            errors.append(f'{k["spoke"]}/{k["name"]}: missing its {f}, which its tags carry')
    if 'command link' in k.get('data_class', '').lower() or 'row 13' in k.get('data_class', '').lower():
        errors.append(f'{k["spoke"]}/{k["name"]}: row 13 keys never leave the HSMs')

# (2) Cluster keys against each spoke's clusters.
default = lambda var: re.search(r'variable "%s" \{.*?default\s*=\s*"([^"]+)"' % var, aks, re.S).group(1)
cluster_keys = {default('etcd_key_name'), default('disk_key_name')}
spokes_dir = os.path.join(INFRA, 'landing-zone', 'spokes')
for f in sorted(os.listdir(spokes_dir)):
    spoke = f[:-7]
    t = open(os.path.join(spokes_dir, f), encoding='utf-8').read()
    m = re.search(r'^clusters = \{(.*?)^\}', t, re.M | re.S)
    built = sorted(re.findall(r'^  ([\w-]+) = \{', m.group(1), re.M)) if m else []
    for name in cluster_keys:
        k = next((k for k in keys if k['spoke'] == spoke and k['name'] == name), None)
        if built and not k:
            errors.append(f'{spoke}: its clusters need the {name} key')
        elif k and sorted(k.get('clusters', [])) != built:
            errors.append(f'{spoke}/{name}: covers clusters {k.get("clusters")}, but the spoke builds {built}')

# (3) Every managed service holding data has a key or an exemption.
exempt = reg.get('exempt') or {}
consumed = {c: k for k in keys for c in k.get('consumers', [])}
ids = {s['id']: s for s in services}
for c, k in consumed.items():
    if c not in ids:
        errors.append(f'{k["spoke"]}/{k["name"]}: consumer {c} is not a managed service')
    elif ids[c]['spoke'] != k['spoke'] and not (ids[c]['spoke'] == 'recovery-keys' and k['spoke'] == 'plat-prod'):
        errors.append(f'{k["spoke"]}/{k["name"]}: consumer {c} is in {ids[c]["spoke"]}, not this spoke')
for sid, s in ids.items():
    if sid.startswith('aks-'):
        continue  # covered by its spoke's cluster keys, under (2)
    if sid not in consumed and not exempt.get(sid):
        errors.append(f'{sid}: holds data with no customer-managed key and no recorded exemption')
if not any(k['spoke'] == 'ml-devtest' and k.get('consumers') for k in keys):
    errors.append('ML Dev/Test holds mission data, so its data must have a customer-managed key (KMP, Section 2)')

# (4) Recovery vaults and the import path.
block = re.search(r'^module "recovery_vault" \{\n(.*?)^\}', spoke_root, re.M | re.S)
if not block or not re.search(r'^\s*location\s*=\s*"usgovarizona"', block.group(1), re.M):
    errors.append('the spoke root builds no recovery vault in US Gov Arizona')
imp = [r for r in rb['rules'] if 'F42' in r['flows'] and r['action'] == 'allow']
reach = set(imp[0]['destination']) if imp else set()
# The rule reaches each vault's own endpoint address, not the spoke around it, so both
# vaults that hold a key must be named. DA-3.11.1.
for spoke in sorted({k['spoke'] for k in keys}):
    for vault in (f'kv-kestrel-{spoke}', f'kv-kdr-{spoke}'):
        if vault not in reach:
            errors.append(f'the key import rule does not reach {vault}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(keys)} customer-managed keys in {len({k['spoke'] for k in keys})} spokes, each in its spoke's vault and its recovery vault, "
      f"{len(consumed)} managed services keyed and {len(exempt)} exempt.")
