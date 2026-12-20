"""Check where KESTREL decides and enforces data access. DA-1.2.2, DA-1.2.3, DA-1.2.5, and
DA-1.2.6, under DMP Section 1.

The rules:
  (1) Every store holding a row the attribute policy governs has an enforcement path, or
      a reason no network path reaches it, and every path names stores that exist.
  (2) Every path enforces by a known kind, on a side that has a decision point, and is
      built or names its phase. Every provenance point reading an in-scope store sits on
      a path.
  (3) The bucket-policy path covers every data lake zone, and every group a bucket admits
      has subject attributes the schema admits.
  (4) The decision points fail closed within the enforcement client's timeout. The cluster
      manifest and the host role verify the bundle with the register's key and algorithm,
      log decisions, run the OPA release the policy tests run, and the manifest admits
      only enforcement point namespaces. Each named cluster is a spoke with clusters.
  (5) Every subject attribute has a feed that withdraws it within four hours, each in its
      own directory attribute, and the personnel marks match the enrollment register.
  (6) Every flow and aggregation rule names zones, rows, and labels that exist, and the
      policy's estate copy is current.

Run from the repository root:
  python infra/access/check.py [enforcement.yaml] [attribute-feeds.yaml] [separation.yaml] [pdp.yaml]
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


enf = yaml.safe_load(open(args[0] or os.path.join(HERE, 'enforcement.yaml'), encoding='utf-8'))
feeds = yaml.safe_load(open(args[1] or os.path.join(HERE, 'attribute-feeds.yaml'), encoding='utf-8'))
sep = yaml.safe_load(open(args[2] or os.path.join(HERE, 'separation.yaml'), encoding='utf-8'))
manifest = list(yaml.safe_load_all(open(args[3] or os.path.join(ROOT, 'infra', 'kubernetes', 'pdp', 'pdp.yaml'), encoding='utf-8')))
stores = {s['id']: s for s in load('infra', 'catalog', 'stores.yaml')['stores']}
consumers = load('infra', 'catalog', 'consumers.yaml')['consumers']
base = load('infra', 'storage', 'baselines.yaml')['on_premises_storage']
schema = load('infra', 'catalog', 'attributes.yaml')
values = json.load(open(os.path.join(ROOT, 'infra', 'policy', 'abac', 'schema', 'data.json'), encoding='utf-8'))['values']
labels = load('infra', 'catalog', 'labels.yaml')
enrollment = load('infra', 'identity', 'enrollment.yaml')
errors = []

# (1) and (2) Paths.
scope = set(enf['scope_rows'])
in_scope = {sid for sid, s in stores.items() if scope & set(s['rows'])}
covered = {s for p in enf['paths'] for s in p['stores']} | {o['store'] for o in enf.get('outside_paths') or []}
for sid in sorted(in_scope - covered):
    errors.append(f'{sid}: holds rows the policy governs, but no path or reason covers it')
for sid in sorted(covered - set(stores)):
    errors.append(f'{sid}: named in enforcement.yaml, but not in the store register')
sides = enf['decision_points']['sides']
known_consumers = {c['id'] for c in consumers}
on_path = set()
for p in enf['paths']:
    if p['kind'] not in ('pdp-call', 'bucket-policy'):
        errors.append(f"{p['id']}: enforces by {p['kind']}, which is not a known kind")
    if p['side'] not in sides:
        errors.append(f"{p['id']}: asks the {p['side']} side, which has no decision point")
    if not re.fullmatch(r'built|phase [2-5]', str(p.get('status'))):
        errors.append(f"{p['id']}: must be built or name the phase its enforcement point joins")
    for c in p.get('consumers') or []:
        if c not in known_consumers:
            errors.append(f"{p['id']}: names consumer {c}, which consumers.yaml lacks")
        on_path.add(c)
for c in consumers:
    if set(c['stores']) & in_scope and c['id'] not in on_path:
        errors.append(f"{c['id']}: reads an in-scope store, but sits on no enforcement path")

# (3) The bucket policies and their principals.
zones = {z['bucket'] for z in base['zones']}
bucket_paths = [p for p in enf['paths'] if p['kind'] == 'bucket-policy']
if not bucket_paths or set().union(*[set(p['stores']) for p in bucket_paths]) != zones:
    errors.append('a bucket-policy path must cover exactly the data lake zones in the storage baselines')
for z in base['zones']:
    if not enf['zones'].get(z['bucket']):
        errors.append(f"{z['bucket']}: has no representative records, so its grants cannot be tested")
for g in sorted({g['principal'] for z in base['zones'] for g in z['grants']}):
    subj = enf['principals'].get(g)
    if not subj:
        errors.append(f'{g}: a bucket admits it, but it has no subject attributes')
        continue
    for attr in ('team', 'role', 'affiliation', 'eligibility'):
        if subj.get(attr) not in values.get(f'subject.{attr}', []):
            errors.append(f'{g}: {attr} {subj.get(attr)!r} is not a value the schema admits')
    for v in subj.get('vendor_rights') or []:
        if v not in values['subject.vendor_rights']:
            errors.append(f'{g}: vendor right {v!r} is not a value the schema admits')
    for access, action in (subj.get('actions') or {}).items():
        if action not in values['action']:
            errors.append(f'{g}: maps {access} to {action}, which is not an action the schema admits')

# (4) The decision points.
dp = enf['decision_points']
sys.path.insert(0, HERE)
from pep import TIMEOUT_S, PATH
if dp['fail_mode'] != 'closed':
    errors.append('the decision points must fail closed')
if dp['timeout_ms'] != round(TIMEOUT_S * 1000) or dp['decision_path'] != PATH:
    errors.append('the register and pep.py must agree on the decision path and timeout')
want = [f"--verification-key-id={dp['bundle']['signing_key']}", f"--signing-alg={dp['bundle']['signing_algorithm']}",
        '--bundle', '--set=decision_logs.console=true']
deploy = next((d for d in manifest if d and d['kind'] == 'Deployment'), None)
opa_version = re.search(r'version: (\S+)', open(os.path.join(ROOT, '.github', 'workflows', 'validate.yml'), encoding='utf-8').read().split('setup-opa', 1)[1])[1]
if not deploy:
    errors.append('the cluster manifest has no Deployment')
else:
    c = deploy['spec']['template']['spec']['containers'][0]
    for w in want:
        if w not in c['args']:
            errors.append(f'the cluster manifest does not pass {w}')
    if f'/opa:{opa_version}-static@sha256:' not in c['image']:
        errors.append(f'the cluster manifest must run OPA {opa_version} by digest, as the policy tests do')
    if deploy['spec']['replicas'] != sides['cloud']['replicas_per_cluster']:
        errors.append('the cluster manifest runs a different number of replicas than the register')
ingress = [d for d in manifest if d and d['kind'] == 'NetworkPolicy' and 'Ingress' in d['spec'].get('policyTypes', []) and d['spec'].get('ingress')]
if len(ingress) != 1 or ingress[0]['spec']['ingress'][0]['from'][0].get('namespaceSelector', {}).get('matchLabels') != {'kestrel.mil/data-access-pep': 'true'}:
    errors.append('the cluster manifest must admit only namespaces labeled as enforcement points')
unit = open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'opa_pdp', 'templates', 'kestrel-pdp.service.j2'), encoding='utf-8').read()
role = load('infra', 'ansible', 'roles', 'opa_pdp', 'defaults', 'main.yml')
for w in want:
    rendered = w.replace(dp['bundle']['signing_key'], '{{ opa_pdp_key_id }}').replace(dp['bundle']['signing_algorithm'], '{{ opa_pdp_signing_alg }}')
    if rendered not in unit:
        errors.append(f'the host role does not pass {w}')
if role['opa_pdp_key_id'] != dp['bundle']['signing_key'] or role['opa_pdp_signing_alg'] != dp['bundle']['signing_algorithm']:
    errors.append("the host role's key and algorithm differ from the register's")
if role['opa_pdp_version'] != opa_version:
    errors.append(f'the host role must run OPA {opa_version}, as the policy tests do')
for cl in sides['cloud']['clusters']:
    tf = os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', f'{cl}.tfvars')
    if not os.path.exists(tf) or not re.search(r'^clusters\s*=', open(tf, encoding='utf-8').read(), re.M):
        errors.append(f'{cl}: is not a spoke with clusters')

# (5) The attribute feeds.
attrs = feeds['attributes']
for a in schema['subject']:
    f = attrs.get(a)
    if not f:
        errors.append(f'subject.{a}: has no feed in attribute-feeds.yaml')
    elif not all(f.get(k) for k in ('record', 'owner', 'carried_in', 'events')) or f.get('withdraw_within_hours', 99) > 4:
        errors.append(f'subject.{a}: its feed needs a record, owner, attribute, and events, and must withdraw within 4 hours')
for a in set(attrs) - set(schema['subject']):
    errors.append(f'{a}: has a feed, but is not a subject attribute in the schema')
ext = [re.match(r'extensionAttribute\d+', f['carried_in'])[0] for f in attrs.values() if str(f.get('carried_in', '')).startswith('extensionAttribute')]
if len(ext) != len(set(ext)):
    errors.append('two attributes share one directory attribute')
for a, ea in enrollment['marking']['attributes'].items():
    if a in attrs and not attrs[a]['carried_in'].startswith(ea + ','):
        errors.append(f'{a}: enrollment carries it in {ea}, the feed register says {attrs[a]["carried_in"]}')
# The other identity registers' extension attributes: the marks, the re-proofing flag,
# the prerequisite records, and the hold list.
prereq = load('infra', 'identity', 'prerequisites.yaml')
taken = {v for k, v in enrollment['marking']['attributes'].items() if k not in attrs}
taken |= {enrollment['binding']['reproof_attribute'], prereq['hold_attribute']}
taken |= {p['attribute'] for p in prereq['prerequisites']}
used = set(ext) & taken
if used:
    errors.append(f'{sorted(used)}: already carry another mark in the enrollment register')

# (6) Flows and aggregation.
for f in sep['flows']:
    for z in f['from'] + [f['to']]:
        if z not in zones:
            errors.append(f"{f['id']}: names {z}, which is not a data lake zone")
    if not set(f['rows']) <= set(stores.get(f['to'], {}).get('rows', [])):
        errors.append(f"{f['id']}: carries rows {f['rows']} that {f['to']} may not hold")
label_values = {k.removeprefix('kestrel-').replace('-', '_'): v.get('values') for k, v in labels['keys'].items()}
for r in sep['aggregation']:
    if len(r['when']) < 2 or not r.get('reviewer'):
        errors.append(f"{r['id']}: an aggregation rule names at least two conditions and its reviewer")
    for cond in r['when']:
        for k, v in cond.items():
            ok = k in label_values and (k == 'info_type' and str(v) in {str(n) for n in labels['rows']} or v in (label_values[k] or []))
            if not ok:
                errors.append(f"{r['id']}: condition {k}={v} is not a label value")
from render_estate import build, OUT
if not os.path.exists(OUT) or json.load(open(OUT, encoding='utf-8')) != build(enf, sep):
    errors.append('the policy estate is out of date; run python infra/access/render_estate.py')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
built = sum(1 for p in enf['paths'] if p['status'] == 'built')
print(f"{len(in_scope)} in-scope stores on {len(enf['paths'])} enforcement paths ({built} built), decision points on "
      f"{len(sides)} sides failing closed, {len(attrs)} attribute feeds, {len(sep['flows'])} flows and {len(sep['aggregation'])} aggregation rules")
