"""Check KESTREL's OT and legacy device baselines. DI-3.5.1 to DI-3.5.3.

The rules:
  (1) Every connected OT device class in the OT device register has one baseline entry,
      of a known kind, and the manufacturers' delivery exists.
  (2) A manufacturer's guide names its title, revision, and where it is applied. A
      Windows-based station also takes the DISA STIG with its conflicts recorded, plus
      allow-listing and anti-malware. A network class names a class in the network
      device baselines.
  (3) The compensating baseline has all five controls, each pointing at something that
      exists: a zone of its own, conduits that reach that zone, the passive sensors, the
      firewall baseline, and the allow-listing license. It applies to exactly the classes
      marked compensating.
  (4) Every class has an approved firmware model and version, recorded in Assets, from a
      signed release list that exists.
  (5) The CMP states the baselines, and its baseline register marks the firmware baseline
      built, held in this file and checked by this check.

Run from the repository root: python infra/network/check_ot_baselines.py [ot-baselines.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-baselines.yaml'), encoding='utf-8'))
otd = load('infra', 'identity', 'ot-devices.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
dev_base = {c['id'] for c in load('infra', 'network', 'device-baselines.yaml')['classes']}
lic = load('infra', 'inventory', 'licenses.yaml')['contracts']
cmp_reg = {b['id']: b for b in load('tools', 'cmp', 'baselines.yaml')['baselines']}
cmp_text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
cmp4 = cmp_text.split('## 4. Hardening Baselines and Frameworks')[-1].split('\n## ')[0]
exists = lambda p: bool(p) and os.path.exists(os.path.join(ROOT, p))
errors = []
KINDS = {'vendor-guide', 'vendor-guide-and-stig', 'network', 'compensating'}

# (1) Coverage.
if not exists(reg.get('source')):
    errors.append("the manufacturers' delivery the guides come from does not exist")
want = [c['class'] for c in otd['classes'] if not c.get('excluded')]
entries = reg.get('classes') or []
have = [e['class'] for e in entries]
for c in want:
    if have.count(c) != 1:
        errors.append(f'{c}: needs exactly one baseline entry')
for e in entries:
    if e['class'] not in want:
        errors.append(f"{e['class']}: not an OT device class in the register")
    if e.get('kind') not in KINDS:
        errors.append(f"{e['class']}: kind {e.get('kind')!r} is not one of {sorted(KINDS)}")

# (2) Guides.
for e in entries:
    k = e.get('kind')
    if k in ('vendor-guide', 'vendor-guide-and-stig'):
        g = e.get('guide') or {}
        if not g.get('title') or not g.get('revision') or not e.get('configured_in'):
            errors.append(f"{e['class']}: a guide names its title, its revision, and where it is applied")
    if k == 'vendor-guide-and-stig':
        if not (e.get('stig') or {}).get('conflicts') or not e.get('allow_listing') or not e.get('anti_malware'):
            errors.append(f"{e['class']}: a Windows-based station takes the STIG with its conflicts, allow-listing, and anti-malware")
    if k == 'network' and e.get('held_by') not in dev_base:
        errors.append(f"{e['class']}: held by {e.get('held_by')}, which is not a network device baseline class")

# (3) The compensating baseline.
comp = reg.get('compensating') or {}
ctl = {c['id']: c for c in comp.get('controls') or []}
for cid in ('zone-isolation', 'conduit-only', 'passive-monitoring', 'virtual-patching', 'allow-listing'):
    if cid not in ctl or not ctl[cid].get('what'):
        errors.append(f'compensating: the {cid} control is missing or says nothing')
zone = (ctl.get('zone-isolation', {}).get('ref') or {}).get('zone')
if zone not in zones['zones']:
    errors.append(f'compensating: zone {zone} is not in the zone model')
else:
    shared = [c['class'] for c in otd['classes'] if c.get('zone') == zone and c['class'] not in (comp.get('applies_to') or [])]
    if shared:
        errors.append(f'compensating: zone {zone} also holds {shared}, so it does not isolate the device')
conduits = {c['id']: c for c in zones['conduits']}
for cid in (ctl.get('conduit-only', {}).get('ref') or {}).get('conduits') or ['none']:
    rules = conduits.get(cid, {}).get('rules') or []
    if not any(zone in (r['from'] if isinstance(r['from'], list) else [r['from']]) + (r['to'] if isinstance(r['to'], list) else [r['to']]) for r in rules):
        errors.append(f'compensating: conduit {cid} does not reach zone {zone}')
if not exists((ctl.get('passive-monitoring', {}).get('ref') or {}).get('sensors')):
    errors.append('compensating: the passive sensors register does not exist')
if (ctl.get('virtual-patching', {}).get('ref') or {}).get('device_baseline') not in dev_base:
    errors.append('compensating: virtual patching names no network device baseline')
if (ctl.get('allow-listing', {}).get('ref') or {}).get('license') not in lic:
    errors.append('compensating: allow-listing names no license in the register')
marked = sorted(e['class'] for e in entries if e.get('kind') == 'compensating')
if sorted(comp.get('applies_to') or []) != marked:
    errors.append(f"compensating: applies to {sorted(comp.get('applies_to') or [])}, but the classes marked compensating are {marked}")
for e in entries:
    if e.get('kind') == 'compensating' and not e.get('why'):
        errors.append(f"{e['class']}: says why it cannot reach a current baseline")

# (4) Firmware.
fw = reg.get('firmware') or {}
models = {m['class']: m for m in fw.get('models') or []}
for c in want:
    m = models.get(c)
    if not m or not m.get('model') or not m.get('approved') or not m.get('patch_level'):
        errors.append(f'{c}: no approved firmware model, version, and patch level')
if 'Assets' not in str(fw.get('recorded_in')) or not exists(fw.get('signed_list')):
    errors.append('firmware: recorded in Assets, from a signed release list that exists')

# (5) The plan.
for words in ("manufacturer's hardening guide", 'compensating control baseline', 'ot-baselines.yaml', 'approved firmware'):
    if words not in cmp4:
        errors.append(f'CMP Section 4 does not state: {words}')
b = cmp_reg.get('fleet-firmware') or {}
if b.get('status') != 'built' or 'infra/network/ot-baselines.yaml' not in (b.get('held_in') or []) or b.get('checked_by') != 'infra/network/check_ot_baselines.py':
    errors.append('the CMP baseline register does not mark the firmware baseline built, held here, and checked here')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(entries)} OT device classes baselined, {len(marked)} under the compensating baseline, and {len(models)} firmware models approved")
