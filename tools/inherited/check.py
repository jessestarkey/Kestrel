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
  (7) Every provider KESTREL inherits from, other than a policy source, and every
      interconnection agreement that names another AO, has reciprocity terms. Each
      entry names the authority, an instrument that exists, what each side accepts,
      the conditions each imposes, and how a change reaches each side, and records
      when the terms were confirmed. A joint entry gives notice before a change takes
      effect on either side. GV-5.12.4.

Run from the repository root: python tools/inherited/check.py [path-to-register]
"""
import datetime as dt, json, os, re, sys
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

# (7) Reciprocity and joint authorization terms.
agreements = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'interconnections', 'agreements.yaml'), encoding='utf-8'))['agreements']
numbers = {a['number'] for a in agreements.values()}
terms = reg.get('reciprocity') or []
covered = {t.get('provider') for t in terms}
for pid, p in providers.items():
    if p.get('kind') != 'policy' and pid in cited and pid not in covered:
        errors.append(f'{pid}: KESTREL inherits from it, and no reciprocity terms record what the AO accepts')
for aid, a in agreements.items():
    if re.search(r'\bAO\b', a['party']) and not any(t.get('kind') == 'joint' and a['number'] in str(t.get('instrument')) for t in terms):
        errors.append(f"{aid}: its agreement names another AO, and no joint terms cite {a['number']}")
for t in terms:
    tid = t.get('id')
    if t.get('provider') and t['provider'] not in providers:
        errors.append(f'{tid}: names a provider not in the register')
    if t.get('kind') not in ('reciprocity', 'joint'):
        errors.append(f'{tid}: kind must be reciprocity or joint')
    missing = [f for f in ('authority', 'instrument', 'kestrel_accepts', 'they_accept', 'recorded') if not t.get(f)]
    cond, path = t.get('conditions') or {}, t.get('change_path') or {}
    missing += [f'conditions.{s}' for s in ('kestrel_ao', 'other') if not cond.get(s)]
    missing += [f'change_path.{s}' for s in ('from_them', 'to_them') if not path.get(s)]
    if missing:
        errors.append(f"{tid}: records no {', '.join(missing)}")
    for n in re.findall(r'KESTREL-[A-Z]+-\d{4}-\d{2}', str(t.get('instrument'))):
        if n not in numbers:
            errors.append(f'{tid}: cites {n}, which is not in the interconnection agreement register')
    if t.get('kind') == 'joint' and (not isinstance(t.get('notice_days'), int) or t['notice_days'] < 1 or str(path.get('to_them', '')).startswith('None')):
        errors.append(f'{tid}: joint terms give notice before a change takes effect on either side')
    rec = str(t.get('recorded', ''))
    if rec != 'DATE-PENDING' and (not re.fullmatch(r'\d{4}-\d{2}-\d{2}', rec) or day(rec) > clock):
        errors.append(f'{tid}: recorded must be a date on or before the demo clock')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
n = sum(len(v) for v in cited.values())
openn = sum(i['status'] == 'open' for i in reg['open_items'])
late = sum(i['status'] == 'open' and day(i['needed_by']) < clock for i in reg['open_items'])
print(f"{len(providers)} providers current as of {clock}, covering {n} inherited control citations, "
      f"{len(reg['open_items'])} provider items ({openn} open, {late} overdue with a follow-up and fallback), "
      f"{len(terms)} reciprocity and joint terms")
