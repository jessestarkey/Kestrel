"""Check KESTREL's threat intelligence program. RK-2.1.1, RK-2.1.2, RK-2.3.1, RK-2.3.2, and RK-2.3.3.

The rules:
  (1) Every requirement states its question and the decision an answer would change.
  (2) Every source answers at least one requirement, names its kind, its path, its
      handling, and its cost, and any flow it names exists. A source drawn from classified
      products takes releasable content only, through the cleared point of contact.
  (3) Every requirement has a source.
  (4) Each kind of source, government, open-source, commercial, and community, is used
      through a source or declined with its reason.
  (5) Sources are reviewed each year, a source is dropped on a stated rule, and recurring
      cost is reviewed at renewal.
  (6) The analyst function is defined by position. It names its team, the role
      accountable for it, how it is staffed, the share of a position it takes and why,
      the skills and clearance it needs, access only through groups the identity
      baseline defines, its training curriculum, and who tasks it.
  (7) The Risk Management Program Charter's Section 3 lists the same requirements, in
      order, and the same sources with the requirements each answers.
  (8) Indicator vetting names its feed on a flow that exists, who runs it, and its queue.
      Every producer identity maps to a source, and every government source has one. The
      confidence floor sits below the admission mark, a list-only indicator loses points,
      stale indicators have an age limit, and every observable KESTREL matches names the
      Splunk sources that see it and a lifetime of at most a year. The charter states the
      floor and the admission mark.
  (9) The hand-off goes to IOC Feed Management as STIX 2.1, carries each indicator's
      source, confidence, and expiry, and its stall detection exists and waits longer than
      two hand-off intervals.
  (10) Sharing (RK-2.3.1). Every membership is a register source with its agreement, a
      direction, what it receives, and its delivery on file, and every government source
      has one. A contract named as an agreement is executed. Exactly one membership
      contributes, and it is the outbound path. The ISSM decides each release, KESTREL signs
      with its own STIX identity, only GREEN and AMBER markings leave, sources whose terms
      forbid resharing exist, and KESTREL's own networks and domains are named. Each
      declined program says why, and the charter's Section 3 states the sharing rules.

Run from the repository root: python tools/risk/check_threat_intel.py [register] [charter-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'threat-intel.yaml'), encoding='utf-8'))
charter = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'),
               encoding='utf-8').read().replace('\r\n', '\n')
flows = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
groups = {g['group'] for g in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8'))['groups']}
splunk_sources = {x['id'] for x in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
detections = set()
for f in sorted(os.listdir(os.path.join(ROOT, 'infra', 'splunk', 'detections'))):
    if f.endswith('.yaml'):
        detections |= {d['name'] for d in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'detections', f), encoding='utf-8'))['detections']}
curricula = {c['id'] for c in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'training.yaml'), encoding='utf-8'))['curricula']}
KINDS = ['government', 'open-source', 'commercial', 'community']
STAFFING = {'internal', 'parent organization', 'service'}
errors = []

# (1) Requirements.
reqs = reg.get('requirements') or []
ids = [r.get('id') for r in reqs]
if len(set(ids)) != len(ids):
    errors.append('requirement IDs must be unique')
for r in reqs:
    if not r.get('question') or not r.get('changes'):
        errors.append(f"requirement {r.get('id')}: needs its question and the decision an answer changes")

# (2) and (3) Sources.
cats = reg.get('categories') or {}
answered = set()
sources = reg.get('sources') or []
for s in sources:
    sid = s.get('id', '?')
    if cats.get(s.get('category')) != 'used':
        errors.append(f"{sid}: its kind {s.get('category')} is not one the program uses")
    ans = s.get('answers') or []
    if not ans or any(a not in ids for a in ans):
        errors.append(f'{sid}: must answer at least one requirement, and only requirements that exist')
    answered |= set(ans)
    for k in ('name', 'reaches_kestrel', 'handling', 'cost'):
        if not s.get(k):
            errors.append(f'{sid}: needs its {k}')
    if s.get('flow') and s['flow'] not in flows:
        errors.append(f"{sid}: flow {s['flow']} is not in the System Description's flow table")
    if s.get('releasable_only') is not None or 'intelligence' in str(s.get('name', '')).lower():
        if s.get('releasable_only') is not True or 'cleared' not in str(s.get('reaches_kestrel', '')):
            errors.append(f'{sid}: a source drawn from classified products takes releasable content only, through the cleared point of contact')
for i in ids:
    if i not in answered:
        errors.append(f'requirement {i}: no source answers it')

# (4) Kinds of source.
for k in KINDS:
    v = str(cats.get(k, ''))
    if v != 'used' and not (v.startswith('declined') and len(v) > len('declined. ')):
        errors.append(f'{k}: each kind of source is used or declined with its reason')
    if v == 'used' and not any(s.get('category') == k for s in sources):
        errors.append(f'{k}: marked used, but no source is of that kind')

# (5) Review.
rv = reg.get('review') or {}
if rv.get('cadence') != 'annual' or not rv.get('drop_when') or rv.get('cost_at_renewal') is not True:
    errors.append('sources are reviewed each year, dropped on a stated rule, and costed at renewal')

# (6) The analyst function.
an = reg.get('analyst') or {}
for k in ('position', 'team', 'accountable', 'holder', 'produces', 'skills', 'clearance', 'tasking'):
    if not an.get(k):
        errors.append(f'analyst: needs its {k}')
if an.get('staffing') not in STAFFING:
    errors.append(f'analyst: staffing must be one of {sorted(STAFFING)}')
share = an.get('share_of_position')
if not isinstance(share, (int, float)) or not 0 < share <= 1:
    errors.append('analyst: the share of a position must be above 0 and at most 1')
elif share < 1 and not an.get('share_why'):
    errors.append('analyst: a function below a whole position says so and why')
if not an.get('access') or any(g not in groups for g in an['access']):
    errors.append('analyst: access only through groups in roles.yaml')
if an.get('training') not in curricula:
    errors.append(f"analyst: training {an.get('training')} is not a curriculum in training.yaml")

# (8) Indicator vetting. RK-2.3.2.
vt = reg.get('vetting') or {}
for k in ('feed', 'run_by', 'queue'):
    if not vt.get(k):
        errors.append(f'vetting: needs its {k}')
if vt.get('flow') not in flows:
    errors.append(f"vetting: flow {vt.get('flow')} is not in the System Description's flow table")
src_ids = {s.get('id') for s in sources}
prods = vt.get('producers') or {}
for ident, sid in prods.items():
    if not str(ident).startswith('identity--') or sid not in src_ids:
        errors.append(f'vetting: producer {ident} must be a STIX identity mapped to a source in the register')
for s in sources:
    if s.get('category') == 'government' and s.get('id') not in prods.values():
        errors.append(f"vetting: government source {s.get('id')} has no producer identity, so its indicators could never be admitted")
cf = vt.get('confidence') or {}
fl, adm, lo = cf.get('floor'), cf.get('admit_at'), cf.get('list_only')
if not all(isinstance(x, int) for x in (fl, adm, lo)) or not 0 < fl < adm <= 100 or lo <= 0:
    errors.append('vetting: the confidence floor sits below the admission mark, and a list-only indicator loses points')
if not isinstance(vt.get('max_age_days'), int) or vt['max_age_days'] <= 0:
    errors.append('vetting: stale indicators need an age limit')
obs = vt.get('observables') or {}
if not obs:
    errors.append('vetting: names no observable KESTREL matches')
for t, o in obs.items():
    if not o.get('seen_by') or any(x not in splunk_sources for x in o['seen_by']):
        errors.append(f'vetting: {t} must name the Splunk sources in sources.yaml that see it')
    if not isinstance(o.get('expiry_days'), int) or not 0 < o['expiry_days'] <= 365:
        errors.append(f'vetting: {t} needs a lifetime of at most a year')
ctx = vt.get('context') or {}
if not ctx.get('kill_chains') or not ctx.get('labels'):
    errors.append('vetting: needs the kill chains and labels that tie an indicator to a requirement')

# (9) The hand-off. RK-2.3.3.
ho = reg.get('handoff') or {}
if ho.get('to') != 'Indicator of Compromise (IOC) Feed Management' or ho.get('form') != 'STIX 2.1 bundle':
    errors.append('handoff: goes to Indicator of Compromise (IOC) Feed Management as a STIX 2.1 bundle')
if not {'source', 'confidence', 'valid_until'} <= set(ho.get('carries') or []):
    errors.append('handoff: carries each indicator\'s source, confidence, and valid_until')
if not ho.get('path'):
    errors.append('handoff: needs its path')
if ho.get('stall_detection') not in detections:
    errors.append(f"handoff: stall detection {ho.get('stall_detection')} is not a Splunk detection")
every, stall = ho.get('every_minutes'), ho.get('stall_alert_minutes')
if not isinstance(every, int) or not isinstance(stall, int) or stall <= 2 * every:
    errors.append('handoff: the stall alert waits longer than two hand-off intervals')

# (10) Sharing. RK-2.3.1.
sh = reg.get('sharing') or {}
contracts = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'contracts', 'contracts.yaml'), encoding='utf-8'))['contracts']
mem = sh.get('memberships') or []
for m in mem:
    mid = m.get('id', '?')
    if mid not in src_ids:
        errors.append(f'sharing: membership {mid} is not a source in the register')
    for k in ('program', 'agreement', 'receives'):
        if not m.get(k):
            errors.append(f'sharing: membership {mid} needs its {k}')
    if not m.get('direction') or set(m['direction']) - {'receive', 'contribute'}:
        errors.append(f'sharing: membership {mid} receives, contributes, or both')
    if re.fullmatch(r'C\d+', str(m.get('agreement'))) and not (contracts.get(m['agreement']) or {}).get('executed'):
        errors.append(f"sharing: membership {mid} rests on {m['agreement']}, which is not an executed contract")
    if not m.get('delivery') or not os.path.exists(os.path.join(ROOT, m['delivery'])):
        errors.append(f'sharing: membership {mid} has no delivery on file')
for s_ in sources:
    if s_.get('category') == 'government' and s_.get('id') not in {m.get('id') for m in mem}:
        errors.append(f"sharing: government source {s_.get('id')} has no membership recorded")
givers = [m.get('id') for m in mem if 'contribute' in (m.get('direction') or [])]
ob = sh.get('outbound') or {}
if givers != [ob.get('via')]:
    errors.append(f'sharing: exactly one membership contributes, and it is the outbound path, not {givers}')
if ob.get('determination_by') != 'ISSM' or not ob.get('queue'):
    errors.append('sharing: the ISSM decides each release, recorded in its queue')
if not str(ob.get('identity', '')).startswith('identity--') or ob.get('identity') in prods:
    errors.append("sharing: KESTREL signs what it shares with its own STIX identity, not a producer's")
if not ob.get('markings') or set(ob['markings']) - {'TLP:GREEN', 'TLP:AMBER'}:
    errors.append('sharing: only TLP:GREEN and TLP:AMBER markings may leave')
if not ob.get('never_reshared') or set(ob['never_reshared']) - src_ids:
    errors.append('sharing: the sources whose terms forbid resharing must be register sources')
nn = ob.get('never_names') or {}
if not nn.get('networks') or not nn.get('domains'):
    errors.append("sharing: KESTREL's own networks and domains must be named, so none leaves")
for d in sh.get('declined') or []:
    if not d.get('program') or not d.get('why'):
        errors.append('sharing: each declined program says why')

# (7) The charter's Section 3.
sec = re.search(r'^## 3\. .*?(?=^## |\Z)', charter, re.S | re.M)
sec = sec.group(0) if sec else ''
listed = re.findall(r'^(\d+)\. (.+)$', sec, re.M)
if [(str(r['id']), r['question']) for r in reqs] != [(n, q.strip()) for n, q in listed]:
    errors.append("the charter's Section 3 must list the register's requirements, in order")
rows = {m[0]: m[1] for m in re.findall(r'^\| ([^|]+?) \| ([\d, ]+) \| [^|]+ \|$', sec, re.M)}
want = {s['name']: ', '.join(str(a) for a in s['answers']) for s in sources}
if rows != want:
    errors.append(f"the charter's Section 3 source table must match the register: it lists {rows}")
if cf and (f"confidence of {adm}" not in sec or f"below {fl}" not in sec):
    errors.append("the charter's Section 3 must state the vetting floor and the admission mark")

if sh and ('**Sharing participation.**' not in sec or 'TLP:AMBER' not in sec):
    errors.append("the charter's Section 3 must state the sharing participation rules")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(reqs)} requirements, {len(sources)} sources, every kind used or declined, the analyst function '
      f"at {an['share_of_position']} of a position, and indicator vetting, hand-off, and sharing, matched in the charter.")
