"""Check KESTREL's attribute schema and the data access policy built on it. DA-1.2.1 and
DA-1.2.4.

The rules:
  (1) The schema has a semantic version, and its newest change entry names that version.
  (2) Every attribute names its authoritative source, or reads a label that does. Every
      subject attribute the personnel feeds carry names a field the feeds agreed to send.
  (3) Every resource attribute reads a label in labels.yaml, and every label is read by an
      attribute, so the classification and the policy share one vocabulary.
  (4) The DMP's Section 1 lists every attribute by its title and states the version.
  (5) The policy references no attribute outside the schema, its rendered copy matches
      the schema, and its tests hold a deny case for every dissemination control, every
      payload vendor, and unverified provenance, written before the first allow case.

Run from the repository root: python infra/catalog/check_attributes.py [attributes] [policy-dir] [dmp]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
schema = yaml.safe_load(open(args[0] or os.path.join(HERE, 'attributes.yaml'), encoding='utf-8'))
POLICY = args[1] or os.path.join(ROOT, 'infra', 'policy', 'abac')
dmp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read()
labels = yaml.safe_load(open(os.path.join(HERE, 'labels.yaml'), encoding='utf-8'))
enrollment = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'enrollment.yaml'), encoding='utf-8'))
errors = []

# (1) Version.
v = str(schema.get('version', ''))
if not re.fullmatch(r'\d+\.\d+\.\d+', v):
    errors.append('the schema needs a semantic version')
elif not schema.get('changes') or str(schema['changes'][-1].get('version')) != v:
    errors.append(f'the newest change entry must record version {v}')

# (2) Sources.
for kind in ('subject', 'environment'):
    for a, spec in schema[kind].items():
        if not str(spec.get('source', '')).strip():
            errors.append(f'{kind}.{a}: names no authoritative source')
        if spec.get('feed_field') and spec['feed_field'] not in enrollment['feed_fields']:
            errors.append(f"{kind}.{a}: reads feed field {spec['feed_field']}, which the personnel feeds do not send")
        ref = spec.get('values')
        if isinstance(ref, dict) and 'from_label' in ref and ref['from_label'] not in labels['keys']:
            errors.append(f"{kind}.{a}: takes its values from label {ref['from_label']}, which labels.yaml lacks")

# (3) Labels.
read = {spec.get('label') for spec in schema['resource'].values()}
for a, spec in schema['resource'].items():
    if spec.get('label') not in labels['keys']:
        errors.append(f"resource.{a}: reads label {spec.get('label')}, which labels.yaml lacks")
for k in sorted(set(labels['keys']) - read):
    errors.append(f'{k}: a label no resource attribute reads, so the policy cannot use it')

# (4) The DMP.
section = dmp.split('## 1. Data Classification and Access Attributes', 1)[-1].split('\n## 2.', 1)[0]
# Subject and resource attributes are rows of the DMP's tables, and the rest are in its prose.
for kind in ('subject', 'resource', 'environment', 'action'):
    titles = [schema[kind]['title']] if kind == 'action' else [spec['title'] for spec in schema[kind].values()]
    for t in titles:
        if (f'| {t} |' not in section) if kind in ('subject', 'resource') else (t.lower() not in section.lower()):
            errors.append(f'{t}: in the schema, but not in DMP Section 1')
if f'version {v}' not in section:
    errors.append(f'DMP Section 1 must state the schema version, {v}')

# (5) The policy.
sys.path.insert(0, HERE)
from render_attributes import build
built = build(schema)
rendered = os.path.join(POLICY, 'schema', 'data.json')
if not os.path.exists(rendered) or json.load(open(rendered, encoding='utf-8')) != built:
    errors.append('the policy schema is out of date; run python infra/catalog/render_attributes.py')
rego = open(os.path.join(POLICY, 'data_access.rego'), encoding='utf-8').read()
known = {'subject': set(schema['subject']), 'environment': set(schema['environment'])}
for kind, attr in re.findall(r'(?<!input\.)\b(subject|environment)\.([a-z_]+)', rego) + re.findall(r'object\.get\((subject|environment), "([a-z_]+)"', rego):
    if attr not in known[kind]:
        errors.append(f'the policy reads {kind}.{attr}, which the schema does not define')
for kind, attr in re.findall(r'(?<!input\.)\b(resource)\.([a-z_]+)', rego) + re.findall(r'object\.get\((resource), "([a-z_]+)"', rego):
    if attr not in schema['resource']:
        errors.append(f'the policy reads resource.{attr}, which the schema does not define')
tests = open(os.path.join(POLICY, 'data_access_test.rego'), encoding='utf-8').read()
names = re.findall(r'^test_(\w+) if', tests, re.M)
first_allow = next((i for i, n in enumerate(names) if n.startswith('allow')), len(names))
if any(n.startswith('deny') for n in names[first_allow:]):
    errors.append('every deny case must come before the first allow case')
deny_text = ' '.join(re.findall(r'^test_(deny_\w+)', tests, re.M))
for control in labels['keys']['kestrel-dissemination']['values']:
    if control.lower().replace(' ', '_') not in deny_text:
        errors.append(f'no deny case for dissemination control {control}')
for vendor in labels['keys']['kestrel-vendor']['values']:
    if vendor != 'none' and vendor.lower().removeprefix('payload ').replace(' ', '_') not in deny_text:
        errors.append(f'no deny case for {vendor} data')
if 'unverified' not in deny_text:
    errors.append('no deny case for unverified provenance')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"attribute schema {v}: {sum(len(schema[k]) for k in ('subject', 'resource', 'environment')) + 1} attributes, "
      f"each with its source, the policy within it, and {len(names)} access cases with every control and vendor denied first")
