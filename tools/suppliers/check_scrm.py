"""Check the Supply Chain Risk Management Plan against its record. GV-3.5.1 to GV-3.5.3.

The rules:
  (1) Section 1's team table names the positions the record lists, and no others.
  (2) Every activity a section or appendix entry traces is in the SIP, and every GV-3
      activity of Phase 2 or earlier is traced, so the plan consolidates all of them.
  (3) The plan is marked as the record says, and says where it is stored and that staff
      outside the security organization get an extract.
  (4) The ISSM and the PMO ISSE review it and the Configuration Control Board approves
      it, as the record says. Every extract recipient's extract exists, and the full
      plan goes only to the SCRM team, the Security Team, and the contracting officer.
  (5) The next review falls within the cadence of the approval, and has not passed.
  (6) Every trigger event names a disposition and a reason, and was decided within the
      window, or by the first draft for an event before it. Every supplier the register
      records under a new parent has a trigger event.

A date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/suppliers/check_scrm.py [scrm.yaml] [plan.md]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None, None]
rec = yaml.safe_load(open(args[0] or os.path.join(HERE, 'scrm.yaml'), encoding='utf-8'))
plan = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Supply-Chain-Risk-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['activities']
suppliers = yaml.safe_load(open(os.path.join(HERE, 'suppliers.yaml'), encoding='utf-8'))['suppliers']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
PENDING = 'DATE-PENDING'
FULL = {'SCRM team', 'Security Team', 'contracting officer'}
errors = []


def day(v):
    if v == PENDING:
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return False


def section(title):
    m = re.search(rf'^## {re.escape(title)}\n(.*?)(?=^## |\Z)', plan, re.M | re.S)
    return m.group(1) if m else ''


# (1) The team.
s1 = section('1. SCRM Team and Roles')
rows = [l.split('|')[1].strip() for l in s1.split('**What the team leads.**')[0].splitlines()
        if l.startswith('|') and not l.startswith('|---') and 'Position' not in l]
named = [re.sub(r', Program Office$', '', r) for r in rows]
want = [t[0].upper() + t[1:] for t in rec.get('team') or []]
if named != want:
    errors.append(f'Section 1: the team table names {named}, but the record lists {want}')

# (2) Traces.
traced = set()
# A section's trace line, or an appendix entry's reference, both count.
for m in re.finditer(r'^\*Traces to ([^*]+)\*|\*\((GV-[^)]+)\)\*', plan, re.M):
    for a, b in re.findall(r'(GV-\d+\.\d+\.\d+)(?: to (GV-\d+\.\d+\.\d+))?', m.group(1) or m.group(2)):
        traced.add(a)
        if b:
            pre, lo, hi = a.rsplit('.', 1)[0], int(a.rsplit('.', 1)[1]), int(b.rsplit('.', 1)[1])
            traced |= {f'{pre}.{i}' for i in range(lo, hi + 1)}
for a in sorted(traced - set(deps)):
    errors.append(f'the plan traces {a}, which the SIP lacks')
for a, v in sorted(deps.items()):
    if a.startswith('GV-3.') and v['phase'] <= 2 and a not in traced:
        errors.append(f'{a}: a Phase {v["phase"]} supply chain activity no section of the plan traces')

# (3) Marking and storage.
h = rec.get('handling') or {}
if f"| Classification / Handling | {h.get('marking')} |" not in plan:
    errors.append(f"Document Control: must mark the plan {h.get('marking')}")
if '**Marking and storage.**' not in s1 or 'procedural extract' not in s1:
    errors.append('Section 1: say how the plan is marked and stored, and that staff outside the security organization get an extract')

# (4) Review, approval, and distribution.
appr = section('Approval')
r = rec.get('review') or {}
for who in r.get('reviewers') or []:
    if who not in appr.split('**Approved By:**')[0]:
        errors.append(f'Approval: {who} is a reviewer the record names, but the page does not')
if r.get('approver') not in appr:
    errors.append(f"Approval: the {r.get('approver')} approves the plan, but the page does not say so")
if day(r.get('approved')) is False:
    errors.append('review: the approval date is not a date')
for dst in rec.get('distribution') or []:
    if dst.get('copy') == 'full' and dst.get('recipient') not in FULL:
        errors.append(f"distribution: {dst.get('recipient')} is outside the security organization and gets an extract, not the plan")
    if dst.get('copy') == 'extract' and not os.path.exists(os.path.join(ROOT, str(dst.get('extract')))):
        errors.append(f"distribution: the extract for {dst.get('recipient')} does not exist")
    if dst.get('copy') not in ('full', 'extract'):
        errors.append(f"distribution: {dst.get('recipient')} must get the full plan or an extract")

# (5) The next review.
approved = day(r.get('approved'))
if approved and clock > approved + dt.timedelta(days=rec.get('cadence_days', 365)):
    errors.append(f"review: the annual review was due by {approved + dt.timedelta(days=rec['cadence_days'])}")

# (6) Trigger events.
first = day(rec.get('first_draft'))
win = dt.timedelta(days=rec.get('trigger_window_days', 30))
for e in rec.get('events') or []:
    eid = e.get('id', '?')
    if e.get('disposition') not in ('revised', 'no change') or not e.get('reason'):
        errors.append(f'{eid}: needs a disposition of revised or no change, and a reason')
    d, dec = day(e.get('date')), day(e.get('decided'))
    if d is False or dec is False or (d is None and e.get('date') != PENDING):
        errors.append(f'{eid}: needs an event date and a decision date')
    elif d and dec:
        limit = first if first and d < first else d + win
        if dec > limit or dec < d or dec > clock:
            errors.append(f'{eid}: decided {dec}, outside its window, which closed {limit}')
    elif d and d + win < clock:
        errors.append(f'{eid}: still pending a decision more than {win.days} days after the event')
    if e.get('supplier') and e['supplier'] not in suppliers:
        errors.append(f"{eid}: names supplier {e['supplier']}, which the register lacks")
covered = {e.get('supplier') for e in rec.get('events') or []}
for sid, s in suppliers.items():
    if s.get('parent') and sid not in covered:
        errors.append(f'{sid}: the register records a new parent, {s["parent"]}, with no trigger event')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"SCRM plan: {len(want)} team positions, {len(traced)} traced activities, "
      f"{len(rec.get('distribution') or [])} recipients, and {len(rec.get('events') or [])} trigger events decided")
