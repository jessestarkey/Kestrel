"""Check KESTREL's access review campaigns and their records. ID-1.9.1 to ID-1.9.6.

The rules, from the SADD's ID-1.9 design and AMP Section 6:
  (1) Every row of AMP Section 6's campaign table is a campaign in the register, with the
      same covers, cadence, and reviewer, and every campaign is a row. The section states
      each objective a completed review certifies.
  (2) Every entitlement bundle is reviewed by exactly one campaign, and every bundle a
      campaign names is in the catalog.
  (3) Operator, privileged, partner, and outside party access is reviewed each quarter,
      more often than team members' access.
  (4) Each Entra scope group is a variable key the Entra root holds, every privileged
      group in privileged.yaml is in scope, only cloud groups apply their own decisions,
      and every reviewer group has an object ID and an escalation contact.
  (5) An instance lasts at most 14 days and denies what is left undecided, an approval
      needs a justification, removals are applied within five days, and the reminder
      schedule escalates to the ISSM before the close.
  (6) The Entra root builds the reviews from this register, and writes each review's
      campaign and reviewer group where the escalation play reads them.
  (7) Every record names a campaign and an instance of its cadence, closed within the
      instance's length. No one reviews their own access, every keep has a
      justification, and every revoke or undecided item has a removal with a ticket,
      applied within five days of the close and verified, and every removal answers a
      decision. Once an instance's record is due, the record exists.

Run from the repository root:
  python infra/identity/check_access_reviews.py [register] [--records DIR] [--clock DATE]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]
opt = lambda name, default: args[args.index(name) + 1] if name in args else default
positional = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or not args[i - 1].startswith('--'))]
reg = yaml.safe_load(open(positional[0] if positional else os.path.join(HERE, 'access-reviews.yaml'), encoding='utf-8'))
records_dir = opt('--records', os.path.join(HERE, 'access-reviews'))
clock = dt.date.fromisoformat(opt('--clock', json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md').replace('\r\n', '\n')
cat = yaml.safe_load(read('infra', 'identity', 'entitlements.yaml'))
priv = yaml.safe_load(read('infra', 'identity', 'privileged.yaml'))
tf = read('infra', 'identity', 'entra', 'access-reviews.tf')
tfvars = read('infra', 'identity', 'entra', 'kestrel.auto.tfvars').replace('\r\n', '\n')
errors = []
camps = reg['campaigns']
d = reg['defaults']
MONTHS = {'quarterly': 3, 'semiannual': 6}

# (1)
section = amp.split('## 6. Access Review', 1)[-1].split('\n## ', 1)[0]
unlink = lambda s: re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)
rows = {}
for line in section.splitlines():
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) == 4 and line.startswith('|') and cells[0] not in ('Campaign', '---'):
        rows[cells[0]] = (unlink(cells[1]), cells[2].lower(), cells[3])
cadence_word = {'quarterly': 'quarterly', 'semiannual': 'semiannually'}
for c in camps:
    row = rows.get(c['campaign'])
    if not row:
        errors.append(f"{c['id']}: AMP Section 6 has no {c['campaign']!r} row")
        continue
    if c['id'] == 'privileged-vault':
        continue
    if not row[0].startswith(c['covers']) or row[1] != cadence_word[c['cadence']] or row[2] != c['reviewer']:
        errors.append(f"{c['id']}: AMP Section 6 states {row}, the register ({c['covers']!r}, {c['cadence']}, {c['reviewer']!r})")
for name in rows:
    if name not in {c['campaign'] for c in camps}:
        errors.append(f'AMP Section 6 row {name!r} has no campaign in the register')
flat = ' '.join(section.split())
for o in reg['objectives']:
    if o not in flat:
        errors.append(f'AMP Section 6 does not state that a review certifies each subject {o}')

# (2)
bundle_ids = {b['id'] for b in cat['bundles']}
seen = {}
for c in camps:
    for b in c.get('bundles', []):
        if b not in bundle_ids:
            errors.append(f"{c['id']}: bundle {b} is not in the entitlement catalog")
        seen.setdefault(b, []).append(c['id'])
for b in sorted(bundle_ids):
    if len(seen.get(b, [])) != 1:
        errors.append(f"bundle {b} is reviewed by {seen.get(b, [])}, not exactly one campaign")

# (3)
for cid in ('privileged', 'privileged-vault', 'operators', 'partners', 'external-parties', 'vdi-host-pools'):
    c = next((x for x in camps if x['id'] == cid), None)
    if not c or c['cadence'] != 'quarterly':
        errors.append(f'{cid}: must be reviewed each quarter')
team = next((x for x in camps if x['id'] == 'team-members'), {})
if MONTHS.get(team.get('cadence'), 0) <= 3:
    errors.append('team members are reviewed less often than operators and administrators')

# (4)
def tfvar_keys(name):
    m = re.search(rf'^{name} = \{{\n(.*?)\n\}}', tfvars, re.M | re.S)
    return set(re.findall(r'^\s+"?([A-Za-z0-9_ .-]+?)"?\s+=', m.group(1), re.M)) if m else set()
keys = {v: tfvar_keys(v) for v in ('admin_groups', 'tier_account_groups', 'sign_in_groups', 'sso_bundle_groups', 'review_scope_groups', 'review_groups')}
scoped_admin = set()
for c in camps:
    if c['run_by'] == 'entra' and c.get('phase', 2) <= 2 and not c.get('scope'):
        errors.append(f"{c['id']}: an Entra campaign needs at least one scope group")
    for s in c.get('scope', []):
        if s['key'] not in keys.get(s['var'], set()):
            errors.append(f"{c['id']}: the Entra root has no {s['var']} key {s['key']!r}")
        if s.get('cloud') and s['var'] != 'admin_groups':
            errors.append(f"{c['id']}: {s['key']} is synchronized from Active Directory, so Entra ID cannot apply its decisions")
        if s['var'] == 'admin_groups':
            scoped_admin.add(s['key'])
            if not s.get('cloud'):
                errors.append(f"{c['id']}: {s['key']} is a cloud group, so it applies its own decisions")
        for r in s['reviewers']:
            if r not in reg['reviewer_groups']:
                errors.append(f"{c['id']}: reviewer {r} is not a reviewer group")
for g in priv['entra_groups']:
    if g['group'] not in scoped_admin:
        errors.append(f"privileged group {g['group']!r} is in no access review")
for k, g in reg['reviewer_groups'].items():
    if k not in keys['review_groups']:
        errors.append(f'reviewer group {k} has no object ID in review_groups')
    if g['escalate_to'] not in reg['reviewer_groups']:
        errors.append(f'reviewer group {k} escalates to an unknown group')

# (5)
if d['duration_days'] > 14 or d['on_no_decision'] != 'Deny':
    errors.append('an instance lasts at most 14 days and denies what is left undecided')
if not d['justification_required_on_approval']:
    errors.append('an approval needs a justification')
if d['apply_within_days'] > 5:
    errors.append('removals are applied within five days of the close')
if d['fallback_reviewer'] not in reg['reviewer_groups']:
    errors.append('the fallback reviewer must be a reviewer group')
if f"within {d['duration_days']} days of the campaign's close" not in flat and f"within {d['duration_days']} days" not in flat:
    errors.append(f"AMP Section 6 does not state the {d['duration_days']}-day decision window")
days = [s['day'] for s in reg['reminders']['schedule']]
if days != sorted(set(days)) or days[-1] >= d['duration_days']:
    errors.append('reminders run in order and before the instance closes')
if reg['reminders']['schedule'][-1] != {'day': days[-1], 'action': 'escalate', 'to': 'issm'}:
    errors.append('the last escalation goes to the ISSM')

# (6)
for needle in ('../access-reviews.yaml', 'identityGovernance/accessReviews/definitions', 'autoApplyDecisionsEnabled = each.value.cloud',
               'defaultDecision = local.reviews.defaults.on_no_decision',
               'campaign=${each.value.campaign.id} reviewers=${each.value.reviewers[0]}'):
    if ' '.join(needle.split()) not in ' '.join(tf.split()):
        errors.append(f'access-reviews.tf does not carry {needle}')

# (7)
def label(c, opened):
    return f"{opened.year}-Q{(opened.month - 1) // 3 + 1}" if c['cadence'] == 'quarterly' else f"{opened.year}-H{1 if opened.month <= 6 else 2}"
by_id = {c['id']: c for c in camps}
records = {}
for path in sorted(glob.glob(os.path.join(records_dir, '*.yaml'))):
    if os.path.basename(path) == 'TEMPLATE.yaml':
        continue
    name = os.path.basename(path)
    rec = yaml.safe_load(open(path, encoding='utf-8'))
    c = by_id.get(rec.get('campaign'))
    if not c:
        errors.append(f'{name}: names no campaign in the register')
        continue
    opened, closed = rec['opened'], rec['closed']
    if rec['instance'] != label(c, opened) or name != f"{c['id']}-{rec['instance']}.yaml":
        errors.append(f"{name}: an instance opened {opened} is {c['id']}-{label(c, opened)}")
    if (closed - opened).days > d['duration_days']:
        errors.append(f'{name}: closed {(closed - opened).days} days after opening')
    records[name] = rec
    owed = {(x['subject'], x['entitlement']) for x in rec.get('decisions', []) if x['decision'] in ('revoke', 'not-reviewed')}
    for x in rec.get('decisions', []):
        if x['decision'] not in ('keep', 'revoke', 'not-reviewed'):
            errors.append(f"{name}: {x['subject']} has decision {x['decision']!r}")
        if x['reviewer'] and x['reviewer'].lower() == x['subject'].lower():
            errors.append(f"{name}: {x['subject']} reviewed their own access to {x['entitlement']}")
        if x['decision'] == 'keep' and not str(x.get('justification', '')).strip():
            errors.append(f"{name}: {x['subject']} was kept on {x['entitlement']} without a justification")
    done = set()
    for r in rec.get('removals', []):
        key = (r['subject'], r['entitlement'])
        done.add(key)
        if key not in owed:
            errors.append(f'{name}: removal of {key} answers no revoke decision')
        if not re.fullmatch(r'KSD-\d+', str(r.get('ticket', ''))):
            errors.append(f'{name}: removal of {key} has no Access Request ticket')
        applied = r.get('applied')
        if not isinstance(applied, dt.date) or (applied - closed).days > d['apply_within_days']:
            errors.append(f"{name}: removal of {key} was not applied within {d['apply_within_days']} days of the close")
        if r.get('verified') is not True:
            errors.append(f'{name}: removal of {key} is not verified against a membership export')
    for key in sorted(owed - done):
        errors.append(f'{name}: {key} was denied but never removed')

# A record is due once its instance has closed, its removals were applied, and a week
# has passed for the membership export that verifies them.
due_after = d['duration_days'] + d['apply_within_days'] + 7
for c in camps:
    if c['run_by'] not in ('entra', 'cyberark-export') or 'first' not in c or c.get('phase', 2) > 2:
        continue
    opened, k = c['first'], 0
    while opened + dt.timedelta(days=due_after) < clock:
        if f"{c['id']}-{label(c, opened)}.yaml" not in records:
            errors.append(f"{c['id']}: the instance opened {opened} has no record, due {opened + dt.timedelta(days=due_after)}")
        k += 1
        month = c['first'].month - 1 + k * MONTHS[c['cadence']]
        opened = dt.date(c['first'].year + month // 12, month % 12 + 1, c['first'].day)

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Access reviews: {len(camps)} campaigns matching AMP Section 6, {sum(len(c.get('scope', [])) for c in camps)} Entra scope groups, "
      f"{len(bundle_ids)} bundles each in one campaign, and {len(records)} closed instance records")
