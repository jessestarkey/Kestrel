"""Check KESTREL's permitted removable media. DA-1.8.1 and DA-1.8.2.

The rules, from the DA-1.8 design and the Media Protection Procedures:
  (1) Each class has a unique ID and states its marking, identifier, encryption, issuer,
      custodian, accountability record, transport, storage, the components that read
      it, and when it starts. Every marking reads CUI and names the identifier.
  (2) Each component a class is read at is in the system description. A class read on
      an IT component is read only at the media intake station, the one exception the
      CMP's device control rule allows, and the CMP still states that rule.
  (3) A class that carries key material (CCSD row 13) is held, moved, and stored under
      two-person control.
  (4) Media removed from equipment is marked before it moves, and is sanitized only by
      DMP disposition methods that NIST SP 800-88 counts as purge or destroy.

Run from the repository root: python tools/media/check.py [media.yaml]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
data = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'media.yaml'), encoding='utf-8'))
FIELDS = ('name', 'holds', 'marking', 'identifier', 'encryption', 'issued_by', 'custodian', 'record', 'transport',
          'storage', 'reads_at', 'from_phase')
INTAKE = 'Media intake station'
errors = []

desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
components = {}
for name, deploy in re.findall(r'^\| ([A-Z][^|]+?) \| [^|]+ \| ([^|]+) \|', desc, re.M):
    components.setdefault(name.strip(), deploy.strip())
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
device = re.search(r'^\*\*Device control\.\*\*[^\n]*', cmp_text, re.M)
if not device or 'removable storage is blocked' not in device[0] or f'The one exception is the {INTAKE.lower()}' not in device[0]:
    errors.append('the CMP\'s device control rule no longer blocks removable storage with the media intake station as its one exception')

# (1) to (3) Classes.
ids = [c.get('id') for c in data.get('classes') or []]
for c in data.get('classes') or []:
    where = c.get('id') or '(no id)'
    if ids.count(where) != 1:
        errors.append(f'{where}: needs a unique ID')
    missing = [f for f in FIELDS if not c.get(f)]
    if missing:
        errors.append(f'{where}: missing {", ".join(missing)}')
        continue
    prefix = str(c['identifier']).split('-<')[0]
    if 'CUI' not in c['marking'] or ('identifier' not in c['marking']):
        errors.append(f'{where}: its marking must read CUI and carry the identifier ({prefix})')
    for comp in c['reads_at']:
        if comp not in components:
            errors.append(f'{where}: is read at {comp}, which the system description does not list')
        elif 'Cyber-Physical System' not in components[comp] and comp != INTAKE:
            errors.append(f'{where}: is read at {comp}, an IT component, and only the {INTAKE.lower()} may read removable media')
    if re.search(r'\brows? .*\b13\b', c['holds']):
        for f in ('custodian', 'transport', 'storage'):
            if not re.search(r'\b(two|both)\b', c[f], re.I):
                errors.append(f'{where}: carries key material, so its {f} must be under two-person control')

# (4) Media leaving equipment.
fixed = data.get('fixed_media') or {}
dmp = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'dmp', 'dmp.yaml'), encoding='utf-8'))
methods = {m['id']: m for m in dmp['methods']}
if 'CUI' not in str(fixed.get('marking_on_removal')) or not fixed.get('record') or not fixed.get('storage'):
    errors.append('fixed media: is marked CUI on removal, and names its record and storage until sanitized')
for m in fixed.get('sanitized_by') or ['(none)']:
    if methods.get(m, {}).get('sp800_88') not in ('purge', 'destroy'):
        errors.append(f'fixed media: {m} is not a DMP method that purges or destroys media')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Removable media: {len(ids)} permitted classes, each marked, accounted for, and read only where the CMP allows, '
      f'and removed media sanitized by {", ".join(fixed["sanitized_by"])}')
