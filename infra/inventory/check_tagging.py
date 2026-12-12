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

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(fw['tags'])} required tags, {checked} landing zone roots tagged within the framework, "
      f"{len(fw['segment_criticality'])} segments each with its mission criticality and recovery objective, "
      f"{len(fw.get('public_segments', []))} of them public")
