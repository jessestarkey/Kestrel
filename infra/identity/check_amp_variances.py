"""Check the AMP compliance variance register. ID-5.2.2.

The rules:
  (1) Every variance has a sequential ID, a determination the reconciliation defines, the
      run and kind that found it, a finding, a named owner, and a status.
  (2) A closed variance says what closed it and when, never before it was found.
  (3) A variance still open past the threshold is escalated, with the date and either a
      POA&M item or a risk acceptance that exists. An escalation never comes before the
      threshold, so a variance is not pushed out of the team's hands early.
  (4) With --report, every variance a monthly report lists has an entry, so a run's
      findings cannot be dropped between the report and the register.

A date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python infra/identity/check_amp_variances.py [amp-variances.yaml] [--report FILE]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
REPORT = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
if REPORT in args:
    args.remove(REPORT)
reg = yaml.safe_load(open(args[0] if args else os.path.join(HERE, 'amp-variances.yaml'), encoding='utf-8'))
dets = {d['id'] for d in yaml.safe_load(open(os.path.join(HERE, 'amp-reconciliation.yaml'), encoding='utf-8'))['determinations']}
y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
poam = {i['id'] for i in y('tools', 'poam', 'poam.yaml')['items']}
accs = {a['id'] for a in y('tools', 'risk', 'acceptances.yaml')['acceptances']}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
PERSON = re.compile(r"^[A-Z][a-zA-Z'À-ſ-]+( [A-Z][a-zA-Z'À-ſ-]+)+$")
limit = dt.timedelta(days=reg.get('threshold_days', 30))
errors = []


def day(v):
    if v == 'DATE-PENDING':
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return False


items = reg.get('variances') or []
for i, v in enumerate(items, 1):
    vid = v.get('id', '?')
    m = re.match(r'^AMPV-\d{4}-(\d{3})$', str(vid))
    if not m or int(m.group(1)) != i:
        errors.append(f'{vid}: out of sequence, expected number {i:03d}')
    if v.get('determination') not in dets:
        errors.append(f"{vid}: names determination {v.get('determination')}, which the reconciliation lacks")
    if v.get('run') not in ('change', 'monthly') or v.get('kind') not in ('plan-understates', 'plan-overstates', 'drift'):
        errors.append(f'{vid}: run must be change or monthly, and kind plan-understates, plan-overstates, or drift')
    if not v.get('finding'):
        errors.append(f'{vid}: has no finding')
    if not PERSON.match(str(v.get('owner', ''))) or 'Team' in str(v.get('owner')):
        errors.append(f'{vid}: the owner must be a named person')
    found = day(v.get('found'))
    if found is False or (found and found > clock):
        errors.append(f'{vid}: found must be a date on or before the demo clock')
    st = v.get('status')
    if st == 'closed':
        c = day(v.get('closed'))
        if not v.get('remediation') or c is False or (v.get('closed') is None):
            errors.append(f'{vid}: a closed variance says what closed it and when')
        elif c and found and c < found:
            errors.append(f'{vid}: closed before it was found')
    elif st in ('open', 'escalated'):
        overdue = found and clock > found + limit
        esc = v.get('escalated') or {}
        if st == 'escalated':
            ed = day(esc.get('date'))
            if not ed or (found and ed < found + limit) or not (esc.get('poam') in poam or esc.get('acceptance') in accs):
                errors.append(f'{vid}: an escalation is dated after {limit.days} days and names a real POA&M item or acceptance')
        elif overdue:
            errors.append(f'{vid}: open more than {limit.days} days without escalation to the ISSM')
    else:
        errors.append(f'{vid}: status must be open, escalated, or closed')

if REPORT:
    rows = [l.strip().strip('|').split('|') for l in open(REPORT, encoding='utf-8') if re.match(r'^\| AMP-R-\d+ \|', l)]
    have = {(v['determination'], v['finding']) for v in items}
    for r in rows:
        det, finding = r[0].strip(), r[3].strip()
        if (det, finding) not in have:
            errors.append(f'the report lists a variance on {det} the register lacks: {finding}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(items)} AMP variances, {sum(v['status'] != 'closed' for v in items)} open, each within its threshold or escalated")
