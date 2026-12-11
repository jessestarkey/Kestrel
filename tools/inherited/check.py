"""Check the provider authorization register. GV-5.12.1 to GV-5.12.3.

The rules:
  (1) Every provider the SCTM cites for an inherited or hybrid control is in the
      register, so no control is inherited from a provider KESTREL has not checked.
  (2) Every provider's authorization is current on the demo clock: its status is current,
      it has not expired, and the ISSM verified it within the last quarter.
  (3) Every cloud service and service provider the SCTM inherits from has its customer
      responsibility matrix integrated into the SCTM.
  (4) Every open item names the provider, the SABER outcome it blocks, an owner, and a
      date it is needed by. A confirmed item records when and what was confirmed.
  (5) Every outcome an item blocks exists in the Security Implementation Plan.
  (6) An open item past its needed-by date records when its owner chased the provider,
      a follow-up date no more than a quarter ahead, what KESTREL does meanwhile, and the
      fallback if the provider says no.

Run from the repository root: python tools/inherited/check.py [path-to-register]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sctm'))
from dispositions import PROVIDERS, INHERITED  # noqa: E402

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'providers.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
known = {o['id'] for o in deps['outcomes']} | set(deps['activities'])
QUARTER = dt.timedelta(days=92)
errors = []


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


cited = {}
for control, (provs, _) in INHERITED.items():
    for p in provs:
        cited.setdefault(p, []).append(control)
providers = reg['providers']
for p in set(PROVIDERS) | set(cited):
    if p not in providers:
        errors.append(f'{p}: the SCTM inherits from it, but it is not in the register')

for pid, p in providers.items():
    if p.get('status') != 'current':
        errors.append(f'{pid}: its authorization is not current')
    if p.get('expires') and day(p['expires']) <= clock:
        errors.append(f'{pid}: its authorization expired on {p["expires"]}')
    if not p.get('last_verified') or clock - day(p['last_verified']) > QUARTER:
        errors.append(f'{pid}: not verified in the last quarter')
    elif day(p['last_verified']) > clock:
        errors.append(f'{pid}: verified after the demo clock')
    if pid in cited and p.get('kind') in ('cloud service', 'service provider'):
        crm = p.get('crm') or {}
        if not crm.get('integrated'):
            errors.append(f'{pid}: its customer responsibility matrix is not integrated into the SCTM')
    if not p.get('evidence'):
        errors.append(f'{pid}: names no evidence of its authorization')

for item in reg['open_items']:
    iid = item['id']
    if item['provider'] not in providers:
        errors.append(f'{iid}: names a provider not in the register')
    if item.get('blocks') not in known:
        errors.append(f'{iid}: blocks {item.get("blocks")}, which is not in the Security Implementation Plan')
    if item['status'] == 'open' and not (item.get('owner') and item.get('needed_by')):
        errors.append(f'{iid}: an open item needs an owner and a date it is needed by')
    if item['status'] == 'confirmed' and not (item.get('resolved') and item.get('result')):
        errors.append(f'{iid}: a confirmed item records when and what was confirmed')
    if item['status'] == 'open' and item.get('needed_by') and day(item['needed_by']) < clock:
        missing = [f for f in ('chased', 'follow_up', 'interim', 'fallback') if not item.get(f)]
        if missing:
            errors.append(f'{iid}: overdue since {item["needed_by"]} and records no {", ".join(missing)}')
        elif day(item['chased']) > clock:
            errors.append(f'{iid}: chased after the demo clock')
        elif not clock < day(item['follow_up']) <= clock + QUARTER:
            errors.append(f'{iid}: its follow-up date must fall within the next quarter')
    if item['status'] not in ('open', 'confirmed', 'refused'):
        errors.append(f'{iid}: status must be open, confirmed, or refused')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
n = sum(len(v) for v in cited.values())
openn = sum(i['status'] == 'open' for i in reg['open_items'])
late = sum(i['status'] == 'open' and day(i['needed_by']) < clock for i in reg['open_items'])
print(f"{len(providers)} providers current as of {clock}, covering {n} inherited control citations, "
      f"{len(reg['open_items'])} provider items ({openn} open, {late} overdue with a follow-up and fallback)")
