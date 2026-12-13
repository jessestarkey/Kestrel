"""Check KESTREL's threat model asset libraries against its code. AP-1.4.1.

The rules:
  (1) The generated libraries (the cloud networks, clusters and namespaces, on-premises
      segments, and AKS node pools) match what build_libraries.py makes from the code.
  (2) Every entry in the data asset, technical asset, boundary, and shared runtime
      libraries has an id, and every enum field holds a value the Threagile field
      reference allows. Ids are unique within each kind, and no technical asset shares a
      title with a data asset.
  (3) Every tag an entry carries is in the tag library.
  (4) Every component the system description lists has a technical asset that traces to
      it with a "# component:" comment, and every such comment names a real component.
  (5) Every managed service in service-integration.yaml has a technical asset that traces
      to it with a "# service:" comment, and every such comment names a real service. A
      trace ending in a hyphen covers every service whose id starts with it.
  (6) Every "# iac:" trace names a declaration that exists: an OpenTofu resource in the
      named root or one of its modules (and the block within it, for an add-on), with its
      instance key in the root's code or values,
      or a file or flow-map entry. No two entries claim the same declaration, since each
      resource the code declares is modeled once.

Usage:
    python tools/threat-models/check_libraries.py [--root DIR]
"""
import glob
import os
import re
import subprocess
import sys

import yaml

ARGS = sys.argv[1:]
ROOT = ARGS[ARGS.index('--root') + 1] if '--root' in ARGS else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, 'threat-models', 'models', 'central-security-repo', 'libraries')
errors = []

# (1) The generated files.
p = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'threat-models', 'build_libraries.py'), '--check', '--root', ROOT],
                   capture_output=True, text=True)
if p.returncode:
    errors.append('generated libraries: ' + (p.stdout + p.stderr).strip())

# (2) Fields.
ref = yaml.safe_load(open(os.path.join(LIB, '00-threagile-field-reference.yml'), encoding='utf-8'))


def allowed(section, field):
    v = ref[section][field]['values']
    return set(v) if isinstance(v, (dict, list)) else set()


RATINGS = {'confidentiality': allowed('data_asset_fields', 'confidentiality'),
           'integrity': allowed('data_asset_fields', 'integrity'),
           'availability': allowed('data_asset_fields', 'availability')}
KINDS = {
    '04-data-assets-lib': ('data_assets', dict(RATINGS, usage=allowed('data_asset_fields', 'usage'),
                                               quantity=allowed('data_asset_fields', 'quantity'))),
    '05-tech-assets-lib': ('technical_assets', dict(RATINGS, **{f: allowed('technical_asset_fields', f)
                                                               for f in ('type', 'usage', 'size', 'technology', 'machine', 'encryption')})),
    '06-boundaries-lib': ('trust_boundaries', {'type': allowed('trust_boundary_fields', 'type')}),
    '07-shared-runtimes-lib': ('shared_runtimes', {}),
}
known_tags = set()
for line in open(os.path.join(LIB, '03-tags-lib.yml'), encoding='utf-8'):
    m = re.match(r'\s*-\s+([a-z]+:[a-z0-9-]+)', line)
    if m:
        known_tags.add(m.group(1))

titles = {}
traces = {'component': [], 'service': [], 'iac': []}
for folder, (key, enums) in KINDS.items():
    ids = {}
    for path in sorted(glob.glob(os.path.join(LIB, folder, '*.yml'))):
        name = f'{folder}/{os.path.basename(path)}'
        text = open(path, encoding='utf-8').read()
        entries = (yaml.safe_load(text) or {}).get(key) or {}
        for title, e in entries.items():
            if not isinstance(e, dict) or not e.get('id'):
                errors.append(f'{name}: {title} has no id')
                continue
            if e['id'] in ids:
                errors.append(f'{name}: id {e["id"]} is also used in {ids[e["id"]]}')
            ids[e['id']] = name
            titles.setdefault(title, []).append(key)
            for field, values in enums.items():
                if e.get(field) not in values:
                    errors.append(f'{name}: {title} has {field} {e.get(field)!r}, which Threagile does not allow')
            # (3) Tags.
            for t in e.get('tags') or []:
                if t not in known_tags:
                    errors.append(f'{name}: {title} carries tag {t}, which is not in the tag library')
        if key in ('technical_assets', 'shared_runtimes'):
            # The trace comments sit on the lines just above each entry's title.
            pending = []
            for line in text.splitlines():
                m = re.match(r'  # (component|service|iac): (.+)$', line)
                if m:
                    pending.append((m.group(1), m.group(2).strip()))
                    continue
                m = re.match(r'  ([^ #].*):$', line)
                if m:
                    for kind, value in pending:
                        traces[kind].append((value, m.group(1), name))
                    pending = []
