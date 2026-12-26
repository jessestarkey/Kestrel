"""Check the VPMP's exception and directive registers. DI-4.8.7 and DI-4.8.8.

The rules, from the DI-4.8 design and VPMP Sections 5 and 6:
  (1) Every deadline exception was requested before its deadline, names a tier the
      VPMP sets, and cites a POA&M item and a risk acceptance. The acceptance is in force
      on the clock's date, is of source kind Vulnerability, and names the exception's
      ticket, so a missed deadline is never carried on a second authority.
  (2) An exception is reviewed within 90 days of its request when its acceptance rates
      High or Very High, and within 180 days otherwise, and never after the acceptance
      expires.
  (3) Every directive names its kind, ticket, received and compliance dates, and only
      assets the inventory holds. An affected directive lists at least one asset, and one
      that affects nothing says not applicable.
  (4) A compliant directive was met on or before its compliance date. An extended one
      names the authority, its new date, and a POA&M item. An open one is not past its
      compliance date on the clock's date.
  (5) Every directive was reported through the CSSP's channel on or after its receipt.
  (6) Every calendar month from the first directive's month to the month before the
      clock's has at least one directive received in it. IAVM notices issue every month,
      so a month with no entry means the register missed one. POAM-2030-024.

Run from the repository root:
  python infra/vpmp/check_records.py [--exceptions F] [--directives F] [--acceptances F] [--as-of YYYY-MM-DD]
"""
import argparse, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import acceptances as A  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--exceptions', default=os.path.join(HERE, 'exceptions.yaml'))
ap.add_argument('--directives', default=os.path.join(HERE, 'directives.yaml'))
ap.add_argument('--acceptances', default=None)
ap.add_argument('--as-of', default=None)
args = ap.parse_args()
on = A.day(args.as_of or json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
tiers = yaml.safe_load(open(os.path.join(HERE, 'tiers.yaml'), encoding='utf-8'))['tiers']
inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
errors = []


def hosts_of(group):
    out = set(h.split('.')[0] for h in ((group or {}).get('hosts') or {}))
    for child in ((group or {}).get('children') or {}).values():
        out |= hosts_of(child)
    return out


inventory = set().union(*(hosts_of(g) for g in inv.values()))

# (1) and (2) Exceptions.
exc = yaml.safe_load(open(args.exceptions, encoding='utf-8'))['exceptions'] or []
ids = [e.get('id') for e in exc]
for e in exc:
    where = e.get('id', '?')
    if ids.count(where) > 1:
        errors.append(f'{where}: the ID is used more than once')
    missing = [k for k in ('ticket', 'cve', 'assets', 'tier', 'deadline', 'acceptance', 'poam', 'requested', 'review_by') if not e.get(k)]
    if missing:
        errors.append(f"{where}: missing {', '.join(missing)}")
        continue
    if e['tier'] not in tiers:
        errors.append(f"{where}: {e['tier']} is not a VPMP tier")
    if A.day(e['requested']) >= A.day(e['deadline']):
        errors.append(f'{where}: an exception must be requested before the deadline it covers')
    if not str(e['poam']).startswith('POAM-'):
        errors.append(f'{where}: a missed deadline also needs a POA&M item')
    for a in e['assets']:
        if a not in inventory:
            errors.append(f'{where}: {a} is not in the inventory')
    acc = A.in_force(e['acceptance'], on, args.acceptances)
    if not acc:
        errors.append(f"{where}: {e['acceptance']} is not a granted acceptance in force on {on}")
        continue
    src = acc.get('source', {})
    if src.get('kind') != 'Vulnerability' or src.get('ref') != e['ticket']:
        errors.append(f"{where}: {e['acceptance']} must be a Vulnerability acceptance for {e['ticket']}")
    limit = 90 if acc.get('rating') in ('High', 'Very High') else 180
    if (A.day(e['review_by']) - A.day(e['requested'])).days > limit:
        errors.append(f"{where}: a {acc.get('rating')} exception is reviewed within {limit} days")
    if A.day(e['review_by']) > A.expires_on(acc):
        errors.append(f"{where}: its review falls after {e['acceptance']} expires")

# (3) to (5) Directives.
KINDS = {'IAVA', 'IAVB', 'IAVT', 'Tasking order'}
STATUSES = {'open', 'compliant', 'extended', 'not applicable'}
dirs = yaml.safe_load(open(args.directives, encoding='utf-8'))['directives'] or []
for d in dirs:
    where = d.get('id', '?')
    missing = [k for k in ('kind', 'title', 'received', 'ticket', 'compliance_date', 'status') if not d.get(k)]
    if missing:
        errors.append(f"{where}: missing {', '.join(missing)}")
        continue
    if d['kind'] not in KINDS:
        errors.append(f"{where}: {d['kind']} is not a directive kind")
    if d['status'] not in STATUSES:
        errors.append(f"{where}: {d['status']} is not a status")
    for a in d.get('assets') or []:
        if a not in inventory:
            errors.append(f'{where}: {a} is not in the inventory')
    if bool(d.get('assets')) == (d['status'] == 'not applicable'):
        errors.append(f'{where}: a directive that affects assets lists them, and one that affects none is not applicable')
    due = A.day(d['compliance_date'])
    if d['status'] == 'compliant' and (not d.get('compliant_on') or A.day(d['compliant_on']) > due):
        errors.append(f'{where}: compliant must mean met on or before {due}')
    if d['status'] == 'extended':
        x = d.get('extension') or {}
        if not (x.get('by') and x.get('until') and str(x.get('poam', '')).startswith('POAM-')) or A.day(x['until']) <= due:
            errors.append(f"{where}: an extension names the directive authority, a later date, and a POA&M item")
        elif on > A.day(x['until']):
            errors.append(f"{where}: past its extended date of {x['until']}")
    if d['status'] == 'open' and on > due:
        errors.append(f'{where}: open past its compliance date of {due}, with no extension')
    reported = [A.day(r) for r in d.get('reported') or []]
    if not reported or min(reported) < A.day(d['received']):
        errors.append(f'{where}: must be reported through the CSSP channel after it is received')

# (6) No calendar month without a directive. POAM-2030-024.
received = sorted(A.day(d['received']) for d in dirs if d.get('received'))
if received:
    seen = {(r.year, r.month) for r in received}
    y, m = received[0].year, received[0].month
    while (y, m) < (on.year, on.month):
        if (y, m) not in seen:
            errors.append(f'{y}-{m:02d}: no directive was received in the month, so the register missed one')
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'VPMP records on {on}: {len(exc)} deadline exceptions, each on an acceptance in force, and {len(dirs)} directives tracked to their own dates')
