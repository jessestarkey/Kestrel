"""Check the governance of KESTREL's non-person entities. ID-3.1.2, ID-3.1.4, ID-3.2.2,
and ID-3.2.6.

The rules, from the SADD's ID-3.1 and ID-3.2 designs and AMP Sections 4 and 6:
  (1) Right-sizing proposes a grant once it is unused for at most 90 days, and every
      usage source the job needs is named. Each infrequent grant names an entity in the
      inventory and a grant it holds, and says when it is used.
  (2) Every directory service account lists its entitlements, and only the inventory's
      accounts are listed. Each entitlement says what grants it and what it is needed
      for, and one granted through a privileged group says why nothing narrower works.
  (3) Recertification runs at least every 184 days, and every team owning an entity has
      a named attester. The latest record covers every entity in the inventory, each with
      its team's attester and a keep or disable decision, and no disabled entity is
      still in the inventory. An application identity entered after the latest record
      closed is due at the next campaign instead. With no record yet, the demo clock has not passed the first
      due date, and a record falls due one cadence after the last.
  (4) Every stored-credential kind is eliminated, denied, or vaulted. An eliminated one's
      setting is in its root, every storage account in the landing zone turns shared key
      access off, every named policy is in the IL5 initiative, and every vaulted
      credential is in the secrets register with the reason native identity cannot work.

Run from the repository root: python infra/identity/check_npe_governance.py [npe-governance.yaml]
"""
import datetime as dt, fnmatch, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
sys.path.insert(0, HERE)
from rightsize import grants

