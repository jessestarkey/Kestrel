"""Check the AI/ML use case inventory and the discovery sweep. GV-4.1.1 to GV-4.1.4.

The rules, from the GV-4.1 design and the AI/ML Governance Charter's Section 1:
  (1) Every model a use case names is a row of the charter's Section 8 model inventory,
      and every row there is named by a use case or listed as a platform model.
  (2) Every use case carries each field the inventory records, and its tier is the one
      the charter's criteria give for its recorded answers.
  (3) No reassessment is overdue: a High use case is reassessed within 6 months, any
      other within a year, and no assessment is dated after the demo clock.
  (4) An approved use case names its intake request and the board's decision. A retired
      one names its date and reason and has no model links. A platform model names its
      sponsor, its likely uses, and the provisional tier the highest of them reaches. It is
      held to experimentation in ML Dev/Test, its removal review falls within 180 days of
      its admission, and that review is not past (AI-1.1.5).
  (5) Every intake request with an AI answer maps to a use case in the inventory, and
      every intake record a use case names is filed and submits that use case.
  (6) Every vendor AI feature names a contract in the license register and a valid
      state. A feature that is not inventoried has no vendor host allowed by any
      firewall URL category.
  (7) Every AI service the OpenTofu code declares maps to a model in the inventory.
  (8) The last discovery sweep is no more than a quarter old, and everything it found
      was inventoried or switched off.
  (9) Every current use case links each model it names to the version it runs on, and
      nothing else. A first-party version is uncertified or an Assets version record of
      that model. A vendor model awaiting GV-4.6.3 names any version, and once registered
      it runs at the version its registration pins. Each
      first-party model's application inventory record lists exactly the current use
      cases that name it, and each vendor model is listed there (GV-4.1.4).

Run from the repository root: python tools/ai/check.py [use-cases.yaml [discovery.yaml]]
The test points AI_CHECK_RECORDS and AI_CHECK_IAC at sample intake records and OpenTofu.
"""
import datetime, glob, json, os, re, sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiers import tier

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'ai')
REG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'use-cases.yaml')
DISC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'discovery.yaml')
RECORDS = os.environ.get('AI_CHECK_RECORDS', os.path.join(ROOT, 'infra', 'jira', 'records'))
IAC = os.environ.get('AI_CHECK_IAC', os.path.join(ROOT, 'infra'))
reg = yaml.safe_load(open(REG, encoding='utf-8'))
disc = yaml.safe_load(open(DISC, encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md'), encoding='utf-8').read()
licenses = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'licenses.yaml'), encoding='utf-8'))
rulebase = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml'), encoding='utf-8'))
apps = yaml.safe_load(open(os.environ.get('AI_CHECK_APPS', os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml')), encoding='utf-8'))
FIELDS = ('id', 'name', 'sponsor', 'purpose', 'models', 'criteria', 'can_act', 'tier', 'assessed', 'status', 'intake')
CRITERIA = {'affects_flight': (True, False), 'acts': ('none', 'proposes', 'autonomous'), 'output': ('mission', 'code', 'support'),
            'reviewed': (True, False)}
LISTS = {'data': ('personal', 'partner', 'vendor'), 'reach': ('internal', 'partners', 'agents')}
STATES = ('off', 'not licensed', 'not installed', 'none found', 'inventoried')
AI_QUESTIONS = ('AI use and model sourcing', 'Agent capabilities', 'AI inputs and outputs')
REVIEW_DAYS = {'High': 182, 'Moderate': 365, 'Low': 365}
errors = []


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


# (1) Models against the charter's Section 8 inventory.
section8 = charter.split('## 8.', 1)[1].split('\n## ', 1)[0]
table = section8.split('| Model | Vendor or publisher |', 1)[1].split('\n\n', 1)[0]
rows = {r.split('|')[1].strip() for r in table.splitlines()[2:] if r.startswith('|')}
models = reg.get('models') or {}
if set(models.values()) != rows:
    errors.append(f'(1) models differ from the charter\'s Section 8 inventory: only in the register {sorted(set(models.values()) - rows)}, only in the charter {sorted(rows - set(models.values()))}')
platform = {p.get('model') for p in reg.get('platform_models') or []}
named = {m for u in reg['use_cases'] if u.get('status') != 'retired' for m in u.get('models') or []}
for key in models:
    if key not in named and key not in platform:
        errors.append(f'(1) model {key} is named by no current use case and is not a platform model')

# (2) to (4) Each use case.
ids = [u.get('id') for u in reg['use_cases']]
for dup in {i for i in ids if ids.count(i) > 1}:
    errors.append(f'(2) use case id {dup} appears more than once')
for u in reg['use_cases']:
    uid = u.get('id', '?')
    missing = [f for f in FIELDS if f not in u or u[f] in (None, '')]
    if missing:
        errors.append(f'(2) {uid} lacks {", ".join(missing)}')
        continue
    for m in u['models']:
        if m not in models:
            errors.append(f'(1) {uid} names model {m}, which the register does not list')
    c = u['criteria']
    bad = [k for k, ok in CRITERIA.items() if c.get(k) not in ok] + [k for k, ok in LISTS.items() if not isinstance(c.get(k), list) or set(c[k]) - set(ok)]
    if bad or not c.get('reach'):
        errors.append(f'(2) {uid} has invalid or missing criteria answers: {", ".join(bad) or "reach"}')
        continue
    if u['tier'] != tier(c):
        errors.append(f'(2) {uid} is recorded {u["tier"]} but its criteria give {tier(c)}')
    assessed = day(u['assessed'])
    if assessed > clock:
        errors.append(f'(3) {uid} was assessed {assessed}, after the demo clock {clock}')
    if u['status'] != 'retired' and assessed + datetime.timedelta(days=REVIEW_DAYS.get(u['tier'], 365)) < clock:
        errors.append(f'(3) {uid} is overdue for reassessment: {u["tier"]} use cases are reassessed within {REVIEW_DAYS[u["tier"]]} days of {assessed}')
    if u['status'] not in ('proposed', 'approved', 'retired'):
        errors.append(f'(4) {uid} has unknown status {u["status"]}')
    if u['status'] == 'approved' and (u['intake'] == 'pending' or not u.get('decision')):
        errors.append(f'(4) {uid} is approved without its intake request and the board\'s decision')
    if u['status'] == 'retired' and (not u.get('retired') or not u.get('reason') or u['models']):
        errors.append(f'(4) {uid} is retired without its date and reason, or still links models')
# AI-1.1.5. A platform model's provisional tier is the highest its likely uses could
# reach, it is held to experimentation in ML Dev/Test, and it expires: its removal review
# falls no more than PLATFORM_DAYS after the board admits it, and passing that date
# without a certified use case fails the check until the board reviews it.
PLATFORM_DAYS = 180
for p in reg.get('platform_models') or []:
    if p.get('model') not in models or not p.get('sponsor') or p.get('tier') not in REVIEW_DAYS or not p.get('removal_review'):
        errors.append(f'(4) platform model {p.get("model")} lacks a listed model, sponsor, provisional tier, or removal review date')
        continue
    if day(p['removal_review']) < clock:
        errors.append(f'(4) platform model {p["model"]} is past its removal review date {p["removal_review"]}')
    uses = p.get('likely_uses') or []
    if not uses:
        errors.append(f'(4) platform model {p["model"]} records no likely uses to set its provisional tier from')
    else:
        try:
            top = max((tier(c) for c in uses), key=['Low', 'Moderate', 'High'].index)
        except (KeyError, TypeError):
            top = None
        if top != p['tier']:
            errors.append(f'(4) platform model {p["model"]} is tiered {p["tier"]}, but its likely uses reach {top}')
    if 'experimentation' not in str(p.get('condition', '')).lower() or 'ML Dev/Test' not in str(p.get('condition', '')):
        errors.append(f'(4) platform model {p["model"]} is not held to experimentation in ML Dev/Test')
    if not p.get('admitted') or (day(p['removal_review']) - day(p['admitted'])).days > PLATFORM_DAYS:
        errors.append(f'(4) platform model {p["model"]} has no admission date, or its removal review is more than {PLATFORM_DAYS} days after it')
    inv = (apps.get('models') or {}).get(p['model']) or {}
    if inv.get('segment') and inv['segment'] != 'ML Dev/Test':
        errors.append(f'(4) platform model {p["model"]} is deployed in {inv["segment"]}, beyond ML Dev/Test')
    if p.get('intake') and (not os.path.exists(os.path.join(RECORDS, f"{p['intake']}.yaml"))
                            or yaml.safe_load(open(os.path.join(RECORDS, f"{p['intake']}.yaml"), encoding='utf-8')).get('ai_platform_model') != p['model']):
        errors.append(f'(4) platform model {p["model"]} names intake record {p["intake"]}, which is not filed or submits another model')

# (5) Intake requests with an AI answer.
for path in sorted(glob.glob(os.path.join(RECORDS, '*.yaml'))):
    rec = yaml.safe_load(open(path, encoding='utf-8'))
    answers = rec.get('answers') or {}
    if any(str(answers.get(q, 'None')).split(' [')[0] != 'None' for q in AI_QUESTIONS) and rec.get('ai_use_case') not in ids \
            and rec.get('ai_platform_model') not in platform:
        errors.append(f'(5) intake record {os.path.basename(path)} has an AI answer but maps to no use case or platform model in the inventory')
for u in reg['use_cases']:
    if u.get('intake') in (None, 'pending'):
        continue
    path = os.path.join(RECORDS, f"{u['intake']}.yaml")
    if not os.path.exists(path) or yaml.safe_load(open(path, encoding='utf-8')).get('ai_use_case') != u.get('id'):
        errors.append(f'(5) {u.get("id")} names intake record {u["intake"]}, which is not filed or submits another use case')

# (6) Vendor AI features.
contracts = licenses.get('contracts') or {}
allowed = {h for cat in (rulebase.get('url_categories') or {}).values() for h in cat.get('urls') or []}
for f in disc.get('vendor_features') or []:
    name = f.get('product', '?')
    if f.get('contract') not in contracts:
        errors.append(f'(6) {name} names contract {f.get("contract")}, which the license register does not hold')
    if f.get('state') not in STATES or not f.get('kept_off') or not str(f.get('source', '')).startswith('https://'):
        errors.append(f'(6) {name} lacks a valid state, how it is kept in that state, or its vendor source')
    if f.get('state') == 'inventoried':
        if f.get('use_case') not in ids:
            errors.append(f'(6) {name} is inventoried but names no use case in the inventory')
        continue
    for h in f.get('hosts') or []:
        hits = sorted(a for a in allowed if a == h or a.endswith('.' + h) or a.lstrip('*.') == h)
        if hits:
            errors.append(f'(6) {name}\'s AI feature is {f.get("state")}, yet the rulebase allows its vendor host {", ".join(hits)}')

# (7) AI services in the OpenTofu code.
declared = []
for path in glob.glob(os.path.join(IAC, '**', '*.tf'), recursive=True):
    if '.terraform' in path:
        continue
    for t, n in re.findall(r'^resource\s+"([a-z0-9_]+)"\s+"([A-Za-z0-9_-]+)"', open(path, encoding='utf-8').read(), re.M):
        if t in disc.get('iac_ai_types', []):
            declared.append(f'{os.path.relpath(path, os.path.dirname(IAC)).replace(os.sep, "/")}:{t}.{n}')
iac = disc.get('iac') or {}
for d in declared:
    if iac.get(d) not in models:
        errors.append(f'(7) {d} declares an AI service that maps to no model in the inventory')

# (8) The discovery sweep.
sweeps = sorted(disc.get('sweeps') or [], key=lambda s: day(s['date']))
if not sweeps:
    errors.append('(8) no discovery sweep is recorded')
else:
    last = sweeps[-1]
    if day(last['date']) > clock or (clock - day(last['date'])).days > 92:
        errors.append(f'(8) the last discovery sweep, {last["date"]}, is not within the quarter before the demo clock {clock}')
    for s in sweeps:
        for found in s.get('found') or []:
            if found.get('use_case') not in ids and found.get('disposition') != 'switched off':
                errors.append(f'(8) the {s["date"]} sweep found {found.get("what")}, which was neither inventoried nor switched off')

# (9) Use case to model linkage.
inv = yaml.safe_load(open(os.environ.get('AI_CHECK_APPS', os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml')), encoding='utf-8'))
first, vendor = inv.get('models') or {}, inv.get('vendor_models') or {}
for u in reg['use_cases']:
    links = u.get('runs_on') or {}
    if u.get('status') == 'retired':
        if links:
            errors.append(f'(9) {u["id"]} is retired but still links model versions')
        continue
    if set(links) != set(u.get('models') or []):
        errors.append(f'(9) {u["id"]} links versions for {sorted(links)}, but names models {sorted(u.get("models") or [])}')
    for m, v in links.items():
        if m in first and first[m].get('origin') == 'third-party':
            # A vendor-hosted model registered under GV-4.6.3 runs at its pinned version.
            if str(v) != str(first[m].get('version')):
                errors.append(f'(9) {u["id"]} runs {m} at {v}, but its registration pins {first[m].get("version")}')
        elif m in first:
            if v != 'uncertified' and not re.fullmatch(re.escape(first[m]['assets']) + r'-v\d+', str(v)):
                errors.append(f'(9) {u["id"]} runs {m} at {v}, which is neither uncertified nor a version record of {first[m]["assets"]}')
        elif m in vendor:
            if not v:
                errors.append(f'(9) {u["id"]} names no version for vendor model {m}')
        else:
            errors.append(f'(9) model {m} is in neither the application inventory\'s models nor its vendor models')
for m, rec in first.items():
    want = sorted(u['id'] for u in reg['use_cases'] if u.get('status') != 'retired' and m in (u.get('models') or []))
    if sorted(rec.get('use_cases') or []) != want:
        errors.append(f'(9) the application inventory gives {m} the use cases {sorted(rec.get("use_cases") or [])}, but the register links {want}')

if errors:
    sys.exit('AI use case inventory check failed:\n  ' + '\n  '.join(errors))
print(f'{len(reg["use_cases"])} use cases, {len(models)} models, {len(disc.get("vendor_features") or [])} vendor AI features, '
      f'and {len(declared)} declared AI services match the charter, and the last sweep is current')
