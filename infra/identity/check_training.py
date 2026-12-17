"""Check the training register. GV-2.3.1, GV-2.3.3, and GV-2.3.4.

The rules:
  (1) DoD delivers the baseline courses KESTREL does not write, each is due before the
      account and every year, and together they teach the AT-2(2), AT-2(3), and AT-2(4)
      topics. KESTREL's own briefing teaches where to report.
  (2) Every entitlement bundle has a role-based curriculum or a stated reason for none,
      never both, and every privileged tier in the role catalog has a curriculum.
  (3) Privileged and security roles carry DoDM 8140.03 qualification.
  (4) Every curriculum is due before its role, every year, and is ready by the phase its
      first bundle is filled.
  (5) Only statuses in the marking taxonomy are exempt from the baseline.
  (6) Completion records are kept as long as the DMP keeps the access requests they gate.
  (7) A lapse suspends with no grace period, a Tier 0 lapse goes to the Tier 0
      administrators, enrollment runs the gate, and the enforcement playbook restores only
      accounts on training hold.
  (8) The privacy charter's role-based privacy training is a curriculum here, and an
      Access Request needs training complete.
  (9) The training procedures state every course, curriculum, and reminder window, and
      the reminder channel has its delivery record.

Run from the repository root: python infra/identity/check_training.py [training.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
ent = yaml.safe_load(read('infra', 'identity', 'entitlements.yaml'))
roles = yaml.safe_load(read('infra', 'identity', 'roles.yaml'))
enr = yaml.safe_load(read('infra', 'identity', 'enrollment.yaml'))
dmp = yaml.safe_load(read('tools', 'dmp', 'dmp.yaml'))
charter = read('tools', 'github', 'wiki', 'Privacy-Program-Charter-and-Policy.md')
proc = ' '.join(read('tools', 'github', 'wiki', 'Security-Awareness-and-Training-Procedures.md').split())
errors = []

# (1)
AT2 = {'insider threat indicators', 'social engineering', 'social mining', 'suspicious communications', 'anomalous system behavior'}
taught = set()
for c in reg['courses']:
    if c['delivered_by'] == 'DoD':
        taught |= set(c['topics'])
        if 'owner' in c:
            errors.append(f"{c['id']}: DoD writes this course, so KESTREL owns no content in it")
        if c['before'] != 'account':
            errors.append(f"{c['id']}: a DoD baseline course is complete before the account is enabled")
    elif c['delivered_by'] == 'KESTREL':
        if not any('report' in t for t in c['topics']):
            errors.append(f"{c['id']}: KESTREL's briefing teaches where to report")
    else:
        errors.append(f"{c['id']}: delivered by DoD or KESTREL, not {c['delivered_by']}")
    if c['cycle_months'] > 12:
        errors.append(f"{c['id']}: the baseline is repeated every year")
for t in sorted(AT2 - taught):
    errors.append(f'courses: no DoD baseline course teaches {t}')

# (2)
bundles = {b['id']: b for b in ent['bundles']}
covered = {b for c in reg['curricula'] for b in c['applies_to'].get('bundles', [])}
exempt = {e['bundle'] for e in reg['baseline_only']}
for b in sorted(covered | exempt):
    if b not in bundles:
        errors.append(f'{b}: not a bundle in entitlements.yaml')
for b in sorted(bundles):
    if b not in covered and b not in exempt:
        errors.append(f'{b}: has no role-based curriculum and no reason for none')
    if b in covered and b in exempt:
        errors.append(f'{b}: has a curriculum, so it cannot also be baseline only')
tiers = {g['tier'] for g in roles['groups']}
have_tiers = {t for c in reg['curricula'] for t in c['applies_to'].get('privileged_tiers', [])}
for t in sorted(tiers - have_tiers):
    errors.append(f'privileged tier {t} has no role-based curriculum')

# (3)
qualified = [c['applies_to'] for c in reg['curricula'] if c['dcwf']]
for t in sorted(tiers):
    if not any(t in a.get('privileged_tiers', []) for a in qualified):
        errors.append(f'privileged tier {t}: needs a curriculum with DoDM 8140.03 qualification')
if not any('security-analyst' in a.get('bundles', []) for a in qualified):
    errors.append('security-analyst: the Security Team needs a curriculum with DoDM 8140.03 qualification')

# (4)
for c in reg['curricula']:
    if c['before'] != 'role' or c['cycle_months'] > 12:
        errors.append(f"{c['id']}: a curriculum is complete before the role and repeated every year")
    first = min([bundles[b].get('phase', 1) for b in c['applies_to'].get('bundles', []) if b in bundles] +
                ([1] if c['applies_to'].get('privileged_tiers') else []) or [1])
    if c['ready_by_phase'] > first:
        errors.append(f"{c['id']}: ready in Phase {c['ready_by_phase']}, after its first role is filled in Phase {first}")
    if not c.get('owner') or not c.get('content'):
        errors.append(f"{c['id']}: a curriculum names its owner and content")

# (5)
statuses = {s['id'] for s in enr['marking']['statuses']}
for e in reg['baseline_exempt']:
    if e['status'] not in statuses:
        errors.append(f"baseline_exempt: {e['status']} is not a status in the marking taxonomy")
    if e['status'] in ('government', 'performer'):
        errors.append(f"baseline_exempt: {e['status']} staff always take the baseline")

# (6)
r = reg['records']['retention']
row = next((x for x in dmp['retention'] if x['row'] == r['dmp_row']), {'classes': []})
if not any(c['what'] == r['what'] for c in row['classes']):
    errors.append(f"records: the DMP's row {r['dmp_row']} has no class {r['what']!r}")
if reg['records']['verified_by'] != ent['provisioner']:
    errors.append("records: completions are verified by the entitlement catalog's provisioner")

# (7)
e = reg['enforcement']
if e['grace_days'] != 0 or e['tier0'] != 'task' or e['runs'] != 'daily':
    errors.append('enforcement: a lapse suspends daily with no grace, and a Tier 0 lapse is a Tier 0 task')
gatebook = read('infra', 'ansible', e['gates']['account'])
if 'training_status.py' not in gatebook or '--gate' not in gatebook:
    errors.append(f"enforcement: {e['gates']['account']} does not run the training gate")
if e['gates']['account'] != enr['provisioning']['playbook']:
    errors.append("enforcement: the account gate must be enrollment.yaml's provisioning playbook")
if e['gates']['role'] != ent['request']['request_type']:
    errors.append("enforcement: the role gate must be the entitlement catalog's Access Request")
book = read('infra', 'ansible', e['playbook'])
if 'enforcement.hold_stamp' not in book or 'OU=(Tier 0|Disabled)' not in book or e['decider'] not in book:
    errors.append(f"enforcement: {e['playbook']} must run the decider, stamp the hold, and skip Tier 0 and departed accounts")

# (8)
priv = next((c for c in reg['curricula'] if c['id'] == 'privacy-handling'), None)
if not priv or not {'imagery-analyst', 'data-engineer', 'it-operations', 'security-analyst'} <= set(priv['applies_to'].get('bundles', [])):
    errors.append("privacy-handling: covers the analysts, Data Team stewards, service desk, and Security Team the privacy charter names")
if 'role-based privacy training' not in charter:
    errors.append('the privacy charter no longer names role-based privacy training')
if 'Training complete' not in ent['request']['prerequisites']:
    errors.append('an Access Request needs training complete')

# (9)
for c in reg['courses'] + reg['curricula']:
    if c['title'] not in proc:
        errors.append(f"the training procedures do not name {c['title']}")
for d in reg['notices']['remind_days_before']:
    if f'{d} days' not in proc:
        errors.append(f'the training procedures do not state the {d}-day reminder')
if not os.path.exists(os.path.join(ROOT, reg['notices']['delivery'])):
    errors.append(f"notices: {reg['notices']['delivery']} is missing")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Training: {len(reg['courses'])} baseline courses, {len(reg['curricula'])} role-based curricula covering "
      f"{len(covered)} bundles and {len(have_tiers)} privileged tiers, enforced daily")
