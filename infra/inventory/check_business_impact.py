"""Check KESTREL's provisional business impact analysis. RK-3.2.1.

The rules:
  (1) Every process carries a score from 1 to 5 for each consequence at each horizon.
  (2) Every process's tier is the one its scores give, under the threshold.
  (3) The register, the charter's Section 6, and the Contingency Plan's Section 1 list the
      same processes, and the plan gives each the register's tier.
  (4) Each tier's recovery objectives agree in the register, the charter, the Contingency
      Plan, and the tagging framework.
  (5) Every CCSD row a process cites exists.
  (6) Every segment a process needs has a criticality tier, and each segment's tier in the
      tagging framework is that of the most critical process that needs it, or Tier 3 if
      none does.

Run from the repository root: python infra/inventory/check_business_impact.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'business-impact.yaml'), encoding='utf-8'))
fw = yaml.safe_load(open(os.path.join(HERE, 'tagging.yaml'), encoding='utf-8'))
charter = open(os.path.join(WIKI, 'Risk-Management-Program-Charter.md'), encoding='utf-8').read()
cp = open(os.path.join(WIKI, 'Contingency-Plan.md'), encoding='utf-8').read()
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
errors = []
procs = {p['name']: p for p in reg['processes']}
RANK = {'tier1': 1, 'tier2': 2, 'tier3': 3}
UNIT = {'minute': 1, 'hour': 60, 'day': 1440}


def minutes(text):
    """Every duration in a phrase, in minutes, such as 4-hour or 15 minutes."""
    return [int(n) * UNIT[u] for n, u in re.findall(r'(\d+)[- ](minute|hour|day)s?', text)]


def section(text, heading):
    m = re.search(rf'^## {re.escape(heading)}.*?(?=^## |\Z)', text, re.M | re.S)
    return m.group(0) if m else ''


# (1) and (2) The scores and the tier they give.
for name, p in procs.items():
    first = 'never'
    for i, h in enumerate(reg['horizons']):
        row = []
        for c in reg['consequences']:
            s = p['scores'].get(c, [])
            if len(s) != len(reg['horizons']) or not all(isinstance(v, int) and 1 <= v <= 5 for v in s):
                errors.append(f'{name}: {c} needs a score from 1 to 5 at each of {len(reg["horizons"])} horizons')
                break
            row.append(s[i])
        else:
            if first == 'never' and max(row) >= reg['threshold']:
                first = h
            continue
        break
    else:
        tier = reg['tier_for_horizon'][first]
        if p['tier'] != tier:
            errors.append(f"{name}: its scores first become intolerable at {first}, which gives {tier}, not {p['tier']}")

# (3) The same processes in all three documents.
sec6 = section(charter, '6. Business Impact Analysis')
listed = re.search(r'\*\*Processes\.\*\*.*?\n\n(.*?)\n\n', sec6, re.S)
charter_names = set(re.findall(r'^- (.+)$', listed.group(1), re.M)) if listed else set()
cp_rows = dict(re.findall(r'^\| ([A-Z][^|]+?) \| [^|]+ \| [^|]+ \| ([123]) \|$', section(cp, '1. Essential Functions'), re.M))
for doc, names in (('the charter', charter_names), ('the Contingency Plan', set(cp_rows))):
    for n in sorted(set(procs) - names):
        errors.append(f'{n}: in the register but not in {doc}')
    for n in sorted(names - set(procs)):
        errors.append(f'{n}: in {doc} but not in the register')
for n, t in cp_rows.items():
    if n in procs and f'tier{t}' != procs[n]['tier']:
        errors.append(f"{n}: the Contingency Plan puts it in Tier {t}, the register in {procs[n]['tier']}")

# (4) The objectives.
cp_obj = {t: minutes(a) + minutes(b) for t, a, b in
          re.findall(r'^\| ([123]) \| (\d+ \w+) \| (\d+ \w+) \|$', section(cp, '3. Recovery Objectives'), re.M)}
ch_obj = {t: minutes(o) * (2 if 'both' in o else 1) for t, o in re.findall(r'^\| Tier ([123]) \| [^|]+ \| ([^|]+) \|$', sec6, re.M)}
for tier, o in reg['objectives'].items():
    want = [o['rto'], o['rpo']]
    n = tier[-1]
    for doc, got in (('the charter', ch_obj.get(n)), ('the Contingency Plan', cp_obj.get(n)),
                     ('the tagging framework', minutes(fw['criticality_tiers'].get(tier, {}).get('objectives', '')))):
        if got != want:
            errors.append(f'{tier}: {doc} gives objectives {got} minutes, the register {want}')

# (5) The CCSD rows.
rows = {int(r) for r in re.findall(r'^\| (\d+) \| ', section(ccsd, '2. Information Type Inventory'), re.M)}
for name, p in procs.items():
    for r in p['ccsd_rows']:
        if r not in rows:
            errors.append(f'{name}: CCSD row {r} does not exist')

# (6) Each segment's tier.
need = {}
for name, p in procs.items():
    for s in p['segments'] + reg['shared_segments']:
        need[s] = min(need.get(s, 3), RANK[p['tier']])
for s, t in fw['segment_tiers'].items():
    want = need.pop(s, 3)
    if RANK[t] != want:
        errors.append(f'{s}: tagged {t}, but the most critical process that needs it is tier{want}')
for s in sorted(need):
    errors.append(f'{s}: a process needs it, but it has no criticality tier')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
tiers = [p['tier'] for p in procs.values()]
print(f"{len(procs)} mission processes tiered from their scores ({tiers.count('tier1')} Tier 1, "
      f"{tiers.count('tier2')} Tier 2, {tiers.count('tier3')} Tier 3), matching the charter and the "
      f"Contingency Plan, and {len(fw['segment_tiers'])} segment tiers following from them")