for title, kinds in titles.items():
    if 'technical_assets' in kinds and 'data_assets' in kinds:
        errors.append(f'{title}: is the title of both a technical asset and a data asset')

# (4) Components.
desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
components = set()
for block in re.findall(r'^\| Component \|.*?\n((?:\|.*\n)+)', desc, re.M):
    for row in block.splitlines()[1:]:
        cell = row.split('|')[1].strip()
        if cell:
            components.add(cell)
traced = {v for v, _, _ in traces['component']}
for c in sorted(components - traced):
    errors.append(f'component {c}: no technical asset traces to it')
for v, title, name in traces['component']:
    if v not in components:
        errors.append(f'{name}: {title} traces to component {v}, which the system description does not list')

# (5) Managed services.
services = {s['id'] for s in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'service-integration.yaml'), encoding='utf-8'))['services']}


def covers(trace, sid):
    return sid.startswith(trace) if trace.endswith('-') else sid == trace


for s in sorted(services):
    if not any(covers(v, s) for v, _, _ in traces['service']):
        errors.append(f'service {s}: no technical asset traces to it')
for v, title, name in traces['service']:
    if not any(covers(v, s) for s in services):
        errors.append(f'{name}: {title} traces to service {v}, which service-integration.yaml does not list')

# (6) IaC traces.
FLOWS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'flows.yaml'), encoding='utf-8'))


def tf_text(d):
    return ''.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(d, '*.tf'))))


def resolves(trace):
    m = re.match(r'(\S+) ?(\S*)(?: ([a-z_]+))?(?: [(](\S+)[)])?$', trace)
    path, address, block, values = m.groups()
    full = os.path.join(ROOT, path)
    if path.endswith('flows.yaml'):
        _, spoke, _, app = address.split('.')
        return any(a['name'] == app for a in FLOWS['spokes'].get(spoke, {}).get('apps', []))
    if path.endswith('backup/jobs.yaml'):
        jobs = yaml.safe_load(open(full, encoding='utf-8'))['jobs']
        return any(j['id'] == address.split('.', 1)[1] for j in jobs)
    if not address:
        return os.path.isfile(full)
    if not os.path.isdir(full):
        return False
    here, text = full, tf_text(full)
    keys = []
    for mod, key in re.findall(r'module[.]([a-z_]+)(?:\["([^"]+)"\])?[.]', address):
        src = re.search(r'^module "' + mod + r'" [{][^}]*?source += "([^"]+)"', text, re.M | re.S)
        if not src:
            return False
        here = os.path.normpath(os.path.join(here, src.group(1)))
        keys += [key] if key else []
    rtype, label, key = re.search(r'([a-z_]+)[.]([a-z_]+)(?:\["([^"]+)"\])?$', address).groups()
    body = re.search(r'^resource "' + rtype + r'" "' + label + r'" [{](.*?)^[}]', tf_text(here), re.M | re.S)
    if not body or (block and not re.search(r'^  ' + block + r' [{]', body.group(1), re.M)):
        return False
    keys += [key] if key else []
    known = text + tf_text(here)
    for f in [values] if values else glob.glob(os.path.join(full, '*.tfvars')):
        known += open(os.path.join(ROOT, f) if values else f, encoding='utf-8').read()
    for k in keys:
        prefixes = re.findall(r'"([a-z]+)[$][{]', known)
        if not re.search(r'(^|[^a-z0-9-])' + re.escape(k) + r'( *=|")', known) and not any(
                k.startswith(pre) and re.search(r'"' + re.escape(k[len(pre):]) + r'"', known) for pre in prefixes):
            return False
    return True


claimed = {}
for v, title, name in traces['iac']:
    if not resolves(v):
        errors.append(f'{name}: {title} traces to {v}, which the code does not declare')
    if v in claimed:
        errors.append(f'{name}: {title} and {claimed[v]} both trace to {v}, so one resource is modeled twice')
    claimed[v] = title

if errors:
    sys.exit('\n'.join(errors))
print(f'Threat model libraries: {len(components)} components and {len(services)} managed services traced, '
      f'{len(traces["iac"])} code declarations traced, {len(titles)} entries with valid fields and {len(known_tags)} known tags, and the generated files current')
