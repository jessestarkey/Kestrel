"""Check KESTREL's tags against the tagging framework. DI-1.3.1 and DI-1.3.2.

The rules:
  (1) The framework's tags are exactly the eight the inventory schema requires.
  (2) Every tag value in every landing zone root is one the framework allows, and every
      end-of-support value is a date or service-managed.
  (3) Every landing zone root's mission criticality and recovery objective are the ones the
      framework gives its segment, and every segment has both.
  (4) Every mission criticality rating states its meaning, every recovery objective states
      its meaning and its objectives, and every segment value is one the framework defines.
  (5) Every segment under a payload vendor's data rights carries that vendor's tag, and
      no other segment carries one.
  (6) Every landing zone root's exposure is public exactly when its segment is public.
  (7) Enforcement matches the framework. DI-1.3.3. The pipeline's plan rules and both
      Azure Policy definitions require the same eight tags and allow the same values,
      the allowed values definition sits in the IL5 initiative under the tag effect, and
      the management root denies by default.

Run from the repository root: python infra/inventory/check_tagging.py [framework]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
fw = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'tagging.yaml'), encoding='utf-8'))
schema = yaml.safe_load(open(os.path.join(HERE, 'assets-schema.yaml'), encoding='utf-8'))
segments = yaml.safe_load(open(os.path.join(INFRA, 'network', 'segments.yaml'), encoding='utf-8'))['segments']
errors = []

# (1) The eight tags.
if sorted(fw['tags']) != sorted(schema['required_attributes']):
    errors.append(f"the framework defines {sorted(fw['tags'])}, but the schema requires {sorted(schema['required_attributes'])}")

# (2) and (3) Every root's tags.
allowed = {k: set(v.get('allowed', [])) for k, v in {**fw['tags'], **fw.get('conditional_tags', {})}.items()}
allowed['segment'] |= {s['id'] for s in segments}
roots = glob.glob(os.path.join(INFRA, 'landing-zone', 'spokes', '*.tfvars')) + glob.glob(os.path.join(INFRA, 'landing-zone', '*', 'kestrel.auto.tfvars'))
checked = 0
for path in sorted(roots):
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^tags\s*=\s*\{(.*?)^\}', t, re.M | re.S)
    if not m:
        continue
    checked += 1
    where = os.path.relpath(path, INFRA).replace(os.sep, '/')
    tags = dict(re.findall(r'^\s*([a-z-]+)\s*=\s*"([^"]+)"', m.group(1), re.M))
    for k, v in tags.items():
        if k == 'end-of-support':
            if v != 'service-managed' and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
                errors.append(f'{where}: end-of-support {v!r} is neither a date nor service-managed')
        elif k in allowed and v not in allowed[k]:
            errors.append(f'{where}: {k} {v!r} is not a value the framework allows')
    rating = fw['segment_criticality'].get(tags.get('segment'))
    if rating is None:
        errors.append(f"{where}: segment {tags.get('segment')!r} has no mission criticality in the framework")
    elif tags.get('mission-criticality') != rating:
        errors.append(f"{where}: {tags.get('segment')} is {rating} in the framework, but tagged {tags.get('mission-criticality')}")
    objective = fw['segment_recovery'].get(tags.get('segment'))
    if objective is None:
        errors.append(f"{where}: segment {tags.get('segment')!r} has no recovery objective in the framework")
    elif tags.get('recovery-objective') != objective:
        errors.append(f"{where}: {tags.get('segment')} has recovery objective {objective} in the framework, but is tagged {tags.get('recovery-objective')}")
    # (6) Exposure.
    want = 'public' if tags.get('segment') in fw.get('public_segments', []) else 'internal'
    if tags.get('exposure') != want:
        errors.append(f"{where}: {tags.get('segment')} must carry exposure {want!r}, not {tags.get('exposure')!r}")
    # (5) The payload vendor's tag.
    vendor = fw.get('conditional_tags', {}).get('payload-vendor', {}).get('required_on', {}).get(tags.get('segment'))
    if tags.get('payload-vendor') != vendor:
        errors.append(f"{where}: {tags.get('segment')} must carry payload-vendor {vendor!r}, not {tags.get('payload-vendor')!r}")

# (4) The ratings and the objectives.
for name in fw['tags']['mission-criticality']['allowed']:
    if not fw['mission_criticality_levels'].get(name, {}).get('means'):
        errors.append(f'{name}: must state its meaning')
for name in fw['tags']['recovery-objective']['allowed']:
    t = fw['recovery_objectives'].get(name, {})
    if not t.get('means') or not t.get('objectives'):
        errors.append(f'{name}: must state its meaning and its objectives')
for v in fw['segment_criticality'].values():
    if v not in fw['mission_criticality_levels']:
        errors.append(f'{v}: a segment carries it, but it is not a mission criticality rating')
for v in fw['segment_recovery'].values():
    if v not in fw['recovery_objectives']:
        errors.append(f'{v}: a segment carries it, but it is not a recovery objective')
if set(fw['segment_criticality']) != set(fw['segment_recovery']):
    errors.append('every segment must have both a mission criticality and a recovery objective')

# (7) Enforcement.
import json  # noqa: E402
rego = open(os.path.join(INFRA, 'policy', 'opa', 'secure_config.rego'), encoding='utf-8').read()
m = re.search(r'^required_tags := \{(.*?)\}', rego, re.M)
if not m or set(re.findall(r'"([^"]+)"', m.group(1))) != set(fw['tags']):
    errors.append('the plan rules must require the framework\'s eight tags')
block = re.search(r'^allowed_tag_values := \{\n(.*?)^\}', rego, re.M | re.S)
rego_values = {k: set(re.findall(r'"([^"]+)"', v)) for k, v in re.findall(r'^\s*"([a-z-]+)": \{(.*?)\},?$', block.group(1), re.M)} if block else {}
want = {k: set(v) for k, v in allowed.items() if k not in ('segment', 'end-of-support')}
want['segment'] = set(fw['tags']['segment']['allowed'])
for k, v in want.items():
    if rego_values.get(k) != v:
        errors.append(f'the plan rules allow {sorted(rego_values.get(k, []))} for {k}, but the framework allows {sorted(v)}')
pol = os.path.join(INFRA, 'policy', 'azure')
req = json.load(open(os.path.join(pol, 'definitions', 'kestrel-required-tags.json'), encoding='utf-8'))
if set(req['properties']['parameters']['tagNames']['defaultValue']) != set(fw['tags']):
    errors.append('the required tags policy must require the framework\'s eight tags')
vals = json.load(open(os.path.join(pol, 'definitions', 'kestrel-allowed-tag-values.json'), encoding='utf-8'))
rule = json.dumps(vals['properties']['policyRule'])
for name, prm in vals['properties']['parameters'].items():
    if name == 'effect':
        continue
    tag = re.search(r"tags\['([a-z-]+)'\][^}]*\}, \{[^}]*parameters\('" + name + r"'\)", rule)
    if not tag or set(prm['defaultValue']) != want.get(tag.group(1)):
        errors.append(f'the allowed tag values policy parameter {name} does not match the framework')
covered = set(re.findall(r"tags\['([a-z-]+)'\]", rule))
if covered != set(want) | {'end-of-support'}:
    errors.append(f'the allowed tag values policy checks {sorted(covered)}, not every tag the framework constrains')
ini = json.load(open(os.path.join(pol, 'initiatives', 'kestrel-il5-secure-configuration.json'), encoding='utf-8'))
for d in ('kestrel-required-tags', 'kestrel-allowed-tag-values'):
    ref = next((x for x in ini['properties']['policyDefinitions'] if x['policyDefinitionName'] == d), None)
    if not ref or 'tagEffect' not in json.dumps(ref.get('parameters', {})):
        errors.append(f'{d} must sit in the IL5 initiative under the tag effect')
mgmt = open(os.path.join(INFRA, 'landing-zone', 'management', 'variables.tf'), encoding='utf-8').read()
if not re.search(r'variable "tag_effect" \{[^}]*default\s*=\s*"Deny"', mgmt, re.S):
    errors.append('the management root must deny untagged resources by default from Phase 2')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(fw['tags'])} required tags, {checked} landing zone roots tagged within the framework, "
      f"{len(fw['segment_criticality'])} segments each with its mission criticality and recovery objective, "
      f"{len(fw.get('public_segments', []))} of them public")
