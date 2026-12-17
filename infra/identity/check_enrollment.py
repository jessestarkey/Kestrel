"""Check the enrollment register. ID-1.1.1 to ID-1.1.7, ID-1.8.1, and ID-1.8.2.

The rules:
  (1) Every population has an Identity Assurance Level, a sign-in population the
      authentication policy defines, and a proofing route. A CAC route is IAL3 and signs
      in with DoD credentials. KESTREL proofs no one itself, and never remotely.
  (2) Every status a route proofs has a sponsor, and the performer's matches the
      credential register's sponsorship.
  (3) The anchor is a ten-digit DoD ID number, and the card binding playbook refuses a
      card whose number differs from it.
  (4) The marks are distinct extension attributes Entra Connect Sync carries. Every
      status is unique, a contractor category exists, and outside parties are marked
      non-organizational.
  (5) An account is staged disabled, with no group, and only the enrollment playbook
      enables it.
  (6) AMP Section 1 states every re-proofing trigger and the IAL of every population.
  (7) Every status has one address of record for its notice of proofing.
  (8) The feeds cover the government and performer staff without overlap, send the agreed
      fields, and disable a departure within the credential register's departure window.
      A run halts before disabling a large share of a source, and departed accounts go to
      the directory's Disabled OU.

Run from the repository root: python infra/identity/check_enrollment.py [enrollment.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'enrollment.yaml'), encoding='utf-8'))
auth = yaml.safe_load(read('infra', 'identity', 'authentication.yaml'))
creds = yaml.safe_load(read('infra', 'identity', 'credentials.yaml'))
ad = yaml.safe_load(read('infra', 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml'))
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
sec1 = amp.split('## 1. ')[1].split('\n## ')[0] if '## 1. ' in amp else ''
appendix = amp.split('## Appendix')[1].split('\n## ')[0] if '## Appendix' in amp else ''
errors = []

statuses = {s['id']: s for s in reg['marking']['statuses']}
routes = reg['proofing']

# (1)
sign_in = {p['id'] for p in auth['populations']}
ids = [p['id'] for p in reg['populations']]
if len(ids) != len(set(ids)):
    errors.append('populations: an id is listed twice')
for p in reg['populations']:
    if p['ial'] not in ('IAL1', 'IAL2', 'IAL3'):
        errors.append(f"{p['id']}: {p['ial']} is not an Identity Assurance Level")
    if p['authentication'] not in sign_in:
        errors.append(f"{p['id']}: signs in as {p['authentication']}, which authentication.yaml does not define")
    if p['proofing'] not in routes:
        errors.append(f"{p['id']}: proofing route {p['proofing']} is not defined")
    if p['proofing'] == 'cac' and (p['ial'] != 'IAL3' or p['authentication'] != 'dod'):
        errors.append(f"{p['id']}: a CAC holder is proofed at IAL3 and signs in with DoD credentials")
    for s in p['statuses']:
        if s not in statuses:
            errors.append(f"{p['id']}: status {s} is not in the marking taxonomy")
for name, r in routes.items():
    if r['issued_by_kestrel']:
        errors.append(f'proofing: {name} must rest on proofing KESTREL does not perform')
if reg['address_confirmation']['remote_proofing']:
    errors.append('proofing: KESTREL never proofs remotely')

# (2)
for p in reg['populations']:
    sponsors = routes.get(p['proofing'], {}).get('sponsor', {})
    for s in p['statuses']:
        if s not in sponsors:
            errors.append(f"{p['id']}: status {s} has no sponsor on the {p['proofing']} route")
if routes['cac']['sponsor'].get('performer') != creds['issuance']['sponsorship']:
    errors.append("proofing: the performer's sponsor must match credentials.yaml's sponsorship")
if not all(e.get('validated_by') for r in routes.values() for e in r['evidence']):
    errors.append('proofing: every piece of evidence names how it is validated')

# (3)
b = reg['binding']
if b['anchor_pattern'] != '^[0-9]{10}$':
    errors.append('binding: the anchor is a ten-digit DoD ID number')
if b['card_binding'] != creds['issuance']['binding']['playbook']:
    errors.append("binding: the card binding playbook must be credentials.yaml's")
bind = read('infra', 'ansible', b['card_binding'])
if b['anchor_attribute'] not in bind or 'differs from the account' not in bind:
    errors.append(f"binding: {b['card_binding']} does not refuse a card whose DoD ID number differs from the anchor")
if b['user_accounts_per_anchor'] != 1:
    errors.append('binding: a person holds one user account')

# (4)
m = reg['marking']
attrs = list(m['attributes'].values()) + [b['reproof_attribute']]
if len(attrs) != len(set(attrs)):
    errors.append('marking: two marks share one attribute')
for a in attrs:
    if not re.fullmatch(r'extensionAttribute(1[0-5]|[1-9])', a):
        errors.append(f'marking: {a} is not an extension attribute Entra Connect Sync carries')
prefixes = [s['prefix'] for s in m['statuses'] if s['prefix']]
if len(prefixes) != len(set(prefixes)):
    errors.append('marking: two statuses share a prefix')
if statuses.get('government', {}).get('prefix', 'x') != '':
    errors.append('marking: government staff carry no prefix')
for s in ('cssp', 'penetration-tester', 'vendor', 'partner'):
    if not statuses.get(s, {}).get('non_organizational'):
        errors.append(f'marking: {s} must be marked non-organizational')
if 'contractor' not in m['personnel_categories']:
    errors.append('marking: the taxonomy must mark contractors')
if not re.match(m['citizenship_pattern'], m['domestic']):
    errors.append('marking: the domestic code does not match the citizenship pattern')
for a in m['attributes'].values():
    if a not in appendix:
        errors.append(f'AMP Appendix does not name {a}')

# (5)
pv = reg['provisioning']
if pv['staged_enabled'] or pv['baseline_groups']:
    errors.append('provisioning: an account is staged disabled and holds no group until a role is granted')
if 'Enable-ADAccount' not in read('infra', 'ansible', pv['playbook']):
    errors.append(f"provisioning: {pv['playbook']} does not enable the account")
if 'Enable-ADAccount' in read('infra', 'ansible', reg['sync']['playbook']):
    errors.append('provisioning: the sync playbook must never enable an account')

# (6)
flat = ' '.join(sec1.split())
for t in reg['reproofing']:
    if t['trigger'] not in flat:
        errors.append(f"AMP Section 1 does not state the re-proofing trigger {t['trigger']!r}")
if f"more than {reg['returning_after_months']} months" not in flat:
    errors.append('AMP Section 1 does not state the return period')
for p in reg['populations']:
    if not re.search(rf"\| {re.escape(p['who'])} \| {p['ial']}", sec1):
        errors.append(f"AMP Section 1 does not give {p['who']} {p['ial']}")

# (7)
covered = [s for c in reg['address_confirmation']['channels'] for s in c['status']]
for s in statuses:
    if covered.count(s) != 1:
        errors.append(f'address confirmation: {s} needs exactly one address of record')

# (8)
fed = [s for f in reg['feeds'] for s in f['statuses']]
if len(fed) != len(set(fed)):
    errors.append('feeds: two feeds send the same status')
if set(fed) != {'government', 'performer'}:
    errors.append('feeds: the parent organization and the performer send their own staff, and no one else')
for f in reg['feeds']:
    if f['full_extract'] != 'daily' or f['event_within_hours'] > 24:
        errors.append(f"feeds: {f['id']} must send a daily extract and each termination within a day")
for field in ('dod_id', 'team', 'affiliation', 'personnel_category', 'citizenship', 'email', 'state', 'separation_date'):
    if field not in reg['feed_fields']:
        errors.append(f'feeds: every row must carry {field}')
departure = next(c for c in creds['revocation']['cases'] if c['case'] == 'departure')
s = reg['sync']
if s['disable_within_hours'] > departure['unbind_within_hours']:
    errors.append("sync: a departure must be disabled within credentials.yaml's departure window")
if not s['absent_means_departed'] or not 0 < s['halt_share'] <= 0.25 or s['halt_minimum'] < 1:
    errors.append('sync: an absence must deprovision, and a run must halt before disabling a large share of a source')
if not any('revoke-cac-binding' in step for step in s['departure_steps']) or not any('Tier 0' in step for step in s['departure_steps']):
    errors.append('sync: a departure removes the card binding and reaches the Tier 0 accounts')
if s['disabled_ou'] != 'OU=Disabled' or not any(o['name'] == 'Disabled' and 'parent' not in o for o in ad['ad_structure_other']):
    errors.append("sync: departed accounts go to the directory's Disabled OU")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Enrollment: {len(reg['populations'])} populations on {len(routes)} proofing routes, {len(statuses)} marked statuses, "
      f"{len(reg['reproofing'])} re-proofing triggers, and {len(reg['feeds'])} personnel feeds")
