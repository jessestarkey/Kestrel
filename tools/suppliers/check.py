"""Check the supplier register. GV-3.1.1 to GV-3.1.4.

The rules:
  (1) Every contract in the Security Implementation Plan is held by a supplier or a
      recorded exclusion, and every contract the register names exists.
  (2) Each supplier's tier is the one its reach gives, and every reach value is known.
  (3) An awarded supplier was assessed, its SPRS score checked, and its exclusion check
      done on or before the award, and its decision let the award proceed. A supplier
      not yet assessed has an owner and a point it is needed by. Every reassessment after
      the award rechecked the SPRS score and the exclusions on or before its date.
  (4) A decision with conditions gives each an owner, a due date, and a state, and no
      open condition is past due.
  (5) The next reassessment falls within the tier's cadence of the last assessment and
      has not passed.
  (6) Every finding has a severity, an owner, a due date, and a Jira key. An open finding
      is not past due unless it was escalated. A closed finding says how it closed, and
      one closed by an accepted risk or a decision not to use the vendor names the
      decision.
  (7) Every approved intake record for a COTS product has an Assets registration. Each
      registration names a passed, awarded supplier, or for open source the catalog
      that admitted it, and every field the inventory needs. A version the code pins
      matches the registration.

Run from the repository root: python tools/suppliers/check.py [path-to-register]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sip'))
from catalog import CONTRACTS  # noqa: E402

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'suppliers.yaml'), encoding='utf-8'))
inv = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
FIELDS = ['name', 'contracts', 'products', 'reach', 'tier', 'foci', 'decision']
APP_FIELDS = ['supplier', 'version']
CLOSURES = {'vendor fix', 'compensating control', 'accepted risk', 'vendor not used'}
# Versions the code pins: registration -> (file, pattern).
PINNED = {
    'confluence': ('infra/kubernetes/confluence/values.yaml', r'Confluence Data Center ([\d.]+)'),
    'dependency-track': ('infra/kubernetes/dependency-track/values.yaml', r'Dependency-Track ([\d.]+)'),
    'splunk': ('infra/splunk/platform.yaml', r'splunk_version: "([\d.]+)"'),
    'gitlab': ('infra/pipeline/runners.yaml', r'gitlab-runner-helper:x86_64-v(\d+\.\d+)'),
}


def years_after(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:  # 29 February
        return d.replace(year=d.year + n, day=28)


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


suppliers, tiers, cadence = reg['suppliers'], reg['reach_tiers'], reg['reassessment_years']

# (1) Contract coverage.
held = {c for s in suppliers.values() for c in s.get('contracts', [])} | {c for x in reg['exclusions'] for c in x['contracts']}
for c in sorted(set(CONTRACTS) - held):
    errors.append(f'{c}: no supplier or exclusion holds this contract')
for c in sorted(c for c in held if c.startswith('C') and c not in CONTRACTS):
    errors.append(f'{c}: is not a contract in the Security Implementation Plan')
for x in reg['exclusions']:
    if not x.get('reason'):
        errors.append(f"{x['party']}: an exclusion needs a reason")

for sid, s in suppliers.items():
    for k in FIELDS:
        if not s.get(k):
            errors.append(f'{sid}: missing {k}')
    # (2) Tier from reach.
    unknown = [r for r in s.get('reach', []) if r not in tiers]
    if unknown:
        errors.append(f'{sid}: unknown reach {", ".join(unknown)}')
    elif s.get('reach'):
        tier = min(tiers[r] for r in s['reach'])
        if s.get('tier') != tier:
            errors.append(f'{sid}: its reach puts it in Tier {tier}, not Tier {s.get("tier")}')
    # (3) Assessment before award.
    done = sorted(day(a) for a in s.get('assessments', []))
    checks = s.get('checks') or {}
    if s.get('awarded'):
        award = day(s['awarded'])
        if not done or done[0] > award:
            errors.append(f'{sid}: was awarded before its first assessment')
        if s.get('decision') not in ('proceed', 'conditions'):
            errors.append(f'{sid}: was awarded under decision {s.get("decision")}')
        for k in ('sprs_checked', 'exclusions_checked'):
            if not checks.get(k) or day(checks[k]) > award:
                errors.append(f'{sid}: needs {k.replace("_", " ")} on or before its award')
        for a in [x for x in done if x > award]:
            r = next((r for r in s.get('rechecks') or [] if day(r.get('assessment')) == a), None)
            if not r or 'sprs' not in r or any(not r.get(k) or day(r[k]) > a for k in ('sprs_checked', 'exclusions_checked')):
                errors.append(f'{sid}: its reassessment of {a} has no SPRS and exclusion recheck on or before it')
        if award > clock:
            errors.append(f'{sid}: has an award date after the clock')
    if done:
        if s.get('decision') == 'pending':
            errors.append(f'{sid}: was assessed but has no decision')
        if 'sprs' not in checks:
            errors.append(f'{sid}: was assessed with no SPRS score recorded')
        # (5) Reassessment cadence.
        nxt = s.get('next_reassessment')
        if not nxt or day(nxt) > years_after(done[-1], cadence[s.get('tier', 1)]):
            errors.append(f'{sid}: its next reassessment is past the Tier {s.get("tier")} cadence')
        elif day(nxt) < clock:
            errors.append(f'{sid}: its reassessment is overdue')
    else:
        if s.get('awarded') is None:
            for k in ('owner', 'needed_by'):
                if not s.get(k):
                    errors.append(f'{sid}: a supplier not yet assessed needs {k.replace("_", " ")}')
    # (4) Conditions.
    if s.get('decision') == 'conditions':
        if not s.get('conditions'):
            errors.append(f'{sid}: a decision with conditions lists none')
        for c in s.get('conditions', []):
            for k in ('what', 'owner', 'due', 'state'):
                if not c.get(k):
                    errors.append(f'{sid}: a condition is missing {k}')
            if c.get('state') == 'open' and c.get('due') and day(c['due']) < clock:
                errors.append(f'{sid}: condition "{c.get("what")}" is past due')
    # (6) Findings.
    for f in s.get('findings', []):
        fid = f.get('id', '?')
        for k in ('severity', 'summary', 'owner', 'due', 'state', 'jira'):
            if not f.get(k):
                errors.append(f'{sid} {fid}: missing {k}')
        if f.get('state') == 'open' and f.get('due') and day(f['due']) < clock and not f.get('escalated'):
            errors.append(f'{sid} {fid}: is past due and was not escalated')
        if f.get('escalated') and not f.get('decision'):
            errors.append(f'{sid} {fid}: was escalated with no recorded decision')
        if f.get('state') == 'closed':
            if f.get('closure') not in CLOSURES:
                errors.append(f'{sid} {fid}: a closed finding needs a closure of {", ".join(sorted(CLOSURES))}')
            elif f['closure'] in ('accepted risk', 'vendor not used') and not f.get('decision'):
                errors.append(f'{sid} {fid}: closed as {f["closure"]} with no recorded decision')
        elif f.get('state') not in ('open',):
            errors.append(f'{sid} {fid}: unknown state {f.get("state")}')

# (7) Product registration.
apps = {k: a for k, a in inv['applications'].items() if a.get('origin') == 'third-party'}
named = {a.get('intake') for a in apps.values() if a.get('intake')}
for path in sorted(glob.glob(os.path.join(ROOT, 'infra', 'jira', 'records', '*.yaml'))):
    r = yaml.safe_load(open(path, encoding='utf-8'))
    dd = r.get('answers', {}).get('Development and delivery', '')
    if r.get('status') == 'Approved' and dd == 'Commercial or open-source software only' and os.path.basename(path) not in named:
        errors.append(f'{os.path.basename(path)}: an approved COTS product with no Assets registration')
for aid, a in apps.items():
    for k in APP_FIELDS:
        if not a.get(k):
            errors.append(f'{aid}: a third-party record missing its {k}')
    if a.get('intake') and not os.path.exists(os.path.join(ROOT, 'infra', 'jira', 'records', a['intake'])):
        errors.append(f'{aid}: names intake record {a["intake"]}, which does not exist')
    if a.get('supplier') == 'open-source':
        cat = a.get('catalog')
        if not cat or not os.path.exists(os.path.join(ROOT, cat)) or a.get('name', '') not in open(os.path.join(ROOT, cat), encoding='utf-8').read():
            errors.append(f'{aid}: open source needs a catalog entry that admits {a.get("name")}')
    elif a.get('supplier') not in suppliers:
        errors.append(f'{aid}: names supplier {a.get("supplier")}, which is not in the register')
    else:
        s = suppliers[a['supplier']]
        if not s.get('awarded') or s.get('decision') not in ('proceed', 'conditions'):
            errors.append(f'{aid}: its supplier has not passed assessment and been awarded')
        elif a.get('opened') and day(a['opened']) < day(s['assessments'][0]):
            errors.append(f'{aid}: was registered before its supplier was assessed')
    if aid in PINNED:
        path, pat = PINNED[aid]
        m = re.search(pat, open(os.path.join(ROOT, path), encoding='utf-8').read())
        if not m or m.group(1) != str(a.get('version')):
            errors.append(f'{aid}: registered as version {a.get("version")}, but {path} pins {m.group(1) if m else "nothing"}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
awarded = sum(bool(s.get('awarded')) for s in suppliers.values())
tier1 = sum(s['tier'] == 1 for s in suppliers.values())
open_f = sum(f['state'] == 'open' for s in suppliers.values() for f in s['findings'])
print(f'{len(CONTRACTS)} contracts held by {len(suppliers)} suppliers ({tier1} in Tier 1, {awarded} awarded) and '
      f'{len(reg["exclusions"])} exclusions, {open_f} open findings, {len(apps)} third-party products in the Assets inventory')
