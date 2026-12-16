"""Check KESTREL's register of insecure services and protocols. NE-1.3.1 to NE-1.3.3.

The rules:
  (1) Every prohibited protocol names a replacement and at least one method that finds
      it, every method it names is defined, and a protocol with no App-ID is found some
      other way than the hubs' traffic logs.
  (2) No allow rule in the shared rule base names a prohibited App-ID, unless a current
      exception carries it, or the rule base review permits that App-ID on that rule.
  (3) Every application an allow rule names is classified once in the rule base review.
      A cleartext application is carried only by the rules its entry names, each entry
      gives a reason, and each PPS entry it cites exists.
  (4) The Splunk detection searches for every prohibited App-ID.
  (5) A disabled finding's protocol no longer appears in any allow rule. An open finding
      names its owner and a due date the demo clock has not passed.
  (6) Each exception retains a prohibited protocol in a segment the segment plan holds,
      with named peers, a tunnel or the reason there is none, raised monitoring, a PPS
      entry, a board decision, and a review date the demo clock has not passed.

Run from the repository root: python infra/network/check_insecure_protocols.py [register]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'insecure-protocols.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
ppsm = {e['id'] for e in yaml.safe_load(open(os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8'))['entries']}
segments = {s['id'] for s in yaml.safe_load(open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))['segments']}
detection = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'insecure-protocols.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
CCB = re.compile(r'CCB-\d{4}-\d{3}')


def date(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


# (1) Prohibited protocols and their methods.
protocols = {p['id']: p for p in reg['prohibited']}
methods = reg['methods']
for p in reg['prohibited']:
    if not p.get('replacement'):
        errors.append(f"{p['id']}: names no secure replacement")
    if not p.get('found_by'):
        errors.append(f"{p['id']}: no method finds it")
    for m in p.get('found_by') or []:
        if m not in methods:
            errors.append(f"{p['id']}: method {m} is not defined")
    if not p['app_ids'] and set(p.get('found_by') or []) <= {'hub-traffic'}:
        errors.append(f"{p['id']}: has no App-ID, so the hubs' traffic logs alone cannot find it")
prohibited_apps = {a: p['id'] for p in reg['prohibited'] for a in p['app_ids']}

# (6) Exceptions, checked first because they permit a prohibited App-ID on named rules.
excepted = {}
for e in reg.get('exceptions') or []:
    name = e.get('id', '?')
    if e.get('protocol') not in protocols:
        errors.append(f'{name}: retains {e.get("protocol")}, which is not a prohibited protocol')
    if e.get('segment') not in segments:
        errors.append(f'{name}: segment {e.get("segment")} is not in the segment plan')
    if not e.get('peers'):
        errors.append(f'{name}: must name the peers the protocol may reach')
    if not (e.get('tunnel') or e.get('no_tunnel_reason')):
        errors.append(f'{name}: must carry the protocol in a tunnel or say why it cannot')
    if not e.get('monitoring'):
        errors.append(f'{name}: must name the raised monitoring on the protocol')
    if not e.get('ppsm') or any(x not in ppsm for x in e['ppsm']):
        errors.append(f'{name}: must cite its entries in the PPS baseline')
    if not CCB.fullmatch(str(e.get('decision', ''))):
        errors.append(f'{name}: must cite the board decision that approved it')
    review = date(e.get('review_by'))
    if not review or review < clock:
        errors.append(f'{name}: its review date is missing or has passed')
    for rule in e.get('rules') or []:
        for a in protocols.get(e.get('protocol'), {}).get('app_ids', []):
            excepted.setdefault(a, set()).add(rule)

# (2) and (3) The rule base.
review = reg['rulebase_review']
classes = {}
for cls in ('encrypted', 'protected_by_host'):
    for a in review[cls]:
        classes.setdefault(a, []).append(cls)
for c in review['cleartext_permitted']:
    classes.setdefault(c['application'], []).append('cleartext_permitted')
    if not c.get('reason'):
        errors.append(f"{c['application']}: a permitted cleartext application must give its reason")
    for x in c.get('ppsm') or []:
        if x not in ppsm:
            errors.append(f"{c['application']}: cites {x}, which is not in the PPS baseline")
for a, cls in classes.items():
    if len(cls) > 1:
        errors.append(f'{a}: classified more than once in the rule base review')
cleartext = {c['application']: set(c['rules']) for c in review['cleartext_permitted']}
for r in rb['rules']:
    if r['action'] != 'allow':
        continue
    for a in r['applications']:
        if a in prohibited_apps and r['name'] not in excepted.get(a, set()) | cleartext.get(a, set()):
            errors.append(f"{r['name']}: allows {a}, a prohibited protocol ({prohibited_apps[a]})")
        elif a not in classes and a not in prohibited_apps:
            errors.append(f"{r['name']}: application {a} is not classified in the rule base review")
        elif a in cleartext and r['name'] not in cleartext[a]:
            errors.append(f"{r['name']}: carries cleartext {a}, which its review entry does not permit on this rule")

# (4) The detection.
search = ' '.join(d['search'] for d in detection['detections'])
for a in sorted(prohibited_apps):
    if f'"{a}"' not in search:
        errors.append(f'the insecure protocol detection does not search for {a}')

# (5) Findings.
# An App-ID still carried by a rule that neither an exception nor the review permits.
unpermitted = {a for r in rb['rules'] if r['action'] == 'allow' for a in r['applications']
               if r['name'] not in excepted.get(a, set()) | cleartext.get(a, set())}
for f in reg.get('findings') or []:
    p = protocols.get(f.get('protocol'))
    if not p:
        errors.append(f"{f.get('id')}: protocol {f.get('protocol')} is not prohibited")
        continue
    if f.get('status') == 'disabled':
        still = set(p['app_ids']) & unpermitted
        if still:
            errors.append(f"{f['id']}: marked disabled, but the rule base still allows {sorted(still)}")
    elif f.get('status') == 'open':
        due = date(f.get('due'))
        if not f.get('owner') or not due:
            errors.append(f"{f['id']}: an open finding needs an owner and a due date")
        elif due < clock:
            errors.append(f"{f['id']}: open past its due date of {due}")
    else:
        errors.append(f"{f['id']}: status must be open or disabled")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(protocols)} prohibited protocols, none allowed by the rule base, {len(classes)} rule base applications reviewed, "
      f"{len(reg.get('findings') or [])} findings, {len(reg.get('exceptions') or [])} exceptions")
