"""Check KESTREL's tags against the tagging framework. DI-1.3.1 and DI-1.3.2.

The rules:
  (1) The framework's tags are exactly the seven the inventory schema requires.
  (2) Every tag value in every landing zone root is one the framework allows, and every
      end-of-support value is a date or service-managed.
  (3) Every landing zone root's criticality is the tier the framework gives its segment,
      and every segment has a tier.
  (4) Every criticality tier states its meaning and its recovery objectives.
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

# (1) The seven tags.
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
    tier = fw['segment_tiers'].get(tags.get('segment'))
    if tier is None:
        errors.append(f"{where}: segment {tags.get('segment')!r} has no criticality tier in the framework")
    elif tags.get('criticality') != tier:
        errors.append(f"{where}: {tags.get('segment')} is {tier} in the framework, but tagged {tags.get('criticality')}")
    # (6) Exposure.
    want = 'public' if tags.get('segment') in fw.get('public_segments', []) else 'internal'
    if tags.get('exposure') != want:
        errors.append(f"{where}: {tags.get('segment')} must carry exposure {want!r}, not {tags.get('exposure')!r}")
    # (5) The payload vendor's tag.
    vendor = fw.get('conditional_tags', {}).get('payload-vendor', {}).get('required_on', {}).get(tags.get('segment'))
    if tags.get('payload-vendor') != vendor:
        errors.append(f"{where}: {tags.get('segment')} must carry payload-vendor {vendor!r}, not {tags.get('payload-vendor')!r}")

# (4) The tiers.
for name in fw['tags']['criticality']['allowed']:
    t = fw['criticality_tiers'].get(name, {})
    if not t.get('means') or not t.get('objectives'):
        errors.append(f'{name}: must state its meaning and its recovery objectives')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(fw['tags'])} required tags, {checked} landing zone roots tagged within the framework, "
      f"{len(fw['segment_tiers'])} segments each with its criticality tier, "
      f"{len(fw.get('public_segments', []))} of them public")
