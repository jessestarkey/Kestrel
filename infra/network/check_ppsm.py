"""Check KESTREL's approved ports, protocols, and services baseline. NE-2.12.1 and NE-2.12.2.

The rules:
  (1) Every allow rule that reaches outside KESTREL has an entry for each service it
      allows, at each boundary it crosses, that names the rule.
  (2) Every rule an entry names exists, allows traffic across a boundary, and carries
      the entry's service at the entry's boundary, so no entry outlives its rule. An
      entry's flows are the flows its rules carry, no more and no fewer.
  (3) Every encrypted circuit has an entry for each tunnel protocol, and every circuit
      an entry names exists.
  (4) Every flow the system description marks as crossing the authorization boundary has
      an entry, a recorded exclusion, or a pending registration not yet overdue.
  (5) No two entries share a boundary, direction, protocol, and port, and each entry's
      port is the one its applications use.
  (6) Every entry has a justification and an owning team the SIP assigns work to, and a
      CAL category the program may approve. One permitted only with a mitigation names it.
  (7) The registration names its network, registrant, and date, and the baseline names
      its approver and decision.

Run from the repository root: python infra/network/check_ppsm.py [path-to-baseline]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
hybrid = yaml.safe_load(open(os.path.join(HERE, 'hybrid-connectivity.yaml'), encoding='utf-8'))
table = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
teams = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}

# The ports each App-ID uses by default on the Panorama rule base. DNS falls back to TCP
# for responses too large for UDP, which DNSSEC signatures make common.
APP = {'ssl': {('tcp', 443)}, 'web-browsing': {('tcp', 80)}, 'ocsp': {('tcp', 80)}, 'ntp': {('udp', 123)},
       'ike': {('udp', 500)}, 'ipsec-esp': {('ip', 50)}, 'dns': {('udp', 53), ('tcp', 53)}}
CAL = {'permitted', 'permitted-with-mitigation', 'restricted', 'banned'}
APPROVABLE = {'permitted', 'permitted-with-mitigation'}
TUNNEL = ['ike', 'ipsec-esp']
CLOUD = set(rb['zones']['spokes'])
errors = []

flows, boundary_flows = set(), set()
for m in re.finditer(r'^\| (F\d+) \|[^|]*\|[^|]*\|[^|]*\| ([^|]*) \|', table, re.M):
    flows.add(m.group(1))
    if re.search(r'authorization boundary|internet|external', m.group(2), re.I):
        boundary_flows.add(m.group(1))


def crossings(rule):
    """The (boundary, direction) pairs an allow rule crosses, if it reaches outside."""
    if rule['action'] != 'allow':
        return set()
    out = set()
    if 'outside' in rule['to']:
        if set(rule['from']) & CLOUD:
            out.add(('bcap', 'outbound'))
        if set(rule['from']) - CLOUD - {'outside'}:
            out.add(('disn-dc', 'outbound'))
    if 'outside' in rule['from']:
        out.add(('bcap', 'inbound'))
        if 'dmz' in rule['to']:
            out.add(('iap', 'inbound'))
    return out


def services(rule):
    """The (protocol, port) pairs a rule allows: its named services, or its applications' defaults."""
    if rule.get('services'):
        return {(rb['services'][s]['protocol'], int(rb['services'][s]['port'])) for s in rule['services']}
    out = set()
    for a in rule['applications']:
        if a not in APP:
            errors.append(f"{rule['name']}: {a} crosses a boundary with no registered port")
        else:
            out |= APP[a]
    return out


rules = {r['name']: r for r in rb['rules']}
entries = reg['entries']
key = lambda e: (e['boundary'], e['direction'], e['protocol'], int(e['port']))
by_key = {}
for e in entries:
    if key(e) in by_key:
        errors.append(f"{e['id']}: repeats {by_key[key(e)]}'s boundary, direction, protocol, and port")
    by_key.setdefault(key(e), e['id'])

# (1) Every boundary-crossing rule is registered.
for r in rb['rules']:
    for b, d in crossings(r):
        for proto, port in services(r):
            e = next((x for x in entries if key(x) == (b, d, proto, port)), None)
            if not e or r['name'] not in (e.get('rules') or []):
                errors.append(f"{r['name']}: allows {proto}/{port} {d} at {b} with no entry naming it")

