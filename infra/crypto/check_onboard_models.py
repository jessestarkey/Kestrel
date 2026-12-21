"""Check how onboard models resist extraction. AI-8.12.1 and AI-8.12.2.

The rules:
  (1) Every model the model register hosts on the aircraft is listed, proven in Phase 2 on
      a spare aircraft in the OT device register, and the enclave's delivery exists.
  (2) The weights are encrypted with AES-256-GCM, the content key is wrapped under a key
      generated in the HSMs under an operator card set that protects onboard model keys,
      and the key sits in a crypto module in the FIPS module inventory.
  (3) The key is released only after attestation, and nothing loads on a mismatch.
  (4) Tamper, a crash, and an uplink command each zeroize the key, and the uplink is a link
      in the datalink register.
  (5) The extraction test is annual and on change, on a spare aircraft, through all five
      paths, reports cost and yield and the vendor evaluation's scope, and enters any
      recovery in the risk register. Every recorded run names its date, each path's
      result, and its risk entry.
  (6) The KMP and the AI/ML Security Plan name this file.

Run from the repository root: python infra/crypto/check_onboard_models.py [onboard-models.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'onboard-models.yaml'), encoding='utf-8'))
apps = load('infra', 'inventory', 'applications.yaml')
otd = {d['id']: d for d in load('infra', 'identity', 'ot-devices.yaml')['devices']}
world = load('infra', 'crypto', 'hsm', 'security-world.yaml')
fips = {m['id'] for m in load('infra', 'crypto', 'fips-modules.yaml')['modules']}
links = {x['id'] for x in load('infra', 'network', 'datalinks.yaml')['links']}
wiki = lambda n: open(os.path.join(ROOT, 'tools', 'github', 'wiki', n), encoding='utf-8').read()
exists = lambda p: bool(p) and os.path.exists(os.path.join(ROOT, p))
errors = []

# (1) Models and the enclave.
onboard = {k for k, m in (apps.get('models') or {}).items() if k.startswith('onboard')}
onboard |= {k for k, a in (apps.get('applications') or {}).items() if 'aircraft' in str(a.get('host', '')).lower() and k in (apps.get('models') or {})}
listed = {m['id']: m for m in reg.get('models') or []}
for k in sorted(onboard - set(listed)):
    errors.append(f'{k}: an onboard model with no extraction protection recorded')
for k, m in listed.items():
    if k not in (apps.get('models') or {}):
        errors.append(f'{k}: not a model in the model register')
    d = otd.get(m.get('proven_on'))
    if m.get('phase') != 2 or not d or d.get('class') != 'Aircraft':
        errors.append(f'{k}: proven in Phase 2 on a spare aircraft the OT device register holds')
if not exists((reg.get('enclave') or {}).get('delivery')):
    errors.append("the enclave's delivery does not exist")

# (2) Sealing.
s = reg.get('sealing') or {}
sets = {c['name']: c for c in world['operator_card_sets']}
if 'AES-256-GCM' not in str(s.get('weights')) or 'AES-256 key wrap' not in str(s.get('content_key')):
    errors.append('sealing: weights under AES-256-GCM and the content key under AES-256 key wrap')
cs = sets.get(s.get('card_set'))
if not cs or not any('onboard model' in p for p in cs.get('protects') or []):
    errors.append(f"sealing: card set {s.get('card_set')} does not protect onboard model keys in the security world")
if s.get('module') not in fips:
    errors.append(f"sealing: module {s.get('module')} is not in the FIPS module inventory")

# (3) Attestation.
a = reg.get('attestation') or {}
if not a.get('measured') or not a.get('expected_from') or 'no key' not in str(a.get('on_mismatch')):
    errors.append('attestation: names what is measured, against what, and releases no key on a mismatch')

# (4) Zeroize.
z = ' '.join(str(t) for t in (reg.get('zeroize') or {}).get('triggers') or []).lower()
for t in ('tamper', 'crash', 'uplink'):
    if t not in z:
        errors.append(f'zeroize: no {t} trigger')
if 'command-uplink' not in links:
    errors.append('zeroize: the command uplink is not in the datalink register')

# (5) Validation.
v = reg.get('validation') or {}
if v.get('cadence') != 'Periodic (Annual)' or len(v.get('also_after') or []) < 3:
    errors.append('validation: annual, and again after a hardware, enclave firmware, or model format change')
if 'spare' not in str(v.get('target')):
    errors.append('validation: tests a spare aircraft, never a fielded one')
methods = {m['id'] for m in v.get('methods') or []}
for m in ('storage', 'memory', 'debug', 'timing', 'power'):
    if m not in methods:
        errors.append(f'validation: no {m} path')
rep = ' '.join(v.get('report') or []).lower()
for w in ('cost', 'fraction', 'scope'):
    if w not in rep:
        errors.append(f'validation: the report does not state its {w}')
if 'risk register' not in str(v.get('residual_risk')):
    errors.append('validation: any recovery enters the risk register')
for r in v.get('runs') or []:
    if not r.get('date') or set(r.get('results') or {}) != methods or not r.get('risk'):
        errors.append(f"validation: run {r.get('date')} needs its date, a result for every path, and its risk entry")

# (6) Plans.
if 'onboard-models.yaml' not in wiki('Key-Management-Plan.md'):
    errors.append('the KMP does not name this file')
if 'onboard-models.yaml' not in wiki('AI-ML-Security-Plan.md'):
    errors.append('the AI/ML Security Plan does not name this file')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(listed)} onboard models sealed to the aircraft enclave, {len(methods)} extraction paths tested each year, {len(v.get("runs") or [])} runs recorded')
