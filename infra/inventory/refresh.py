"""Forecast end of support and check each platform's refresh plan. DI-2.3.3.

The rules are in refresh.yaml's header. A fourth rule reads an Assets export: every asset
carries an end-of-support tag, a date or service-managed, since a missing date hides the
asset from this forecast.

A kept_past_support authority is either a risk acceptance, checked through
tools/risk/acceptances.py to be in force, or a CCSD tailoring action. An authority still
marked PENDING is printed as a notice, for the coordinator to file before the batch
closes. Dates come from tools/clock.json unless --as-of is given.

Run from the repository root:
  python infra/inventory/refresh.py [--register refresh.yaml] [--assets export.json] [--as-of YYYY-MM-DD]
"""
import argparse, datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import acceptances as A  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--register', default=os.path.join(HERE, 'refresh.yaml'))
ap.add_argument('--assets', default=os.path.join(HERE, 'fixtures', 'inventory.json'))
ap.add_argument('--acceptances', default=None)
ap.add_argument('--as-of', default=None)
args = ap.parse_args()
on = A.day(args.as_of or json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
doc = yaml.safe_load(open(args.register, encoding='utf-8'))
errors, notices, forecast = [], [], []

for p in doc['platforms']:
    name = p.get('platform', '?')
    eos = A.day(p['end_of_support'])
    lead = p.get('lead_days', doc['lead_days_default'])
    days_left = (eos - on).days
    plan = p.get('refresh')
    kept = p.get('kept_past_support')
    if not p.get('source'):
        errors.append(f'{name}: names no source for its end-of-support date')
    if plan:
        for k in ('to', 'starts', 'completes', 'owner', 'record'):
            if not plan.get(k):
                errors.append(f'{name}: its refresh plan needs {k}')
    # (1) Inside the lead time with no plan.
    if days_left <= lead and not plan:
        errors.append(f'{name}: {days_left} days to end of support, inside its {lead}-day lead time, with no refresh plan')
    # (2) and (3) Running past end of support.
    runs_past = days_left < 0 or (plan and plan.get('completes') and A.day(plan['completes']) > eos)
    if runs_past:
        if not kept:
            errors.append(f'{name}: runs past its end of support on {eos} with nothing authorizing it')
        else:
            by = str(kept.get('by', ''))
            if not kept.get('offsetting') or not kept.get('until'):
                errors.append(f'{name}: staying past support needs its offsetting controls and an end date')
            elif plan and plan.get('completes') and A.day(kept['until']) < A.day(plan['completes']):
                errors.append(f"{name}: its authority ends {kept['until']}, before the refresh completes")
            if by.endswith('-PENDING'):
                notices.append(f'{name}: past support since {eos}, awaiting its risk acceptance ({by})')
            elif re.fullmatch(r'CCSD tailoring action \d+', by):
                pass
            elif not A.in_force(by, on, args.acceptances):
                errors.append(f'{name}: {by} is not a risk acceptance in force on {on}')
            elif on > A.day(kept['until']):
                errors.append(f"{name}: kept past support beyond its end date of {kept['until']}")
    forecast.append((days_left, name, eos, 'planned' if plan else 'no plan needed yet'))

# (4) Every asset carries the tag.
for a in json.load(open(args.assets, encoding='utf-8')):
    v = str(a.get('end-of-support', ''))
    if v != 'service-managed' and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
        errors.append(f"{a.get('name', a.get('id'))}: carries no end-of-support date, so the forecast cannot see it")

for days_left, name, eos, state in sorted(forecast):
    print(f'{eos}  {days_left:>5} days  {name}: {state}')
for n in notices:
    print(f'NOTICE {n}')
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Refresh forecast on {on}: {len(doc['platforms'])} platforms, each planned or authorized where its end of support requires it")