# (2) No entry outlives its rule, and (5) ports match their applications.
ids = set()
for e in entries:
    eid = e['id']
    if eid in ids:
        errors.append(f'{eid}: IDs must be unique')
    ids.add(eid)
    for a in e['applications']:
        if (e['protocol'], int(e['port'])) not in APP.get(a, set()):
            errors.append(f"{eid}: {a} does not use {e['protocol']}/{e['port']}")
    if not e.get('rules') and not e.get('circuits'):
        errors.append(f'{eid}: names no rule or circuit')
    carried = set()
    for name in e.get('rules') or []:
        r = rules.get(name)
        if not r:
            errors.append(f'{eid}: {name} is not in the rule base')
            continue
        if (e['boundary'], e['direction']) not in crossings(r):
            errors.append(f"{eid}: {name} does not cross {e['boundary']} {e['direction']}")
        if (e['protocol'], int(e['port'])) not in services(r):
            errors.append(f"{eid}: {name} does not allow {e['protocol']}/{e['port']}")
        carried |= set(r['flows'])
    if e.get('rules') and set(e.get('flows') or []) != carried:
        errors.append(f"{eid}: lists flows {sorted(e.get('flows') or [])}, but its rules carry {sorted(carried)}")
    for f in e.get('flows') or []:
        if f not in flows:
            errors.append(f'{eid}: {f} is not in the system description')

    # (6) Fields.
    for k in ('service', 'justification', 'owner'):
        if not e.get(k):
            errors.append(f'{eid}: missing {k}')
    if e.get('owner') and e['owner'] not in teams:
        errors.append(f"{eid}: {e['owner']} is not a team the SIP assigns work to")
    if e.get('cal') not in CAL:
        errors.append(f'{eid}: the CAL category is one of {sorted(CAL)}')
    elif e['cal'] not in APPROVABLE:
        errors.append(f"{eid}: the CAL marks it {e['cal']}, so it must be remediated or retired, not approved")
    if e.get('cal') == 'permitted-with-mitigation' and not e.get('mitigation'):
        errors.append(f'{eid}: permitted only with a mitigation, so it must name one')

# (3) The circuits.
circuits = {c['id']: c for c in hybrid['circuits']}
for e in entries:
    for c in e.get('circuits') or []:
        if c not in circuits:
            errors.append(f"{e['id']}: circuit {c} is not in hybrid-connectivity.yaml")
for c in circuits.values():
    if not c.get('encrypted_tunnel'):
        continue
    for a in TUNNEL:
        if not any(e['boundary'] == 'circuits' and a in e['applications'] and c['id'] in (e.get('circuits') or []) for e in entries):
            errors.append(f"{c['id']}: its tunnel's {a} has no entry")

# (4) Every boundary flow.
covered = {f for e in entries for f in e.get('flows') or []} | {x['flow'] for x in reg.get('exclusions') or []}
for x in reg.get('exclusions') or []:
    if not x.get('reason'):
        errors.append(f"{x['flow']}: an exclusion needs a reason")
for p in reg.get('pending') or []:
    covered.add(p['flow'])
    if p['flow'] not in flows:
        errors.append(f"{p['flow']}: is not in the system description")
    if not p.get('owner') or p['owner'] not in teams:
        errors.append(f"{p['flow']}: a pending registration needs an owning team")
    nb = p['needed_by'] if isinstance(p['needed_by'], dt.date) else dt.date.fromisoformat(str(p['needed_by']))
    if nb < clock:
        errors.append(f"{p['flow']}: its registration was needed by {nb}")
for f in sorted(boundary_flows - covered, key=lambda x: int(x[1:])):
    errors.append(f'{f}: crosses the authorization boundary with no entry, exclusion, or pending registration')

# (7) Registration and approval.
for k in ('network', 'registered_by', 'registered', 'record'):
    if not reg['registry'].get(k):
        errors.append(f'registry: missing {k}')
for k in ('version', 'approved_by', 'decision', 'cmp'):
    if not reg['baseline'].get(k):
        errors.append(f'baseline: missing {k}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"PPSM baseline {reg['baseline']['version']}: {len(entries)} entries across "
      f"{len({e['boundary'] for e in entries})} boundaries cover every rule that reaches outside KESTREL and every "
      f"circuit tunnel, {len(boundary_flows)} boundary flows accounted for, {len(reg.get('pending') or [])} pending")
