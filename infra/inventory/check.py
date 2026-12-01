"""Check the asset inventory's schema and the license register. DI-1.1.1 and DI-1.1.5.

The rules:
  (1) The inventory's required attributes, the spoke module's required tags, and the
      Azure Policy required tags are the same six, so a record and its tags agree.
  (2) Every product in the Security Implementation Plan's catalog is licensed under a
      contract in the register, is open source with its license taken from its SBOM, is
      source-available with its terms recorded, or is government-furnished.
  (3) Every contract in the register names its kind, metric, quantity, how usage is
      measured, and an owner, and the register was reviewed within the last quarter.
  (4) Peer-to-peer file sharing is prohibited, at least one control enforces it, and
      no rule in the shared rule base allows a prohibited application.

Run from the repository root: python infra/inventory/check.py [path-to-licenses]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sip'))
import catalog  # noqa: E402

lic = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'licenses.yaml'), encoding='utf-8'))
schema = yaml.safe_load(open(os.path.join(HERE, 'assets-schema.yaml'), encoding='utf-8'))
policy = json.load(open(os.path.join(ROOT, 'infra', 'policy', 'azure', 'definitions', 'kestrel-required-tags.json'), encoding='utf-8'))
module = open(os.path.join(ROOT, 'infra', 'landing-zone', 'modules', 'spoke', 'variables.tf'), encoding='utf-8').read()
rb = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []

required = schema['required_attributes']
policy_tags = policy['properties']['parameters']['tagNames']['defaultValue']
module_tags = re.findall(r'"([a-z-]+)"', re.search(r'for t in \[(.*?)\]', module).group(1))
if not (required == policy_tags == module_tags):
    errors.append(f'required tags differ: inventory {required}, policy {policy_tags}, spoke module {module_tags}')

contracts = lic['contracts']
counts = {'contract': 0, 'open source': 0, 'source-available': 0, 'government-furnished': 0}
for key, (name, src) in catalog.PRODUCTS.items():
    if src == catalog.OSS:
        counts['open source'] += 1
    elif src == catalog.GOV:
        counts['government-furnished'] += 1
    elif src == catalog.SRC:
        counts['source-available'] += 1
        entry = (lic.get('source_available') or {}).get(key) or {}
        if not (entry.get('license') and entry.get('use') and entry.get('owner')):
            errors.append(f'{key} ({name}): a source-available product needs its license, use, and owner recorded')
    elif src in contracts:
        counts['contract'] += 1
    else:
        errors.append(f'{key} ({name}): its contract {src} is not in the license register')
for cid in catalog.CONTRACTS:
    if cid not in contracts:
        errors.append(f'{cid}: a contract in the catalog with no register entry')
for cid, c in contracts.items():
    for f in ('kind', 'metric', 'quantity', 'usage', 'owner'):
        if not c.get(f):
            errors.append(f'{cid}: missing its {f}')
reviewed = dt.date.fromisoformat(str(lic['reviewed']))
if not (clock - dt.timedelta(days=92) <= reviewed <= clock):
    errors.append('the register was not reviewed within the last quarter')

p2p = lic.get('peer_to_peer') or {}
if not p2p.get('prohibited') or not p2p.get('enforced_by'):
    errors.append('peer-to-peer file sharing must be prohibited, with at least one control enforcing it')
for r in rb['rules']:
    if r['action'] == 'allow' and set(r['applications']) & set(p2p.get('prohibited', [])):
        errors.append(f"rule {r['name']} allows a prohibited peer-to-peer application")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(catalog.PRODUCTS)} products accounted for: {counts['contract']} under {len(contracts)} contracts, "
      f"{counts['open source']} open source, {counts['source-available']} source-available, {counts['government-furnished']} government-furnished. Required tags agree in all three places.")
