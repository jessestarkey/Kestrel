"""Check the cryptographic module inventory. DA-3.1.1.

Every module needs the fields the KMP asks for, a FIPS 140-3 level from 1 to 4, and
at least the level the KMP requires of its class: Level 3 for HSMs and the datalink
crypto modules.

Run from the repository root: python infra/crypto/check.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ['id', 'module', 'vendor', 'required_level', 'used_by', 'location', 'operating_state',
          'cmvp_certificate', 'validated_version', 'owner']
LEVEL3 = {'nshield-5', 'keyvault-premium', 'datalink-crypto'}

mods = yaml.safe_load(open(os.path.join(HERE, 'fips-modules.yaml'), encoding='utf-8'))['modules']
errors, seen = [], set()
for m in mods:
    mid = m.get('id', '?')
    for f in FIELDS:
        if m.get(f) in (None, '', []):
            errors.append(f'{mid}: missing {f}')
    if mid in seen:
        errors.append(f'{mid}: listed twice')
    seen.add(mid)
    if m.get('required_level') not in (1, 2, 3, 4):
        errors.append(f'{mid}: required_level must be 1 to 4')
    if mid in LEVEL3 and m.get('required_level', 0) < 3:
        errors.append(f'{mid}: the KMP requires Level 3 for this module')
missing = LEVEL3 - seen
if missing:
    errors.append(f'the KMP requires these Level 3 modules to be listed: {sorted(missing)}')
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(mods)} cryptographic modules recorded')
