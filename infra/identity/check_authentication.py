"""Check KESTREL's authentication policy against the AMP. ID-2.1.1 to ID-2.1.8.

The rules:
  (1) Every strength allows only phishing-resistant methods: multifactor certificates
      or FIDO2 keys. The DoD strength accepts only current DoD Medium Hardware OIDs,
      never one the DoD certificate policy deprecates.
  (2) Exactly one population signs in without its own group, every population names
      a defined strength, and every group the policies name has an ID in the Entra
      root's values, the break-glass group included.
  (3) Every resource tier needs AAL3, and partners never fall below AAL2.
  (4) No logon allows more than three invalid attempts, and the AMP's invalid attempts
      table states the same limits as this file.
  (5) Residual passwords are at least 15 characters.
  (6) The banner is the standard DoD text, and every place that shows it names code
      in this repository that sets it.

Run from the repository root: python infra/identity/check_authentication.py [policy]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
pol = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'authentication.yaml'), encoding='utf-8'))
tfvars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
errors = []

DOD = '2.16.840.1.101.2.1.11.'
CURRENT_DOD = {DOD + n for n in ('42', '43', '44')}
DEPRECATED_DOD = {DOD + n for n in ('5', '9', '10', '17', '18', '19', '20')}
RESISTANT = {'x509CertificateMultiFactor', 'fido2'}

# (1) Strengths.
for k, s in pol['strengths'].items():
    if not s['combinations'] or set(s['combinations']) - RESISTANT:
        errors.append(f'{k}: allows a method that is not phishing-resistant')
    if set(s['policy_oids']) & DEPRECATED_DOD:
        errors.append(f'{k}: accepts an OID the DoD certificate policy deprecates')
dod = pol['strengths'].get('dod-hardware', {})
if not dod.get('policy_oids') or set(dod['policy_oids']) - CURRENT_DOD:
    errors.append('dod-hardware: must accept only the current DoD Medium Hardware OIDs')

# (2) Populations and groups.
groups = dict(re.findall(r'^\s+([a-z_]+)\s*=\s*"([0-9a-f-]{36})"', tfvars, re.M))
if sum(1 for p in pol['populations'] if not p.get('group')) != 1:
    errors.append('exactly one population must sign in without its own group')
for p in pol['populations']:
    if p['strength'] not in pol['strengths']:
        errors.append(f"{p['id']}: names strength {p['strength']}, which is not defined")
    if p.get('group') and p['group'] not in groups:
        errors.append(f"{p['id']}: group {p['group']} has no ID in the Entra root's values")
if pol['break_glass_group'] not in groups:
    errors.append("the break-glass group has no ID in the Entra root's values")

# (3) Assurance.
for a in pol['assurance']:
    if a['aal'] != 'AAL3':
        errors.append(f"{a['sensitivity']}: every tier needs AAL3")
    if a.get('partner_aal', 'AAL3') not in ('AAL2', 'AAL3'):
        errors.append(f"{a['sensitivity']}: partners may not fall below AAL2")

# (4) Lockout, and the AMP's table.
amp_rows = {}
section = amp[amp.find('**Invalid attempts.**'):]
for row in re.findall(r'^\| ([^|]+) \| (\d+) failed', section, re.M):
    amp_rows[row[0].strip()] = int(row[1])
for l in pol['lockout']:
    if l['limit'] > 3:
        errors.append(f"{l['population']}: allows more than three invalid attempts")
    if l['population'] in amp_rows and amp_rows[l['population']] != l['limit']:
        errors.append(f"{l['population']}: the AMP says {amp_rows[l['population']]}, this file says {l['limit']}")
missing = set(amp_rows) - {l['population'] for l in pol['lockout']}
if missing:
    errors.append(f'the AMP limits {sorted(missing)}, which this file does not')

# (5) Passwords.
if pol['min_password_length'] < 15:
    errors.append('residual passwords must be at least 15 characters')

# (6) The banner.
text = open(os.path.join(HERE, pol['banner_text']), encoding='utf-8').read()
for phrase in ('You are accessing a U.S. Government (USG) Information System (IS)', 'you consent to the following conditions',
               'are not private, are subject to routine monitoring', 'See User Agreement for details.'):
    if phrase not in text:
        errors.append(f'the banner is missing the standard text: {phrase!r}')
paths = {'identity/entra': 'identity/entra', 'network/panorama': 'network/panorama'}
for b in pol['banner_surfaces']:
    by = b['enforced_by']
    where = paths.get(by) or (os.path.join('ansible', 'roles', by.split()[0]) if by.endswith(' role') else None)
    if not where or not os.path.isdir(os.path.join(INFRA, where)):
        errors.append(f"{b['surface']}: {by} is not code in this repository")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(pol['strengths'])} hardware certificate strengths, {len(pol['populations'])} populations, "
      f"{len(pol['lockout'])} lockout limits matching the AMP, and the banner on {len(pol['banner_surfaces'])} surfaces")
