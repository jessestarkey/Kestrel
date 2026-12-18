"""Check the backup coverage strategy: its gap analysis and its review. RC-1.1.2 and RC-1.1.3.

The rules:
  (1) The baseline defines the three execution workstreams and rebuilt, and every
      system names one of them.
  (2) A system in place shows how its workstream protects it. A supported system has a
      Veeam job. An unsupported system has an export, a non-Veeam job, or a setting the
      baseline verifies. An OT/legacy system has an export. A rebuilt system's mechanism
      is a rebuild from code.
  (3) Every strategy gap names the asset, its recovery objective, the workstreams it was checked against, a
      finding, an owner from the board's teams, and a disposition of protect, accept, or
      retire with a plan. A protect names the workstream that takes it on. Its due date
      has not passed, and the baseline does not already protect the asset.
  (4) The review is annual, names its triggers, and has a next date the clock has not
      passed and that is no more than 15 months ahead. Its fingerprint matches the
      systems, the strategy gaps, and the recovery points, so a trigger cannot fire
      without a revision.
  (5) The policy standard, the jobs, and the exports name the baseline's version.
  (6) The Contingency Plan's Section 1 states the version and lists every strategy gap.

Run from the repository root: python infra/backup/check_strategy.py [coverage.yaml]
Print the current fingerprint with: python infra/backup/check_strategy.py fingerprint
"""
import datetime, hashlib, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
args = sys.argv[1:]
show = bool(args) and args[0] == 'fingerprint'
if show:
    args = args[1:]
