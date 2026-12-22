"""Check fleet fixes against VPMP Section 4's gates. DI-4.8.5.

The rules:
  (1) Every fix is for a connected class in the OT device register, in a tier the
      remediation tiers define, with a known state and a unique ID.
  (2) From validated on, the manufacturer's validation is filed and names the model and
      the configuration KESTREL runs.
  (3) From trialed on, the trial passed on a registered bench device of the same class,
      or on the simulator for a class with no spare.
  (4) From scheduled on, the window falls on a day of the zone model's maintenance
      window. An urgent tier's window is within 30 days of the validated release, and any
      other fix waits for the first window of a baseline month.
  (5) A loaded fix records every post-window check that applies to its class as passed,
      and a rolled-back fix records the check that failed.
  (6) A fix to datalink crypto module firmware carries a FIPS 140-3 certificate number.
  (7) The post-window checks are VPMP Section 4's, and the patch rings leave the fleet to
      Section 4.

Run from the repository root: python infra/vpmp/check_fleet.py [fleet-patches.yaml]
"""
import datetime, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'fleet-patches.yaml'), encoding='utf-8'))
otd = load('infra', 'identity', 'ot-devices.yaml')
zones = load('infra', 'network', 'ot-zones.yaml')
tiers = load('infra', 'vpmp', 'tiers.yaml')
rings = load('infra', 'vpmp', 'rings.yaml')
vpmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
STATES = ['validated', 'trialed', 'scheduled', 'loaded', 'rolled-back']
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
errors = []


def date(v):
    """A real date, or None for a placeholder the board fills."""
    if isinstance(v, datetime.date):
        return v
    try:
        return datetime.date.fromisoformat(str(v))
    except ValueError:
        return None


classes = {c['class']: c for c in otd['classes'] if not c.get('excluded') and c.get('connected') is not False}
bench = {d['id']: d['class'] for d in otd['devices']}
tier_names = set(tiers['tiers'])
sched = zones['schedules'].get(reg.get('window'), {}).get('weekly', {})
window_days = {DAYS.index(d.lower()) for d in sched}
checks = {c['id']: c for c in reg['post_window_checks']}
ids = [p['id'] for p in reg['patches']]
if len(ids) != len(set(ids)):
    errors.append('every fix has its own ID')
if not window_days:
    errors.append(f"the window {reg.get('window')!r} is not a schedule the zone model defines")

for p in reg['patches']:
    i, st = p['id'], p.get('status')
    # (1)
    if p.get('class') not in classes:
        errors.append(f"{i}: {p.get('class')} is not a connected fleet class")
    if p.get('tier') not in tier_names:
        errors.append(f"{i}: tier {p.get('tier')} is not a remediation tier")
    if st not in STATES:
        errors.append(f'{i}: state {st!r} is not one of {STATES}')
        continue
    n = STATES.index(st)
    # (2)
    v = p.get('validation') or {}
    if not v.get('model') or not v.get('configuration') or not os.path.exists(os.path.join(ROOT, v.get('record', ''))):
        errors.append(f'{i}: the manufacturer\'s validation must be filed and name the model and configuration')
    # (3)
    if n >= 1:
        t = p.get('trial') or {}
        on_spare = bench.get(t.get('device')) == p.get('class')
        no_spare = p.get('class') not in set(bench.values())
        if t.get('result') != 'passed' or not (on_spare or (no_spare and t.get('simulator'))):
            errors.append(f'{i}: the trial must pass on a spare of its class on the bench, or the simulator where there is none')
    # (4)
    if n >= 2:
        w, rel = date(p.get('window')), date(p.get('released'))
        if not w or w.weekday() not in window_days:
            errors.append(f"{i}: window {p.get('window')} is not a day of the maintenance window")
        elif p.get('tier') in reg['urgent_tiers']:
            if not rel or (w - rel).days > reg['urgent_days']:
                errors.append(f"{i}: an urgent fix loads within {reg['urgent_days']} days of the validated release")
        elif w.month not in reg['baseline_months'] or w.day > 7:
            errors.append(f'{i}: a non-urgent fix waits for the first window of a baseline month')
    # (5)
    need = [c for c, x in checks.items() if x['applies_to'] == 'all' or p.get('class') in x['applies_to']]
    done = p.get('checks') or {}
    if st == 'loaded' and any(done.get(c) != 'passed' for c in need):
        errors.append(f'{i}: a loaded fix records every post-window check as passed: {need}')
    if st == 'rolled-back' and not any(done.get(c) == 'failed' for c in need):
        errors.append(f'{i}: a rolled-back fix records the check that failed')
    # (6)
    if p.get('class') == 'Command and payload datalinks' and 'crypto' in str(p.get('fix', '')).lower() and not re.search(r'\b\d{4,5}\b', str(p.get('fips_140_3', ''))):
        errors.append(f'{i}: datalink crypto module firmware must carry its FIPS 140-3 certificate number')

# (7)
sec4 = re.search(r'^## 4\. .*?(?=^## |\Z)', vpmp, re.S | re.M)
sec4 = sec4.group(0) if sec4 else ''
for c in checks.values():
    if f"- {c['does']}" not in sec4:
        errors.append(f"{c['id']}: VPMP Section 4 does not list it as a check before the window closes")
if not any('Fleet' in str(x.get('what')) and 'Section 4' in str(x.get('by')) for x in rings.get('other_paths') or []):
    errors.append('the patch rings must leave fleet equipment to VPMP Section 4')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['patches'])} fleet fixes held to manufacturer validation, a spare trial, the maintenance window, and {len(checks)} post-window checks")
