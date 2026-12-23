"""Check that every place a model artifact rests is encrypted under a key KESTREL controls.
AI-8.11.1, under AISP Section 7.

The rules:
  (1) Every location names what it holds and a known kind, and every first-party model in
      the model register rests somewhere listed, while every third-party model is either
      listed or recorded as not held, with a reason.
  (2) Every transfer whose description names models is covered by a location, or is
      recorded as carrying no model artifact.
  (3) Each location's mechanism resolves: a customer-managed key in the CMK register with
      this location's consumer, a spoke's aks-disks key with host encryption in the AKS
      module, a training or data lake zone key, the onboard sealing at AES-256-GCM, or the
      on-premises volume role's TPM-bound LUKS2 volume.
  (4) A location still to be confirmed on the live system, and every pending placement,
      says what will be confirmed and by whom.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/crypto/check_model_artifacts.py [root]
"""
import os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
load = lambda *a: yaml.safe_load(open(p(*a), encoding='utf-8'))  # noqa: E731
reg = load('infra', 'crypto', 'model-artifacts.yaml')
models = load('infra', 'inventory', 'applications.yaml')['models']
paths = load('infra', 'transfer', 'paths.yaml')['paths']
cmk = load('infra', 'crypto', 'keys', 'cmk-register.yaml')['keys']
zones = {z['id'] for z in load('infra', 'crypto', 'label-encryption.yaml')['zone_keys']}
sealing = load('infra', 'crypto', 'onboard-models.yaml')['sealing']
aks = open(p('infra', 'landing-zone', 'modules', 'aks', 'main.tf'), encoding='utf-8').read()
role = p('infra', 'ansible', 'roles', 'kvm_storage_encryption', 'defaults', 'main.yml')
role = open(role, encoding='utf-8').read() if os.path.exists(role) else ''
locs = reg.get('locations') or []
errors = []
listed = lambda v: v if isinstance(v, list) else [v]  # noqa: E731

# (1)
for loc in locs:
    if not loc.get('holds') or loc.get('kind') not in (reg.get('kinds') or {}):
        errors.append(f'(1) {loc.get("id")}: names nothing it holds or a kind this file does not define')
placed = {m for loc in locs for m in loc.get('models') or []}
not_held = reg.get('not_held') or {}
for mid, m in models.items():
    if mid in placed:
        continue
    if m.get('origin') == 'first-party':
        errors.append(f'(1) the first-party model {mid} rests nowhere this file lists')
    elif not not_held.get(mid):
        errors.append(f'(1) the third-party model {mid} is neither listed nor recorded as not held')
for mid in sorted(placed - set(models)):
    errors.append(f'(1) {mid} is not a model in the model register')

# (2)
covered = {t for loc in locs for t in loc.get('transfers') or []}
without = reg.get('transfers_without_artifacts') or {}
for t in paths:
    if 'model' in t['what'].lower() and t['id'] not in covered and not without.get(t['id']):
        errors.append(f'(2) {t["id"]} moves models, but no location covers where they rest')
for t in sorted(covered - {t['id'] for t in paths}):
    errors.append(f'(2) {t} is not a transfer path')

# (3)
for loc in locs:
    lid, kind = loc.get('id'), loc.get('kind')
    if kind == 'cmk':
        if not any(k['spoke'] == loc.get('spoke') and k['name'] == loc.get('key') and loc.get('consumer') in (k.get('consumers') or []) for k in cmk):
            errors.append(f'(3) {lid}: no {loc.get("spoke")} key {loc.get("key")} in the CMK register protects {loc.get("consumer")}')
    elif kind == 'host-disk':
        for s in listed(loc.get('spoke')):
            if not any(k['spoke'] == s and k['name'] == 'aks-disks' for k in cmk):
                errors.append(f'(3) {lid}: {s} has no aks-disks key in the CMK register')
        flags = re.findall(r'host_encryption_enabled\s*=\s*(\w+)', aks)
        if not flags or set(flags) != {'true'}:
            errors.append(f'(3) {lid}: the AKS module does not turn on host encryption for every node pool, so the temporary disk and cache are not covered')
    elif kind == 'zone-key':
        for z in listed(loc.get('zone')):
            if z not in zones:
                errors.append(f'(3) {lid}: {z} is not a zone key in the label encryption register')
    elif kind == 'sealed-package':
        if 'AES-256-GCM' not in str(sealing.get('weights')) or 'HSM' not in str(sealing.get('content_key')):
            errors.append(f'(3) {lid}: the onboard sealing is not AES-256-GCM under an HSM-wrapped content key')
    elif kind == 'host-volume':
        if 'LUKS2' not in role or 'tpm2' not in role:
            errors.append(f'(3) {lid}: the on-premises volume role no longer builds a TPM-bound LUKS2 volume')

# (4)
for loc in locs:
    if loc.get('kind') == 'pending' and not loc.get('confirm'):
        errors.append(f'(4) {loc["id"]}: a pending placement needs what the owner will confirm')
    if 'confirm' in loc and len(str(loc['confirm']).split()) < 8:
        errors.append(f'(4) {loc["id"]}: a confirmation must say what is confirmed and by whom')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Model artifacts: {sum(x.get('kind') != 'pending' for x in locs)} resting places under a key KESTREL controls, {sum(x.get('kind') == 'pending' for x in locs)} pending, "
      f"{len(covered)} model transfers covered, and {sum('confirm' in x for x in locs)} placements to confirm on the live system")
