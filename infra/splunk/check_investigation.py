"""Check how responders investigate a declared incident in Splunk. RS-2.2.1 to RS-2.2.3.

The rules:
  (1) Every query set names what it is for and at least one query. Every query, and the
      timeline and relationship searches, takes the entity as $entity$ and searches only
      indexes sources.yaml defines.
  (2) The timeline searches every index sources.yaml defines except the fleet index,
      which Fleet Operations works with the analyst, and puts each record on a UTC clock.
  (3) Every runbook in infra/response/runbooks.yaml opens at least one query set, and
      every set it names exists.
  (4) The rendered macros match this file, and the workbench dashboard takes the entity
      and the window as inputs and reads the timeline and relationship macros.
  (5) Preservation keeps each result set with its search text, job ID, and hash, on the
      incident record. RS-2.2.2.
  (6) Every logging raise names its class, owner, raise, and baseline. The raise is made
      within 60 minutes or less, returns at closure, and the fleet class goes through
      Fleet Operations. RS-2.2.2.
  (7) Alert grouping in automation.yaml names entity keys and merges across platforms.
      RS-2.2.1.

Run from the repository root:
    python infra/splunk/check_investigation.py [investigation.yaml] [macros.conf] [workbench.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
load = lambda p: yaml.safe_load(open(p, encoding='utf-8'))
INV = load(args[0] or os.path.join(HERE, 'investigation.yaml'))
MACROS = open(args[1] or os.path.join(HERE, 'apps', 'kestrel_detections', 'default', 'macros.conf'), encoding='utf-8').read()
WB = load(args[2] or os.path.join(HERE, 'dashboards', 'investigation-workbench.yaml'))
INDEXES = set(load(os.path.join(HERE, 'sources.yaml'))['indexes'])
RUNBOOKS = {r['id'] for r in load(os.path.join(ROOT, 'infra', 'response', 'runbooks.yaml'))['runbooks']}
AUTO = load(os.path.join(HERE, 'automation.yaml'))
errors = []


def indexes(search):
    out = set(re.findall(r'\bindex=([\w-]+)', search))
    for group in re.findall(r'\bindex IN \(([^)]*)\)', search):
        out |= {i.strip() for i in group.split(',')}
    return out


# (1) Query sets and their queries.
searches = {}
for k, qs in (INV.get('query_sets') or {}).items():
    if not qs.get('what') or not qs.get('queries'):
        errors.append(f'query set {k}: says what it is for and holds at least one query')
    for q, v in (qs.get('queries') or {}).items():
        searches[f'kestrel_inv_{k.replace("-", "_")}_{q}'] = v
for name in ('timeline', 'relationships'):
    if not INV.get(name):
        errors.append(f'the workbench has no {name} search')
    else:
        searches[f'kestrel_inv_{name}'] = INV[name]
for name, v in searches.items():
    s = v.get('search', '')
    if '$entity$' not in s or not v.get('name'):
        errors.append(f'{name}: names what it shows and takes the entity as $entity$')
    bad = indexes(s) - INDEXES
    if not indexes(s) or bad:
        errors.append(f"{name}: searches no index, or one sources.yaml does not define: {', '.join(sorted(bad))}")

# (2) The timeline.
tl = (INV.get('timeline') or {}).get('search', '')
missing = INDEXES - {'ot'} - indexes(tl)
if missing:
    errors.append(f"the timeline does not search {', '.join(sorted(missing))}")
if 'ot' in indexes(tl):
    errors.append('the timeline searches the fleet index, which Fleet Operations works with the analyst')
if 'strftime(_time' not in tl or 'Z"' not in tl:
    errors.append('the timeline does not put each record on one UTC clock')

# (3) Runbooks.
rb = INV.get('runbooks') or {}
for r in sorted(RUNBOOKS - set(rb)):
    errors.append(f'runbook {r}: opens no query set')
for r, sets in rb.items():
    if r not in RUNBOOKS:
        errors.append(f'runbook {r}: is not in runbooks.yaml')
    for k in sets or []:
        if k not in (INV.get('query_sets') or {}):
            errors.append(f'runbook {r}: names query set {k}, which does not exist')

# (4) Rendered macros and the workbench.
stanzas = {m.group(1): m.group(2) for m in re.finditer(r'^\[([\w]+)\(1\)\]\n(.*?)(?=^\[|\Z)', MACROS, re.M | re.S)}
for name, v in searches.items():
    body = stanzas.get(name)
    if body is None or f"definition = {v['search'].strip()}\n" not in body or 'args = entity\n' not in body:
        errors.append(f'{name}: the rendered macro does not match; run python infra/splunk/render.py')
for name in sorted(set(stanzas) - set(searches)):
    errors.append(f'{name}: is rendered but not in investigation.yaml')
tokens = {i.get('token') for i in WB.get('inputs') or []}
panels = ' '.join(p['search'] for row in WB.get('rows') or [] for p in row)
if not {'entity', 'window'} <= tokens:
    errors.append('the workbench does not take the entity and the window as inputs')
for m in ('kestrel_inv_timeline', 'kestrel_inv_relationships'):
    if f'`{m}("$entity$")`' not in panels:
        errors.append(f'the workbench does not read {m} for the entered entity')
if not WB.get('readers'):
    errors.append('the workbench is open to every role, though its timeline shows any record')

# (5) Preservation.
pres = ' '.join(INV.get('preservation') or [])
for word in ('search text', 'job ID', 'SHA-256', 'incident record', 'evidence store'):
    if word not in pres:
        errors.append(f'preservation does not keep the {word}')

# (6) Logging raises.
lr = INV.get('logging_raise') or {}
if not isinstance(lr.get('limit_minutes'), int) or lr['limit_minutes'] > 60 or lr.get('returns_at') != 'closure':
    errors.append('a logging raise must be made within 60 minutes and returned at closure')
classes = {c.get('class'): c for c in lr.get('classes') or []}
for name, c in classes.items():
    if not all(c.get(f) for f in ('owner', 'raise', 'baseline')):
        errors.append(f'logging raise {name}: names its owner, the raise, and the baseline it returns to')
for need in ('Azure resource', 'AKS cluster', 'Windows server', 'Linux server', 'Application', 'Fleet and ground segment'):
    if need not in classes:
        errors.append(f'no logging raise for the {need} class')
if 'Fleet Operations' not in str(classes.get('Fleet and ground segment', {}).get('owner')):
    errors.append('a fleet logging raise must go through Fleet Operations')

# (7) Grouping, RS-2.2.1.
grp = (AUTO.get('incidents') or {}).get('grouping') or {}
if not grp.get('entity_keys') or not grp.get('same_signature') or not grp.get('cross_platform'):
    errors.append('automation.yaml grouping must name entity keys, the same-signature rule, and the cross-platform merge')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(INV['query_sets'])} query sets with {len(searches)} macros, every runbook opening its sets, "
      f'the workbench on one UTC clock, and {len(classes)} logging raise classes returned at closure')
