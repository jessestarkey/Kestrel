"""Check KESTREL's identity threat detection. DE-1.8.1 to DE-1.8.7.

The rules:
  (1) Records. Every identity event class names configured sources in the source
      register, every table its search reads is one those sources collect, and the
      authentication, directory change, entitlement grant, consent, and privileged
      operation classes are all present. Each class's search appears word for word in the
      silence detection for its window, and the weekly review report exists.
  (2) Paths. Every authentication path is seen by a class, and a blocked path has a
      detection that raises an attempt on it.
  (3) Risky sign-ins. Each pattern is raised by an Entra ID Protection risk type a
      detection searches, or by a detection that exists, or says why nothing raises it.
      Each trusted location is a party in the adaptive access register.
  (4) Compromise. The correlation detection exists and reads every signal's risk types and
      the exposure events, and its response is a SOAR action under the IRP row it names.
  (5) Integration. Every source joined to the correlation surface exists.
  (6) Cloud identities. Every watched item has a detection, and the pipeline identity those
      rules exempt is the landing zone runner's principal.
  (7) AMP Section 7 links this register.
  (8) Posture score. The components cover the five measures the design names, each owned
      by an Identity outcome in the SADD, with a weight, and a target apart from its worst
      value. The weights sum to 100, the cadence is monthly, the report exists and appends
      to the history it names, and the identity posture dashboard reads that history.

Run from the repository root:
    python infra/detection/check_identity_detection.py [identity-events] [detections-dir]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


R = yaml.safe_load(open(args[0] or os.path.join(HERE, 'identity-events.yaml'), encoding='utf-8'))
DET_DIR = args[1] or os.path.join(ROOT, 'infra', 'splunk', 'detections')
dets = {}
for p in glob.glob(os.path.join(DET_DIR, '*.yaml')):
    for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']:
        dets[d['name']] = d
sources = {s['id']: s for s in y('infra', 'splunk', 'sources.yaml')['sources']}
reports = {r['name'] for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'reports', '*.yaml')) for r in yaml.safe_load(open(p, encoding='utf-8'))['reports']}
errors = []

# (1)
classes = {c['id']: c for c in R['classes']}
need = {'authentication', 'directory-change', 'entitlement-grant', 'consent', 'privileged-operation'}
have = {re.sub(r'-(cloud|ad|directory|privileged)$', '', c) for c in classes}
for n in sorted(need - have):
    errors.append(f'classes: no {n} class')
WINDOWS = {'1d': 'Identity event class silent for a day', '7d': 'Identity event class silent for a week'}
for cid, c in classes.items():
    tables = set()
    for s in c.get('sources') or []:
        src = sources.get(s)
        if not src or src.get('status') != 'configured':
            errors.append(f'{cid}: source {s} is not a configured source')
        else:
            tables |= set(src.get('cloud') or [])
    for t in re.findall(r'"(AAD\w+|SigninLogs|AuditLogs|AzureActivity)"|Type=(\w+)', c['present']):
        t = t[0] or t[1]
        if t not in tables:
            errors.append(f'{cid}: reads {t}, which none of its sources collects')
    det = dets.get(WINDOWS.get(c.get('silent_after'), ''))
    if not det:
        errors.append(f"{cid}: no silence detection for its window {c.get('silent_after')}")
    elif f'[search {c["present"]} | stats count AS events | eval class="{cid}"]' not in ' '.join(det['search'].split()):
        errors.append(f'{cid}: its silence detection does not search what the register says')
    elif det.get('earliest') != f"-{c['silent_after']}":
        errors.append(f'{cid}: its silence detection does not look back {c["silent_after"]}')
if R.get('review', {}).get('report') not in reports:
    errors.append('review: the weekly review report does not exist')

# (2)
for p in R['paths']:
    if p['seen_by'] not in classes:
        errors.append(f"path {p['id']}: seen by {p['seen_by']}, which is not a class")
    if p['state'] == 'blocked' and p.get('detection') not in dets:
        errors.append(f"path {p['id']}: blocked, but no detection raises an attempt on it")
    if p.get('detection') and p['detection'] not in dets:
        errors.append(f"path {p['id']}: its detection {p['detection']} does not exist")

# (3)
risk_det = ' '.join(d['search'] for d in dets.values() if 'AADUserRiskEvents' in d['search'])
for r in R['risky_sign_ins']:
    if r.get('risk_event_type'):
        if f'"{r["risk_event_type"]}"' not in risk_det:
            errors.append(f"risky sign-in {r['pattern']}: no detection searches {r['risk_event_type']}")
    elif r.get('by') == 'none':
        if not r.get('reason'):
            errors.append(f"risky sign-in {r['pattern']}: nothing raises it, and it says no reason")
    elif r.get('by') not in dets:
        errors.append(f"risky sign-in {r['pattern']}: raised by {r.get('by')}, which does not exist")
parties = set(y('infra', 'identity', 'adaptive-access.yaml')['parties'])
for loc in R['tuning']['trusted_locations']:
    if loc not in parties:
        errors.append(f'tuning: {loc} is not a party in the adaptive access register')

# (4)
comp = R['compromise']
cd = dets.get(comp['detection'])
if not cd:
    errors.append(f"compromise: the detection {comp['detection']} does not exist")
else:
    for s in R['compromise_signals']:
        for t in s.get('risk_event_types') or []:
            if f'"{t}"' not in cd['search']:
                errors.append(f"compromise: the detection does not read the {s['id']} signal's {t}")
    if 'event=credential_exposure' not in cd['search'] or 'PodNamespace=dependency-track' not in cd['search']:
        errors.append('compromise: the detection does not read the credential exposure records from the CSSP and the leak service')
pb = y('infra', 'splunk', 'playbooks.yaml')['actions']
act = pb.get(comp['response'])
if not act or comp.get('irp_row') not in ([act['irp_row']] if isinstance(act['irp_row'], str) else act['irp_row']):
    errors.append('compromise: the response must be a SOAR action under the IRP row it names')

# (5)
for i in R['integration']:
    if i['source'] not in sources:
        errors.append(f"integration: {i['source']} is not a source")
    if not i.get('keeps'):
        errors.append(f"integration: {i['source']} keeps no identifier")

# (6)
for c in R['cloud_identity']:
    if c['by'] not in dets:
        errors.append(f"cloud identity: {c['watch']} is raised by {c['by']}, which does not exist")
lz = re.search(r'runner-landing-zone\s*=\s*"([0-9a-f-]+)"', text('infra', 'landing-zone', 'spokes', 'common.tfvars')).group(1)
for d in (dets[c['by']] for c in R['cloud_identity'] if c['by'] in dets):
    for pid in re.findall(r'Caller!="([0-9a-f-]{36})"', d['search']):
        if pid != lz:
            errors.append(f"{d['name']}: exempts {pid}, which is not the landing zone runner's principal")

# (7)
amp = text('tools', 'github', 'wiki', 'Account-Management-Plan.md')
s7 = amp[amp.find('## 7.'):amp.find('## 8.')]
if 'infra/detection/identity-events.yaml' not in s7:
    errors.append('AMP Section 7 does not link the identity threat detection register')

# (8)
ps = R.get('posture_score') or {}
comps = ps.get('components') or []
ids = {c.get('id') for c in comps}
for want in ('mfa-coverage', 'privileged-accounts', 'stale-and-orphaned-accounts', 'legacy-authentication', 'standing-entitlements'):
    if want not in ids:
        errors.append(f'posture score: no {want} component, which the design names')
sadd = text('docs', '03-sadd', '02-identity.md')
outcomes = set(re.findall(r'^### (ID-\d+\.\d+):', sadd, re.M))
for c in comps:
    if c.get('owner') not in outcomes:
        errors.append(f"posture score: {c.get('id')} is owned by {c.get('owner')}, which is not an Identity outcome")
    if not isinstance(c.get('weight'), (int, float)) or c['weight'] <= 0:
        errors.append(f"posture score: {c.get('id')} has no weight")
    if c.get('target') == c.get('worst'):
        errors.append(f"posture score: {c.get('id')} scores nothing, since its target is its worst value")
if sum(c.get('weight') or 0 for c in comps) != 100:
    errors.append('posture score: the weights must sum to 100')
if ps.get('cadence') != 'Periodic (Monthly)':
    errors.append('posture score: the score is built monthly, Periodic (Monthly)')
rep = {r['name']: r for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'reports', '*.yaml')) for r in yaml.safe_load(open(p, encoding='utf-8'))['reports']}.get(ps.get('report'))
hist = ps.get('history') or ''
if not rep:
    errors.append(f"posture score: the report {ps.get('report')} does not exist")
elif f'inputlookup append=true {hist}' not in rep['search'] or f'outputlookup {hist}' not in rep['search'] or ps.get('components_lookup', '') not in rep['search']:
    errors.append('posture score: the report must score against the components lookup and append to the history')
if hist not in text('infra', 'splunk', 'dashboards', 'identity-posture.yaml'):
    errors.append('posture score: the identity posture dashboard does not read the history')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(classes)} identity event classes watched, {len(R['paths'])} authentication paths, {len(R['risky_sign_ins'])} risky sign-in patterns, "
      f"{len(R['compromise_signals'])} compromise signals, {len(R['cloud_identity'])} cloud identity watches, and a posture score of {len(comps)} components")