load = lambda p: yaml.safe_load(open(p, encoding='utf-8'))
base = load(args[0] if args else os.path.join(HERE, 'coverage.yaml'))
# The test points these at edited copies.
jobs = load(os.environ.get('BACKUP_JOBS') or os.path.join(HERE, 'jobs.yaml'))
exports = load(os.environ.get('BACKUP_EXPORTS') or os.path.join(HERE, 'exports.yaml'))
policies = load(os.environ.get('BACKUP_POLICIES') or os.path.join(HERE, 'policies.yaml'))
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
bia = load(os.path.join(INFRA, 'inventory', 'business-impact.yaml'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TEAMS = {'Platform Team', 'Platform Team (Tier 0 administrators)', 'Security Team', 'Security Team (ISSM)', 'Program Office',
         'Program Office (PMO ISSE)', 'IT Operations', 'Fleet Operations', 'Data Team'}
WORKSTREAMS = {'supported', 'unsupported', 'ot-legacy', 'rebuilt'}
systems = base.get('systems') or []
gaps = base.get('strategy_gaps') or []
review = base.get('review') or {}


def fingerprint():
    rows = sorted([s['name'], s.get('recovery_objective'), s.get('frequency'), s.get('status'), s.get('workstream')] for s in systems)
    rpo = sorted((str(k), v.get('rpo')) for k, v in (bia.get('objectives') or {}).items())
    open_gaps = sorted([g.get('id'), g.get('asset'), g.get('disposition')] for g in gaps)
    blob = json.dumps([rows, rpo, open_gaps], sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


if show:
    print(fingerprint())
    sys.exit(0)
errors = []

# (1) Workstreams.
if set(base.get('workstreams') or {}) != WORKSTREAMS:
    errors.append(f"the baseline must define the workstreams {sorted(WORKSTREAMS)}, not {sorted(base.get('workstreams') or {})}")
for s in systems:
    if s.get('workstream') not in WORKSTREAMS:
        errors.append(f"{s['name']}: workstream {s.get('workstream')!r} is not supported, unsupported, ot-legacy, or rebuilt")

# (2) How each system in place is protected.
veeam = {j['system'] for j in jobs.get('jobs') or [] if j['platform'] == 'veeam'}
other = {j['system'] for j in jobs.get('jobs') or [] if j['platform'] != 'veeam'}
exported = {e['system'] for e in exports.get('exports') or []}
for s in systems:
    if s.get('status') != 'in-place':
        continue
    w, n = s.get('workstream'), s['name']
    if w == 'supported' and n not in veeam:
        errors.append(f'{n}: in the supported workstream and in place, but no Veeam job protects it')
    elif w == 'unsupported' and not (n in exported or n in other or s.get('verify')):
        errors.append(f'{n}: in the unsupported workstream and in place, but no export, job, or verified setting protects it')
    elif w == 'ot-legacy' and n not in exported:
        errors.append(f'{n}: in the OT/legacy workstream and in place, but no export protects it')
    elif w == 'rebuilt' and not str(s.get('mechanism', '')).startswith('Rebuilt from code'):
        errors.append(f'{n}: marked rebuilt, but its mechanism is not a rebuild from code')

# (3) Strategy gaps.
names = {s['name'] for s in systems}
ids = [g.get('id') for g in gaps]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: two strategy gaps share the id')
for g in gaps:
    gid = g.get('id', '?')
    if not re.fullmatch(r'SG-\d{3}', str(gid)):
        errors.append(f'{gid}: a strategy gap id is SG- and three digits')
    for f in ('asset', 'finding', 'plan'):
        if not str(g.get(f) or '').strip():
            errors.append(f'{gid}: names no {f}')
    if str(g.get('recovery_objective')) not in {str(k) for k in bia.get('objectives') or {}}:
        errors.append(f"{gid}: recovery objective {g.get('recovery_objective')!r} is not one the business impact analysis sets")
    considered = set(g.get('considered') or [])
    if len(considered) < 2 or not considered <= WORKSTREAMS:
        errors.append(f'{gid}: must be checked against at least two workstreams, each one the baseline defines')
    if g.get('owner') not in TEAMS:
        errors.append(f"{gid}: owner {g.get('owner')!r} is not a team the board lists")
    d = g.get('disposition')
    if d not in ('protect', 'accept', 'retire'):
        errors.append(f'{gid}: disposition {d!r} is not protect, accept, or retire')
    if d == 'protect' and g.get('workstream') not in WORKSTREAMS - {'rebuilt'}:
        errors.append(f'{gid}: a protect names the workstream that takes the asset on')
    try:
        due = datetime.date.fromisoformat(str(g.get('due')))
        if due < clock:
            errors.append(f'{gid}: was due {due} and is still open')
    except ValueError:
        errors.append(f"{gid}: due {g.get('due')!r} is not a date")
    if g.get('asset') in names:
        errors.append(f"{gid}: {g.get('asset')} is already a system in the baseline, so it is not a strategy gap")

# (4) The review.
if review.get('cycle') != 'Periodic (Annual)':
    errors.append('the baseline is reviewed on a Periodic (Annual) cycle')
if review.get('owner') not in TEAMS:
    errors.append(f"the review's owner {review.get('owner')!r} is not a team the board lists")
if review.get('reviewed') != 'DATE-PENDING':
    try:
        datetime.date.fromisoformat(str(review.get('reviewed')))
    except ValueError:
        errors.append(f"the review date {review.get('reviewed')!r} is not a date")
try:
    nxt = datetime.date.fromisoformat(str(review.get('next_due')))
    if nxt < clock:
        errors.append(f'the next review was due {nxt}')
    elif (nxt - clock).days > 456:
        errors.append(f'the next review on {nxt} is more than 15 months away, so the annual cycle is skipped')
except ValueError:
    errors.append(f"the next review {review.get('next_due')!r} is not a date")
triggers = ' '.join(review.get('triggers') or []).lower()
for word in ('added', 'retired', 'tier', 'recovery point'):
    if word not in triggers:
        errors.append(f'the review names no trigger for a system {word}' if word in ('added', 'retired') else f'the review names no trigger for a change of {word}')
fp = fingerprint()
if review.get('fingerprint') != fp:
    errors.append(f"the baseline changed since its last revision: raise its version, reissue it, and set the fingerprint to {fp}")

# (5) Reissue.
version = str(review.get('version', ''))
for label, doc in (('policies.yaml', policies), ('jobs.yaml', jobs), ('exports.yaml', exports)):
    if str(doc.get('baseline_version')) != version:
        errors.append(f'{label}: built against baseline version {doc.get("baseline_version")!r}, not the current {version!r}')

# (6) The Contingency Plan.
sec1 = re.search(r'^## 1\. Essential Functions.*?(?=^## )', cp, re.M | re.S)
text = sec1.group(0) if sec1 else ''
if f'version {version}' not in text:
    errors.append(f"the Contingency Plan's Section 1 does not state baseline version {version}")
for g in gaps:
    if f"`{g.get('id')}`" not in text:
        errors.append(f"the Contingency Plan's Section 1 does not list strategy gap {g.get('id')}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {w: sum(1 for s in systems if s.get('workstream') == w) for w in sorted(WORKSTREAMS)}
print(f"{len(systems)} systems across the workstreams ({', '.join(f'{v} {k}' for k, v in count.items())}), "
      f"{len(gaps)} strategy gaps each with an owner and a disposition, and baseline version {version} reissued to the policies, jobs, and exports")
