"""Check KESTREL's upload scanning register. DI-5.2.6.

The rules:
  (1) Every fielded application in the inventory is in the register, and every entry
      that is not in the inventory says why.
  (2) An application that takes uploads names an engine the register defines, how it
      scans, what happens to an infected file, and the window before the scan finishes.
  (3) Its scanner is in place, with the file and setting that deploy it, or notional,
      with a note saying why the code is not here.
  (4) An application that takes no uploads gives its reason.
  (5) Every engine names its signatures and the code that runs it, and CMP Section 7
      points to this register.

Run from the repository root: python infra/endpoint/check_upload_scanning.py [register]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'upload-scanning.yaml'), encoding='utf-8'))
apps = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['applications']
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
errors = []
engines = reg.get('engines') or {}
entries = reg.get('applications') or {}


def holds(rel, text):
    p = os.path.join(ROOT, rel or '')
    return bool(rel) and os.path.isfile(p) and text and text in open(p, encoding='utf-8').read()


# (1) Coverage of the inventory.
for k, a in apps.items():
    if a.get('lifecycle') == 'fielded' and k not in entries:
        errors.append(f'{k}: a fielded application the register does not list')
for k, e in entries.items():
    if k not in apps and not (e.get('record') == 'none' and e.get('note')):
        errors.append(f'{k}: not in the inventory, so it says why')

for k, e in entries.items():
    if e.get('uploads') == 'none':
        # (4) No uploads.
        if not str(e.get('reason') or '').strip():
            errors.append(f'{k}: an application that takes no uploads gives its reason')
        continue
    # (2) What it scans with and what happens.
    if e.get('engine') not in engines:
        errors.append(f'{k}: names no engine the register defines')
    for f in ('uploads', 'mechanism', 'on_infected', 'window'):
        if not str(e.get(f) or '').strip():
            errors.append(f'{k}: an application that takes uploads states its {f}')
    # (3) In place or notional.
    if e.get('status') == 'in-place':
        if not holds(e.get('file'), e.get('text')):
            errors.append(f"{k}: its scanner is not in {e.get('file')}")
    elif e.get('status') == 'notional':
        if not str(e.get('note') or '').strip():
            errors.append(f'{k}: a notional scanner says why its code is not here')
    else:
        errors.append(f'{k}: its scanner is in-place or notional')

# (5) Engines and the CMP.
for k, g in engines.items():
    if not g.get('signatures') or not holds(g.get('file'), g.get('text')):
        errors.append(f'{k}: an engine names its signatures and the code that runs it')
if 'infra/endpoint/upload-scanning.yaml' not in cmp_text:
    errors.append('CMP Section 7 must point to infra/endpoint/upload-scanning.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
scanned = [k for k, e in entries.items() if e.get('uploads') != 'none']
print(f'{len(scanned)} applications scan uploads with {len(engines)} engines, and {len(entries) - len(scanned)} take none, each with its reason')
