"""Check KESTREL's key ownership tiers and their mapping. DA-2.5.1 and DA-2.5.2.

The rules, from KMP Section 2:
  (1) Every CCSD row, 1 to 18, and synthetic dev/test data maps to a tier that exists.
      Row 13 is hsm-only, and the platform-managed tier is open only to synthetic data,
      never in ML Dev/Test.
  (2) Every tier states its availability, rotation, recovery, and separation, and those
      agree with the key register, the vault module, the backup keys, and the separation
      register.
  (3) Every key in the register names the classes it protects, and each class's tier is
      one a cloud key may serve.
  (4) Azure Policy's encryption at rest initiative denies, or for a reported type audits,
      each resource type the mapping lists, through the definition it names.
  (5) Every exemption in the key register is a recorded limit, with its decision.
  (6) The KMP's key ownership table says the same thing as this file.

Run from the repository root: python infra/crypto/keys/check_ownership.py [path-to-ownership]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
own = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ownership.yaml'), encoding='utf-8'))
reg = yaml.safe_load(open(os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
sep = yaml.safe_load(open(os.path.join(HERE, 'separation.yaml'), encoding='utf-8'))
backup = yaml.safe_load(open(os.path.join(INFRA, 'backup', 'security.yaml'), encoding='utf-8'))
vault = open(os.path.join(INFRA, 'landing-zone', 'modules', 'key-vault', 'main.tf'), encoding='utf-8').read()
kmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
POLICY = os.path.join(INFRA, 'policy', 'azure')
errors = []

tiers, classes = own['tiers'], own['classes']
CLOUD_TIERS = {'customer-managed', 'backup-escrowed'}

# (1) The classes.
expected = set(range(1, 19)) | {'synthetic'}
if set(classes) != expected:
    errors.append(f'the classes must be CCSD rows 1 to 18 and synthetic, not {sorted(map(str, classes))}')
for c, v in classes.items():
    if v.get('tier') not in tiers:
        errors.append(f'class {c}: tier {v.get("tier")!r} does not exist')
if classes.get(13, {}).get('tier') != 'hsm-only':
    errors.append('class 13: command link and root signing keys never leave the HSMs, so its tier is hsm-only')
plat = tiers.get('platform-managed', {})
if set(plat.get('allowed_classes', [])) - {'synthetic'}:
    errors.append('platform-managed keys are allowed only for synthetic or sanitized dev/test data')
if 'ml-devtest' not in plat.get('never_in', []) or 'ml-devtest' in plat.get('allowed_spokes', []):
    errors.append('platform-managed keys are never allowed in ML Dev/Test')
for c, v in classes.items():
    if v.get('tier') == 'platform-managed' and c not in plat.get('allowed_classes', []):
        errors.append(f'class {c}: may not use platform-managed keys')

# (2) Each tier's requirements, against what the repository builds.
for t, v in tiers.items():
    for f in ('availability', 'recovery', 'separation'):
        if not v.get(f):
            errors.append(f'tier {t}: states no {f}')
    if not (v.get('rotation') or v.get('rotation_days')):
        errors.append(f'tier {t}: states no rotation')
    if t != 'platform-managed' and v.get('separation') not in {s['id'] for s in sep['services']}:
        errors.append(f"tier {t}: separation {v.get('separation')!r} is not in separation.yaml")
cm, d = tiers.get('customer-managed', {}), reg['defaults']
for f, rf in (('rotation_days', 'rotate_days'), ('notify_days', 'notify_days'), ('source', 'source')):
    if cm.get(f) != d.get(rf):
        errors.append(f'tier customer-managed: {f} is {cm.get(f)!r}, but the key register uses {d.get(rf)!r}')
if not re.search(r'purge_protection_enabled\s*=\s*true', vault) or not re.search(r'soft_delete_retention_days\s*=\s*90\b', vault):
    errors.append('tier customer-managed: recovery relies on purge protection and 90-day soft delete in the vault module')
if tiers.get('backup-escrowed', {}).get('rotation_days') != backup['keys']['veeam']['rotate_days']:
    errors.append('tier backup-escrowed: rotation differs from the backup keys in infra/backup/security.yaml')

# (3) The register's keys.
for k in reg['keys']:
    who = f"{k['spoke']}/{k['name']}"
    if not k.get('classes'):
        errors.append(f'{who}: names no classes, so its tier cannot be checked')
        continue
    for c in k['classes']:
        if c not in classes:
            errors.append(f'{who}: class {c!r} is not in the mapping')
        elif classes[c]['tier'] not in CLOUD_TIERS:
            errors.append(f"{who}: class {c} is {classes[c]['tier']}, which no cloud key may serve")
    if k['spoke'] == 'ml-devtest' and k['classes'] == ['synthetic']:
        errors.append(f'{who}: ML Dev/Test holds mission data, not only synthetic data')

# (4) The provisioning policy.
init = json.load(open(os.path.join(POLICY, 'initiatives', 'kestrel-encryption-at-rest.json'), encoding='utf-8'))
members = {r['policyDefinitionName'] for r in init['properties']['policyDefinitions']}
for group, effects in (('enforced', {'Deny'}), ('reported', {'Audit', 'AuditIfNotExists'})):
    for rtype, name in (own.get(group) or {}).items():
        path = os.path.join(POLICY, 'definitions', f'{name}.json')
        if name not in members or not os.path.exists(path):
            errors.append(f'{rtype}: {name} is not in the encryption at rest initiative')
            continue
        p = json.load(open(path, encoding='utf-8'))['properties']
        if rtype.lower() not in json.dumps(p['policyRule']).lower():
            errors.append(f'{rtype}: {name} does not evaluate that resource type')
        if p['parameters'].get('effect', {}).get('defaultValue') not in effects:
            errors.append(f'{rtype}: {name} must default to {sorted(effects)}')

# (5) Exemptions and limits.
for sid in reg.get('exempt') or {}:
    if sid not in own.get('limits', {}):
        errors.append(f'{sid}: the key register exempts it, but ownership.yaml records no limit or decision')
for sid, v in (own.get('limits') or {}).items():
    if not all(v.get(f) for f in ('service', 'constraint', 'decision')):
        errors.append(f'limit {sid}: needs its service, constraint, and decision')

# (6) The KMP's table.
table = re.search(r'\| Data \| CCSD rows \| Tier \| Key ownership \|\n\|[-|]+\|\n((?:\|.*\n)+)', kmp.replace('\r\n', '\n'))
if not table:
    errors.append('KMP Section 2 has no key ownership table with a Tier column')
else:
    covered = set()
    for line in table.group(1).splitlines():
        cells = [c.strip() for c in line.strip('|').split('|')]
        tier = cells[2].strip('`')
        rows = {'synthetic'} if cells[1] == 'synthetic' else set()
        for a, b in re.findall(r'(\d+)(?: to (\d+))?', cells[1]):
            rows |= set(range(int(a), int(b or a) + 1))
        for c in rows:
            covered.add(c)
            if c in classes and classes[c]['tier'] != tier:
                errors.append(f"KMP Section 2 puts class {c} in {tier}, but ownership.yaml puts it in {classes[c]['tier']}")
    if covered != expected:
        errors.append(f'KMP Section 2 does not cover classes {sorted(map(str, expected - covered))}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
by_tier = {t: sum(1 for v in classes.values() if v['tier'] == t) for t in tiers}
print(f"{len(classes)} classes in {len(tiers)} tiers {by_tier}, {len(reg['keys'])} keys mapped, "
      f"{len(own['enforced'])} resource types denied and {len(own.get('reported') or {})} reported, {len(own['limits'])} limits recorded.")
