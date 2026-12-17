"""Check KESTREL's permitted removable media and its sanitization. DA-1.8.1 to DA-1.8.3.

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
  (5) Every media type KESTREL retires names its methods for reuse and for leaving, each a
      DMP method, and its performer. Media that leaves ends in purge or destroy, flash media
      ends in destroy, and media that held row 13 key material is zeroized and destroyed.
      Every permitted class that KESTREL issues has a type, and the rest name who
      sanitizes them. Each record carries the certificate's fields and two signers, each
      method has a verification, and each method's equipment is tested at least yearly.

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

# (5) Sanitization and destruction.
san = data.get('sanitization') or {}
REQ = {'Media identifier', 'Media type', 'Method', 'Tool and version', 'Verification', 'Performed by', 'Verified by', 'Date'}
types = san.get('types') or []
tids = [t.get('id') for t in types]
for t in types:
    where = f"sanitization {t.get('id') or '(no id)'}"
    if tids.count(t.get('id')) != 1:
        errors.append(f'{where}: needs a unique ID')
    if not t.get('name') or not t.get('held') or not t.get('performed_by'):
        errors.append(f'{where}: names the media, the data it held, and who performs it')
    leaves = t.get('leaves') or []
    for m in leaves + (t['reuse'] if isinstance(t.get('reuse'), list) else []):
        if m not in methods:
            errors.append(f'{where}: {m} is not a DMP disposition method')
    if not leaves or methods.get(leaves[-1], {}).get('sp800_88') not in ('purge', 'destroy'):
        errors.append(f'{where}: media leaving KESTREL must end in a method that purges or destroys it')
    if t.get('flash') and (not leaves or leaves[-1] != 'destroy'):
        errors.append(f'{where}: flash media is destroyed before it leaves, not purged alone')
    if t.get('row13') and (leaves[:1] != ['zeroize'] or leaves[-1:] != ['destroy']):
        errors.append(f'{where}: media that held row 13 key material is zeroized and then destroyed')
    if not t.get('reuse'):
        errors.append(f'{where}: names its method before reuse, or why it is never reused')
issued = {c['id'] for c in data.get('classes') or [] if 'KESTREL issues none' not in c.get('issued_by', '')}
for cid in sorted(issued - set(tids)):
    errors.append(f'sanitization: the permitted class {cid} has no sanitization type')
for n in san.get('not_sanitized') or []:
    if not n.get('media') or not n.get('by'):
        errors.append('sanitization: media KESTREL does not sanitize must say who does')
rec = san.get('record') or {}
gap = REQ - set(rec.get('fields') or [])
if gap or len(set(rec.get('signed_by') or [])) < 2 or not rec.get('held_in'):
    errors.append(f'sanitization record: needs two signers, where it is held, and the fields {", ".join(sorted(gap)) or "listed"}')
used = {m for t in types for m in (t.get('leaves') or []) + (t['reuse'] if isinstance(t.get('reuse'), list) else [])}
for m in sorted(used):
    if m not in (san.get('verification') or {}):
        errors.append(f'sanitization: {m} has no verification')
tested = {m for e in san.get('equipment') or [] for m in e.get('methods') or []}
for e in san.get('equipment') or []:
    if not e.get('test') or not isinstance(e.get('cadence_days'), int) or e['cadence_days'] > 365:
        errors.append(f"sanitization equipment {e.get('id')}: is tested at least each year, with its test stated")
for m in sorted(used & {'purge', 'destroy'} - tested):
    errors.append(f'sanitization: no tested equipment carries out {m}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Removable media: {len(ids)} permitted classes, each marked, accounted for, and read only where the CMP allows, '
      f'and removed media sanitized by {", ".join(fixed["sanitized_by"])}, with {len(types)} media types sanitized under signed records')
