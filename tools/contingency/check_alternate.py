"""Check the alternate site and telecommunications register. RC-3.4.1 and RC-3.4.2.

The rules:
  (1) Separation. The site is over 250 miles away, every failure domain is assessed, and a
      domain the two sites share names what keeps it from taking both.
  (2) Agreement. Only the roster's fallback authority may activate the site, the four-hour
      services run there within four hours, work seats are ready within a day, priority
      access is written in, and the agreement has a delivery record.
  (3) Capacity. Every four-hour system in a data center segment of the backup coverage
      baseline is staged at the site, every staged system is in the baseline, and the
      cloud and one-day systems name where they recover.
  (4) Accessibility. At least three events that could make the site unreachable are
      analyzed, each with an answer.
  (5) Circuits. Every circuit in the network design has an agreement with priority
      restoration, a contingency plan on file, a building entry, and a delivery record.
      The data center's circuits share no carrier, path, meet-me point, or building entry,
      so no single one of them isolates it, and no single carrier or meet-me point cuts
      every circuit KESTREL has.
  (6) Failover. The data center's circuits fail over each quarter, from a first cycle
      after Phase 2 ends, and the alternate site's circuit in the yearly exercise.
  (7) The CP's Section 6 states the distance, the activation roles, the windows, the
      priority, every accessibility event, and the quarterly failover.

Run from the repository root: python tools/contingency/check_alternate.py [alternate-site.yaml] [cp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'alternate-site.yaml'), encoding='utf-8'))
cp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
plan = yaml.safe_load(open(os.path.join(HERE, 'plan.yaml'), encoding='utf-8'))
cov = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'backup', 'coverage.yaml'), encoding='utf-8'))
net = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'hybrid-connectivity.yaml'), encoding='utf-8'))
DOMAINS = {'Regional hazard', 'Electric utility and substation', 'Circuit carrier', 'DISN meet-me point',
           'Cloud provider control plane', 'Administrative credentials'}
errors = []
m = re.search(r'^## 6\. .*?(?=^## |\Z)', cp, re.S | re.M)
sec6 = ' '.join((m.group(0) if m else '').split())


def delivered(path):
    return path and os.path.exists(os.path.join(ROOT, path))


# (1) Separation.
site = reg.get('site') or {}
if not isinstance(site.get('distance_miles'), int) or site['distance_miles'] <= 250:
    errors.append('(1) the alternate site must be over 250 miles from the data center')
seen = {s.get('domain') for s in site.get('separation') or []}
for d in sorted(DOMAINS - seen):
    errors.append(f'(1) the failure domain {d!r} is not assessed')
for s in site.get('separation') or []:
    if s.get('shared') and not s.get('mitigation'):
        errors.append(f"(1) {s.get('domain')}: a domain both sites share must name what keeps it from taking both")

# (2) The facility agreement.
ag = reg.get('agreement') or {}
roster = {r['role']: r for r in plan.get('roster') or []}
role = roster.get(ag.get('activation_roster_role'))
if not role or set(ag.get('activated_by') or []) != {role['primary'], role['backup']}:
    errors.append("(2) only the roster's fallback authority, primary and backup, may activate the site")
if ag.get('services_running_hours') != 4 or not ag.get('work_seats_hours') or ag['work_seats_hours'] > 24:
    errors.append('(2) the four-hour services run at the site within 4 hours, and work seats are ready within 24')
if not ag.get('priority') or not delivered(ag.get('delivery')):
    errors.append('(2) the agreement writes in priority access and has a delivery record')

# (3) Capacity.
systems = {s['name']: s for s in cov.get('systems') or []}
staged = {s.get('system') for s in reg.get('staged') or []}
for name, s in systems.items():
    segs = [x.strip() for x in str(s.get('segment', '')).split(',')]
    if s.get('recovery_objective') == '4h' and any(x.startswith('dc-') for x in segs) and name not in staged:
        errors.append(f'(3) {name} is a four-hour data center system with nothing staged at the alternate site')
for name in staged:
    if name not in systems:
        errors.append(f'(3) {name} is staged but is not a system in the backup coverage baseline')
if 'Arizona' not in str(reg.get('cloud_recovery')) or 'Arizona' not in str(reg.get('one_day_recovery')):
    errors.append('(3) the cloud and one-day systems must name their recovery in US Gov Arizona')

# (4) Accessibility.
acc = reg.get('accessibility') or []
if len(acc) < 3 or any(not a.get('event') or not a.get('answer') for a in acc):
    errors.append('(4) at least three events that could make the site unreachable, each with an answer')

# (5) Circuits.
design = {c['id']: c for c in net.get('circuits') or []}
agreed = {c.get('id'): c for c in reg.get('circuits') or []}
for cid in design:
    c = agreed.get(cid)
    if not c:
        errors.append(f'(5) circuit {cid} has no agreement')
        continue
    if 'TSP' not in str(c.get('priority')) or c.get('contingency_plan') != 'on file' or not c.get('building_entry') or not delivered(c.get('delivery')):
        errors.append(f'(5) circuit {cid} needs priority restoration, a contingency plan on file, its building entry, and a delivery record')
for cid in agreed:
    if cid not in design:
        errors.append(f'(5) circuit {cid} is not in the network design')
dc = [cid for cid, c in design.items() if c.get('site') == 'data_center']
for field, src in (('carrier', design), ('path', design), ('meet_me', design), ('building_entry', agreed)):
    vals = [src.get(cid, {}).get(field) for cid in dc]
    if len(set(vals)) < len(vals):
        errors.append(f"(5) the data center's circuits share a {field.replace('_', '-')}, so one failure isolates it")
for field in ('carrier', 'meet_me'):
    for v in {c.get(field) for c in design.values()}:
        if all(c.get(field) == v for c in design.values()):
            errors.append(f'(5) every circuit runs through {v}, so one {field.replace("_", "-")} cuts them all')
if not delivered((reg.get('disa') or {}).get('delivery')):
    errors.append('(5) DISA\'s transport and TSP sponsorship need a delivery record')

# (6) Failover.
fo = reg.get('failover') or {}
d = fo.get('data_center') or {}
if d.get('cadence') != 'Periodic (Quarterly)' or str(d.get('first', '')) <= '2028-12' or not d.get('team'):
    errors.append("(6) the data center's circuits fail over each quarter, first after Phase 2 ends, with an owning team")
if (fo.get('alternate_site') or {}).get('cadence') != 'Periodic (Annual)':
    errors.append("(6) the alternate site's circuit is proven in the yearly exercise")

# (7) The CP's Section 6.
want = ['over 250 miles', 'program manager and the chief engineer',
        f"within {ag.get('work_seats_hours')} hours", 'priority access in an area-wide emergency',
        'Production traffic fails from one circuit to the other each quarter', 'Telecommunications Service Priority']
want += [a.get('event', '') for a in acc]
for w in want:
    if w and w.lower() not in sec6.lower():
        errors.append(f"(7) the CP's Section 6 must state '{w}'")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(seen)} failure domains, {len(staged)} staged systems, {len(acc)} accessibility events, and '
      f'{len(agreed)} circuit agreements, matched in the Contingency Plan.')
