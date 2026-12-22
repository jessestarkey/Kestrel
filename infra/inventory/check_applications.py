"""Check the application and model records in the Assets inventory. AP-4.7.1 and AP-4.7.2.

The rules:
  (1) Every record has a unique Assets key, a known origin and lifecycle state, a name,
      a product owner, and the date it was opened, no later than today.
  (2) Owner, mission criticality, and classification take values infra/inventory/tagging.yaml
      allows, so the inventory and the tags use one taxonomy.
  (3) Each record names where it runs: a cloud segment, a system in the backup coverage
      baseline, or a stated basis. The segment or system exists, and supplies the
      record's recovery objective.
  (4) Every approved intake record for custom-developed code has a first-party record,
      every application record names an intake record, and that record exists. A
      product adopted before intake existed names its backfilled record. An approved request's record is past proposed,
      and a request still waiting is proposed.
  (5) A fielded first-party application records what its release wrote: version,
      environment, endpoints, repository, commit, image digest, and fielded date. A
      retired record keeps its retirement date and reason.
  (6) A first-party AI application names the use case its intake record submitted. Every
      model the use case register names is a model record or a vendor model awaiting
      GV-4.6.3, and each model record's use cases name it. An AI application carries the
      mission criticality the AI/ML Security Plan gives its use case, and a model the
      highest of its use cases'.
  (7) The release template completes the record before signing, on the release runner,
      whose identity alone reads the inventory token.
  (8) Every application threat model rates its application as the inventory record does.
  (9) Every add-on names its product and version. Every vendor add-on infra/splunk/sources.yaml
      parses with is listed under Splunk's record, and every intake request for an add-on
      names a product with an application record.

Run from the repository root: python infra/inventory/check_applications.py [path-to-register]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load(p):
    return yaml.safe_load(open(os.path.join(ROOT, p), encoding='utf-8'))


reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'applications.yaml'), encoding='utf-8'))
schema = load('infra/inventory/assets-schema.yaml')
tags = load('infra/inventory/tagging.yaml')
backup = {s['name']: s['recovery_objective'] for s in load('infra/backup/coverage.yaml')['systems']}
use_cases = load('tools/ai/use-cases.yaml')
workloads = load('infra/identity/workloads.yaml')
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []

allowed = {k: v['allowed'] for k, v in tags['tags'].items() if 'allowed' in v}
segments = tags['segment_recovery']
RANK = {k: i for i, k in enumerate(tags['tags']['mission-criticality']['allowed'])}
aisp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
plan = {}
for m in re.finditer(r'^\| ([^|]+?) \| (Mission Critical|Mission Essential|Mission Support|Administrative) \| [^|]+ \| AL \d \|$', aisp, re.M):
    plan[m.group(1)] = m.group(2).lower().replace(' ', '-')
apps, models = reg.get('applications') or {}, reg.get('models') or {}
records = [('application', k, r) for k, r in apps.items()] + [('model', k, r) for k, r in models.items()]

# (1) and (2)
keys = {}
for kind, rid, r in records:
    key = r.get('assets', '')
    prefix = 'KAPP-' if kind == 'application' else 'KMOD-'
    if not re.fullmatch(prefix + r'\d{3}', str(key)):
        errors.append(f'{rid}: the key of this {kind} record must look like {prefix}NNN, not {key}')
    if key in keys:
        errors.append(f'{rid}: shares Assets key {key} with {keys[key]}')
    keys[key] = rid
    if r.get('origin') not in schema['origins']:
        errors.append(f"{rid}: unknown origin {r.get('origin')}")
    if r.get('lifecycle') not in schema['lifecycle']:
        errors.append(f"{rid}: unknown lifecycle state {r.get('lifecycle')}")
    for f in ('name', 'product_owner', 'opened'):
        if not r.get(f):
            errors.append(f'{rid}: missing its {f}')
    # A registration the board has yet to date reads DATE-PENDING (GV-4.6.3).
    if r.get('opened') and r['opened'] != 'DATE-PENDING' and dt.date.fromisoformat(str(r['opened'])) > clock:
        errors.append(f'{rid}: opened after today')
    for field, tag in (('owner', 'owner-team'), ('mission_criticality', 'mission-criticality'), ('classification', 'classification')):
        if r.get(field) not in allowed[tag]:
            errors.append(f"{rid}: {field} {r.get(field)} is not one of the {tag} values tagging.yaml allows")

# (3)
for kind, rid, r in records:
    bases = [b for b in ('segment', 'system', 'basis') if r.get(b)]
    if len(bases) != 1:
        errors.append(f'{rid}: name exactly one of segment, system, or basis for where it runs')
        continue
    if bases[0] == 'segment' and r['segment'] not in segments:
        errors.append(f"{rid}: segment {r['segment']} has no recovery objective in tagging.yaml")
    if bases[0] == 'system' and r['system'] not in backup:
        errors.append(f"{rid}: system {r['system']} is not in the backup coverage baseline")

# (4)
named = {}
for rid, r in apps.items():
    if not r.get('intake'):
        errors.append(f"{rid}: names no intake record. A product adopted before intake existed needs a backfilled one")
    else:
        named[r['intake']] = rid
        if not os.path.exists(os.path.join(ROOT, 'infra', 'jira', 'records', r['intake'])):
            errors.append(f"{rid}: names intake record {r['intake']}, which does not exist")
intakes = {}
for path in sorted(glob.glob(os.path.join(ROOT, 'infra', 'jira', 'records', '*.yaml'))):
    name = os.path.basename(path)
    intakes[name] = rec = yaml.safe_load(open(path, encoding='utf-8'))
    dd = str((rec.get('answers') or {}).get('Development and delivery', ''))
    if 'Custom-developed code' in dd and name not in named:
        errors.append(f'{name}: a request for custom-developed code with no first-party Assets record')
for name, rid in named.items():
    rec, r = intakes.get(name), apps[rid]
    if not rec:
        continue
    if 'Custom-developed code' in str((rec.get('answers') or {}).get('Development and delivery', '')) and r.get('origin') != 'first-party':
        errors.append(f'{rid}: intake says the program builds it, so its origin is first-party')
    if rec.get('status') == 'Approved' and r.get('lifecycle') == 'proposed':
        errors.append(f'{rid}: intake approved it, so it is past proposed')
    if rec.get('status') != 'Approved' and r.get('lifecycle') != 'proposed':
        errors.append(f'{rid}: intake has not approved it, so it is still proposed')

# (5)
for kind, rid, r in records:
    if kind == 'application' and r.get('origin') == 'first-party' and r.get('lifecycle') == 'fielded':
        for f in ('version', 'environment', 'endpoints', 'repository', 'commit', 'image', 'fielded'):
            if not r.get(f):
                errors.append(f'{rid}: fielded, but its release did not record its {f}')
        if r.get('image') and not re.fullmatch(r'artifactory\.kestrel\.mil/\S+@sha256:[0-9a-f]{64}', r['image']):
            errors.append(f'{rid}: its image must be in Artifactory, by digest')
    if r.get('lifecycle') == 'retired' and not (r.get('retired') and r.get('reason')):
        errors.append(f'{rid}: retired, but missing its retirement date or reason')

# (6)
by_intake = {f"{u['intake']}.yaml": u for u in use_cases['use_cases'] if u.get('intake')}
for rid, r in apps.items():
    if r.get('origin') != 'first-party' or not (r.get('intake') or '').startswith('ai-'):
        continue
    u = by_intake.get(r['intake'])
    if not u or r.get('ai_use_case') != u['id']:
        errors.append(f"{rid}: names use case {r.get('ai_use_case')}, but its intake record submitted {u['id'] if u else 'none'}")
vendor = reg.get('vendor_models') or {}
for m in use_cases['models']:
    if m not in models and m not in vendor:
        errors.append(f'model {m}: in the use case register, with no model record and not awaiting GV-4.6.3')
    if m in models and m in vendor:
        errors.append(f'model {m}: both a model record and a vendor model awaiting GV-4.6.3')
def planned(uc):
    u = next((x for x in use_cases['use_cases'] if x['id'] == uc), None)
    return next((v for k, v in plan.items() if u and u['name'].startswith(k)), None)
for rid, r in apps.items():
    if r.get('ai_use_case'):
        want = planned(r['ai_use_case'])
        if want != r.get('mission_criticality'):
            errors.append(f"{rid}: the AI/ML Security Plan rates {r['ai_use_case']} {want}, its record {r.get('mission_criticality')}")
for mid, r in models.items():
    want = [planned(uc) for uc in r.get('use_cases') or []]
    want = min((w for w in want if w), key=RANK.get, default=None)
    if want != r.get('mission_criticality'):
        errors.append(f"{mid}: its use cases make it {want}, its record {r.get('mission_criticality')}")
for mid, r in models.items():
    if mid not in use_cases['models']:
        errors.append(f'{mid}: a model record for a model the use case register does not name')
    for uc in r.get('use_cases') or []:
        u = next((x for x in use_cases['use_cases'] if x['id'] == uc), None)
        if not u or mid not in u.get('models', []):
            errors.append(f'{mid}: lists {uc}, which does not use it')

# (7)
tpl = open(os.path.join(ROOT, 'infra', 'pipeline', 'templates', 'inventory-registration.gitlab-ci.yml'), encoding='utf-8').read()
for need, why in (('register_release.py', 'complete the record'), ('tags: [release]', 'run on the release runner'),
                  ('jira-assets-release', 'read the inventory token'), ('needs: [build, register]', 'come before signing')):
    if need not in tpl:
        errors.append(f'the release template must {why}')
readers = [w['name'] for w in workloads['identities'] if any(g.get('name') == 'jira-assets-release' for g in w.get('vault_grants', []))]
if readers != ['runner-release']:
    errors.append(f'only the release runner may read the inventory token, not {readers}')

# (8)
models_dir = os.path.join(ROOT, 'threat-models', 'models', 'modular-apps-repo')
rated = 0
for meta in sorted(glob.glob(os.path.join(models_dir, '*', '01-metadata.yml'))):
    app = os.path.basename(os.path.dirname(meta))
    got = (yaml.safe_load(open(meta, encoding='utf-8')) or {}).get('mission_criticality')
    if app not in apps:
        errors.append(f'{app}: has a threat model but no application record')
    elif got != apps[app].get('mission_criticality'):
        errors.append(f"{app}: its threat model rates it {got}, its record {apps[app].get('mission_criticality')}")
    rated += 1

# (9)
for rid, r in apps.items():
    for a in r.get('add_ons') or []:
        if not (a.get('product') and a.get('version')):
            errors.append(f'{rid}: an add-on needs its product and version')
sources = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))
parsed = set()
for s in (sources.get('sources') or []):
    p = s.get('parser') or {}
    if p.get('kind') == 'vendor-addon':
        parsed |= {x.strip().removeprefix('and ').strip() for x in p['product'].split(', ')}
listed = {a.get('product') for a in (apps.get('splunk', {}).get('add_ons') or [])}
for p in sorted(parsed - listed):
    errors.append(f'splunk: parses with the {p} add-on, which its record does not list')
names = {r.get('name') for r in apps.values()}
for name, rec in intakes.items():
    host = str((rec.get('fields') or {}).get('extends') or 'None')
    if host != 'None' and host not in names:
        errors.append(f'{name}: an add-on to {host}, which has no application record')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
first = sum(r.get('origin') == 'first-party' for r in apps.values())
print(f'{len(apps)} applications ({first} first-party, {len(apps) - first} third-party) and {len(models)} models in the Assets '
      f'inventory, {len(vendor)} vendor models awaiting GV-4.6.3, {rated} threat models rated as their records are, '
      f'and every release completes its record before signing')