gov = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'npe-governance.yaml'), encoding='utf-8'))
inv = yaml.safe_load(open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8'))
secrets = yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))
initiative = json.load(open(os.path.join(INFRA, 'policy', 'azure', 'initiatives', 'kestrel-il5-secure-configuration.json'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []

# (1) Right-sizing.
r = gov['rightsizing']
if r.get('unused_after_days', 999) > 90:
    errors.append('right-sizing must propose a grant unused for 90 days or less')
kinds = {'vault', 'azure', 'graph', 'management_group', 'backup', 'evidence', 'directory'}
for k in sorted(kinds - set(r.get('usage_sources', {}))):
    errors.append(f'right-sizing names no usage source for {k} grants')
held = grants(inv, gov)
for x in r.get('infrequent', []):
    keys = held.get(x['identity'], (None, []))[1]
    if not any(fnmatch.fnmatchcase(k, x['grant']) for k in keys):
        errors.append(f"{x['identity']}: an infrequent grant {x['grant']} it does not hold")
    if not x.get('reason'):
        errors.append(f"{x['identity']}: an infrequent grant must say when it is used")

# (2) Service account entitlements.
sa = gov['service_account_entitlements']
directory = {a['name'] for a in inv['service_accounts']['accounts']}
listed = set(sa['accounts'])
for n in sorted(directory - listed):
    errors.append(f'{n}: a directory service account with no entitlements listed')
for n in sorted(listed - directory):
    errors.append(f'{n}: entitlements listed for an account the inventory does not hold')
for n, ents in sa['accounts'].items():
    if not ents:
        errors.append(f'{n}: list at least the right it signs in with')
    for e in ents or []:
        if not all(e.get(k) for k in ('right', 'granted_by', 'needed_for')):
            errors.append(f'{n}: each entitlement needs its right, what grants it, and what it is needed for')
        text = f"{e.get('right', '')} {e.get('granted_by', '')}"
        if any(re.search(rf'\b{re.escape(g)}\b', text) for g in sa['privileged_groups']) and not e.get('privileged_reason'):
            errors.append(f"{n}: {e.get('right')} comes through a privileged group, so say why nothing narrower works")

# (3) Recertification.
rc = gov['recertification']
if rc.get('cadence_days', 999) > 184:
    errors.append('recertification must run at least every 184 days')
entities = {w['name']: w['owner'] for w in inv['identities']}
entities.update({a['name']: a['owner'] for a in inv['service_accounts']['accounts']})
owner_of_app = {s['name']: s['owner'] for s in secrets['secrets']}
for a in inv['service_accounts'].get('application_accounts', []):
    entities[a['name']] = owner_of_app.get(a['secret'], 'unknown')
# Application identities, such as SOAR's, and any workload identity or application account
# that records when it was entered. A placeholder entry date counts as the clock's.
entered = {}
for w in inv['identities']:
    if w.get('entered'):
        try:
            entered[w['name']] = dt.date.fromisoformat(str(w['entered']))
        except ValueError:
            entered[w['name']] = clock
for a in inv['service_accounts'].get('application_accounts', []):
    if a.get('entered'):
        try:
            entered[a['name']] = dt.date.fromisoformat(str(a['entered']))
        except ValueError:
            entered[a['name']] = clock
for a in inv.get('application_identities') or []:
    entities[a['name']] = a.get('owner', 'unknown')
    try:
        entered[a['name']] = dt.date.fromisoformat(str(a.get('entered')))
    except ValueError:
        entered[a['name']] = clock
for team in sorted(set(entities.values()) - set(k for k, v in rc['attesters'].items() if v)):
    errors.append(f'{team}: owns a non-person entity but has no named attester')
records = sorted(p for p in glob.glob(os.path.join(ROOT, rc['records'], '*.yaml')) if re.fullmatch(r'\d{4}-H[12]\.yaml', os.path.basename(p)))
if not records:
    if clock > dt.date.fromisoformat(str(rc['first_due'])):
        errors.append(f"the first recertification was due {rc['first_due']} and has no record")
else:
    rec = yaml.safe_load(open(records[-1], encoding='utf-8'))
    when = dt.date.fromisoformat(str(rec['completed']))
    if clock > when + dt.timedelta(days=rc['cadence_days']):
        errors.append(f"the last recertification closed {when}, more than {rc['cadence_days']} days ago")
    seen = {e['entity']: e for e in rec['entities']}
    for n in sorted(set(entities) - set(seen)):
        if n in entered and entered[n] > when:
            continue
        errors.append(f'{n}: not recertified in {os.path.basename(records[-1])}')
    for n, e in seen.items():
        if e.get('decision') not in ('keep', 'disable'):
            errors.append(f'{n}: a recertification decision is keep or disable')
        if e.get('decision') == 'keep' and e.get('attester') != rc['attesters'].get(entities.get(n)):
            errors.append(f'{n}: attested by {e.get("attester")}, not its team lead')
        if e.get('decision') == 'disable' and n in entities:
            errors.append(f'{n}: disabled at recertification but still in the inventory')

# (4) Stored credentials.
policies = {d['policyDefinitionName'] for d in initiative['properties']['policyDefinitions']}
vaulted = {s['name'] for s in secrets['secrets']}
for c in gov['static_credentials']:
    name, status = c['credential'], c.get('status')
    if status not in ('eliminated', 'denied', 'vaulted'):
        errors.append(f'{name}: status must be eliminated, denied, or vaulted')
    if status == 'eliminated':
        path = os.path.join(ROOT, c.get('file', ''))
        if not os.path.isfile(path) or c.get('setting', '\0') not in open(path, encoding='utf-8').read():
            errors.append(f'{name}: eliminated, but {c.get("file")} does not hold {c.get("setting")!r}')
    if status in ('eliminated', 'denied') and not c.get('replaced_by'):
        errors.append(f'{name}: say which native identity replaces it')
    if status == 'denied' and not c.get('policy'):
        errors.append(f'{name}: denied, but names no policy')
    if c.get('policy') and c['policy'] not in policies:
        errors.append(f"{name}: {c['policy']} is not in the IL5 initiative")
    if status == 'vaulted' and (c.get('secret') not in vaulted or not c.get('reason')):
        errors.append(f'{name}: a vaulted credential must be in the secrets register, with the reason it stays')
for path in sorted(glob.glob(os.path.join(INFRA, 'landing-zone', '**', '*.tf'), recursive=True)):
    if '.terraform' in path:
        continue
    for m in re.finditer(r'resource "azurerm_storage_account" "(\w+)" \{(.*?)\n\}', open(path, encoding='utf-8').read(), re.S):
        if not re.search(r'shared_access_key_enabled\s*=\s*false', m.group(2)):
            errors.append(f'{os.path.relpath(path, ROOT)} {m.group(1)}: a storage account must turn shared key access off')

if errors:
    sys.exit('\n'.join(errors))
print(f"{len(held)} non-person entities right-sized, {len(entities)} due for recertification, and {len(gov['static_credentials'])} stored-credential kinds accounted for")
