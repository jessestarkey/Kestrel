"""Check KESTREL's dated CNSA 2.0 transition plan. DA-3.2.2, under KMP Section 1.

The rules:
  (1) Every cryptographic inventory entry has exactly one step, and every step names an
      inventory entry.
  (2) Each step's category is known and its target is no later than the category's
      exclusive-use deadline. Every signing entry is in the signing category.
  (3) Waves start in KMP Section 1's order, and no step's target is before its wave
      starts.
  (4) Within a wave and category, no use protecting long-lived data is scheduled after
      one that does not.
  (5) Every gate names a provider item, a supplier, an outside service, or the program.
  (6) Each symmetric step names an inventory mitigation for the same entry.
  (7) Every open target, milestone, the plan's next review, and every inventory
      mitigation's review date is on or after the clock.
  (8) KMP Section 1 states every milestone with its date, and names this file.

Run from the repository root: python infra/crypto/check_transition.py [transition.yaml] [kmp]
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


plan = yaml.safe_load(open(args[0] or os.path.join(HERE, 'transition.yaml'), encoding='utf-8'))
kmp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
inv = load('infra', 'crypto', 'inventory.yaml')
prov_doc = load('tools', 'inherited', 'providers.yaml')
providers = {p['id'] for k, v in prov_doc.items() if isinstance(v, list) for p in v if isinstance(p, dict) and 'id' in p}
suppliers = set(load('tools', 'suppliers', 'suppliers.yaml')['suppliers'])
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
entries = {e['id']: e for e in inv['entries']}
mitigations = {m['id']: m for m in inv['mitigations']}
cats, waves = plan['categories'], plan['waves']
errors = []


def gate_ok(g):
    if not isinstance(g, dict) or len(g) != 1:
        return False
    (kind, ref), = g.items()
    return (kind == 'provider' and ref in providers) or (kind == 'supplier' and ref in suppliers) \
        or (kind in ('outside', 'program') and bool(str(ref).strip()))


# (1)
named = [s['entry'] for s in plan['steps']]
for e in entries:
    if named.count(e) != 1:
        errors.append(f'{e}: needs exactly one transition step, has {named.count(e)}')
for e in sorted(set(named) - set(entries)):
    errors.append(f'{e}: has a step, but is not in the cryptographic inventory')

for s in plan['steps']:
    where = s['entry']
    # (2)
    c = cats.get(s.get('category'))
    if not c:
        errors.append(f"{where}: category {s.get('category')!r} is not a CNSA 2.0 category")
    elif s['target'] > c['exclusive_by']:
        errors.append(f"{where}: targets {s['target']}, after the {c['name']} deadline of {c['exclusive_by']}")
    if entries.get(where, {}).get('code_signing') and s.get('category') != 'signing':
        errors.append(f'{where}: signs software or firmware, so it belongs to the signing category')
    if s.get('wave') not in waves:
        errors.append(f"{where}: wave {s.get('wave')} is not one of KMP Section 1's")
    elif s['target'] < waves[s['wave']]['starts']:
        errors.append(f"{where}: targets {s['target']}, before wave {s['wave']} starts")
    # (5)
    if not gate_ok(s.get('gate')):
        errors.append(f"{where}: its gate {s.get('gate')} names no known provider item, supplier, outside service, or the program")
    if not s.get('to'):
        errors.append(f'{where}: names no CNSA 2.0 end state')
    # (7)
    if not s.get('done') and s['target'] < clock:
        errors.append(f"{where}: its target {s['target']} has passed without the step being done")

# (3)
order = sorted(waves)
for a, b in zip(order, order[1:]):
    if waves[b]['starts'] < waves[a]['starts']:
        errors.append(f"wave {b} starts {waves[b]['starts']}, before wave {a} starts {waves[a]['starts']}")

# (4)
for s in plan['steps']:
    if 'long-term' in entries.get(s['entry'], {}).get('flags', []):
        later = [t['entry'] for t in plan['steps'] if t['wave'] == s['wave'] and t['category'] == s['category']
                 and 'long-term' not in entries.get(t['entry'], {}).get('flags', []) and t['target'] < s['target']]
        if later:
            errors.append(f"{s['entry']}: protects long-lived data, but {later} move before it in wave {s['wave']}")

# (6)
for s in plan.get('symmetric') or []:
    m = mitigations.get(s.get('mitigation'))
    if not m or m.get('entry') != s['entry']:
        errors.append(f"{s['entry']}: symmetric step names mitigation {s.get('mitigation')}, which is not this entry's")
    if not gate_ok(s.get('gate')):
        errors.append(f"{s['entry']}: its symmetric step names no known gate")
    if not s.get('done') and s['target'] < clock:
        errors.append(f"{s['entry']}: its symmetric target {s['target']} has passed")

# (7)
for m in plan['milestones']:
    if not m.get('done') and m['by'] < clock:
        errors.append(f"{m['id']}: was due {m['by']} and is not done")
if plan['next_review'] < clock:
    errors.append(f"the plan's review was due {plan['next_review']}")
for mid, m in mitigations.items():
    if m['review_by'] < clock:
        errors.append(f"{mid}: its inventory review was due {m['review_by']}")

# (8)
section = kmp.split('## 1. TLS and Algorithm Baselines', 1)[-1].split('\n## 2.', 1)[0]
if 'infra/crypto/transition.yaml' not in section:
    errors.append('KMP Section 1 must name the transition plan')
for m in plan['milestones']:
    if m['id'] not in section or str(m['by']) not in section:
        errors.append(f"KMP Section 1 must state milestone {m['id']} and its date {m['by']}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(plan['steps'])} transition steps in {len(waves)} waves, each before its CNSA 2.0 deadline, "
      f"{len(plan['symmetric'])} symmetric steps, and {len(plan['milestones'])} milestones in KMP Section 1")
