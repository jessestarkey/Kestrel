"""Check KESTREL's behavior analytics. DE-1.6.1 to DE-1.6.3.

The rules:
  (1) The PSO, program counsel, and the privacy officer have each approved the monitored
      population, retention, and visibility, each with a record that exists, before
      profiling starts.
  (2) The person population is every category the directory report writes, and the
      non-person population is the category render.py gives every non-person entity. A
      category left out names what watches it instead.
  (3) The profile window spans at least a quarter, and the features report keeps that
      window. The scoring report holds a principal with less history than the minimum to
      its peers.
  (4) The scoring report adds every signal at its weight and nothing else, decays the
      running score by the register's factor, and sets each tier at its value, in
      ascending order. The non-person detection and the person alert fire from the
      investigation tier.
  (5) No detection reads a person's score, so a person's score raises no finding. The
      view opens only to admin and the reviewers' role, the role the Data focus area's
      insider risk view admits, and every alert mails only the reviewers' address.
  (6) The correlation report reads every indicator class from its record, starts from the
      register's tier, and opens a case at the register's number of classes. Every class
      named by a detection names one that exists.
  (7) The investigation workflow runs triage, referral, the hub, the decision, and the
      incident in that order. The hub includes the PSO, program counsel, and the privacy
      officer, the incident runs under IRP Section 2, and its record exists.
  (8) CMP Section 11 states the window, the decay, every weight and tier, and the
      register, and IRP Section 2 names the referral request.

Run from the repository root: python infra/detection/check_behavior.py [behavior.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPLUNK = os.path.join(ROOT, 'infra', 'splunk')
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
y = lambda *p: yaml.safe_load(open(os.path.join(*p), encoding='utf-8'))
reg = y(sys.argv[1]) if len(sys.argv) > 1 else y(HERE, 'behavior.yaml')
reports = {r['name']: r for f in glob.glob(os.path.join(SPLUNK, 'reports', '*.yaml')) for r in y(f)['reports']}
detections = {d['name']: d for f in glob.glob(os.path.join(SPLUNK, 'detections', '*.yaml')) for d in y(f)['detections']}
view = next((d for d in (y(f) for f in glob.glob(os.path.join(SPLUNK, 'dashboards', '*.yaml')))
             if d['id'] == reg['visibility']['view']), None)
page = lambda name, head: ' '.join(open(os.path.join(WIKI, name), encoding='utf-8').read().replace('\r\n', '\n')
                                   .split(head)[1].split('\n## ')[0].split())
cmp_ = page('Configuration-Management-Plan.md', '## 11. Traffic Inspection Tuning')
irp = page('Incident-Response-Plan.md', '## 2. Incident Classification')
errors = []


def search_of(name):
    r = reports.get(name)
    if not r:
        errors.append(f'the report {name!r} is missing')
        return ''
    return ' '.join(r['search'].split())


# (1) Approval.
ap = reg['approval']
parties = {a['party'] for a in ap.get('approved_by') or []}
for need in ('the PSO', 'program counsel', 'the privacy officer'):
    if need not in parties:
        errors.append(f'approval: {need} has not approved the monitoring')
for a in ap.get('approved_by') or []:
    if not os.path.exists(os.path.join(ROOT, a.get('record') or 'missing')):
        errors.append(f"approval: {a['party']}'s record is missing")
if ap.get('profiling') != 'approved':
    errors.append('approval: profiling starts only once approved')

# (2) Population.
pop = reg['population']
dir_report = search_of('Directory identities for Enterprise Security')
written = set(re.findall(r'\),\s*"(\w+)"', dir_report.split('eval category=case(', 1)[-1].split('| eval priority')[0]))
if set(pop['person']['categories']) != written:
    errors.append(f"population: the person categories {pop['person']['categories']} differ from those the directory report writes, {sorted(written)}")
render = open(os.path.join(SPLUNK, 'render.py'), encoding='utf-8').read()
npe_cats = set(re.findall(r"'category': '(\w+)'", render.split('def es_lookups', 1)[1].split('\ndef ', 1)[0]))
covered = set(pop['person']['categories']) | set(pop['non_person']['categories'])
for c in sorted(npe_cats - covered):
    lo = pop.get('left_out') or {}
    if c not in lo.get('categories', []) or not lo.get('watched_by'):
        errors.append(f'population: render.py writes category {c}, which is neither monitored nor left out with a reason')

# (3) The window.
prof = reg['profile']
features, baseline, score = (search_of(n) for n in ('Behavior features by principal', 'Behavior profiles by principal', 'Behavior scores by principal'))
if prof['window_days'] < 90:
    errors.append('profile: the window must span at least a quarter')
if f"relative_time(now(), \"-{prof['window_days']}d@d\")" not in features:
    errors.append(f"profile: the features report does not keep {prof['window_days']} days")
if f"days_seen >= {prof['min_history_days']}" not in score:
    errors.append(f"profile: the scoring report does not hold a principal with under {prof['min_history_days']} days to its peers")
for f, s in ((prof['daily'], features), (prof['baselines'], baseline)):
    if f'outputlookup {f}' not in s:
        errors.append(f'profile: {f} is not written by its report')

# (4) Scoring.
sc = reg['scoring']
for s in sc['signals']:
    if not re.search(rf"s_{s['id']}=if\([^,]+(?:\([^)]*\)[^,]*)*, {s['weight']}, 0\)", score):
        errors.append(f"scoring: the report does not add {s['id']} at {s['weight']}")
used = set(re.findall(r's_(\w+)=if\(', score))
if used != {s['id'] for s in sc['signals']}:
    errors.append(f"scoring: the report scores {sorted(used)}, not the register's signals")
m = re.search(r'eval daily=([^|]+)', score)
if not m or set(re.findall(r's_(\w+)', m.group(1))) != used:
    errors.append("scoring: the day's score is not the sum of every signal")
if score.count(f"* {sc['decay']}") < 2 or not 0 < sc['decay'] < 1:
    errors.append(f"scoring: the running score does not decay by {sc['decay']}, for active and quiet principals alike")
ats = [t['at'] for t in sc['tiers']]
if ats != sorted(ats) or len(set(ats)) != len(ats):
    errors.append('scoring: the tiers must ascend')
for t in sc['tiers']:
    if f"score >= {t['at']}, \"{t['id']}\"" not in score:
        errors.append(f"scoring: the report does not set {t['id']} at {t['at']}")
if f"outputlookup {sc['scores']}" not in score:
    errors.append('scoring: the scores lookup is not written by the scoring report')
upper = [t['id'] for t in sc['tiers'] if t['at'] >= next(x['at'] for x in sc['tiers'] if x['id'] == 'investigate')]
fires = 'tier IN (' + ', '.join(f'"{t}"' for t in upper) + ')'
npe = detections.get(reg['visibility']['npe_detection'])
if not npe or fires not in npe['search'] or 'category="non_person"' not in npe['search']:
    errors.append('scoring: the non-person detection must fire from the investigation tier on non-person entities only')
alert = reports.get('Person behavior scores at the investigation tier') or {}
if fires not in ' '.join(alert.get('search', '').split()) or 'category!="non_person"' not in alert.get('search', ''):
    errors.append('scoring: the person alert must fire from the investigation tier on people only')

# (5) Visibility.
vis = reg['visibility']
for name, d in detections.items():
    if sc['scores'] in d['search'] and 'category="non_person"' not in d['search']:
        errors.append(f'visibility: {name} reads a person\'s score, which must never raise a finding')
dlp_role = y(ROOT, 'infra', 'dlp', 'insider-risk.yaml')['role']
if vis['role'] != dlp_role:
    errors.append("visibility: the reviewers' role differs from the insider risk view's")
if not view or sorted(view.get('readers') or []) != sorted(['admin', vis['role']]):
    errors.append("visibility: the behavior view opens only to admin and the reviewers' role")
for r in reports.values():
    if r.get('alert') and sc['scores'] in r['search'] and r['alert'].get('to') != vis['alert_to']:
        errors.append(f"visibility: {r['name']} mails someone other than the reviewers")

# (6) Correlation.
co = reg['correlation']
corr = search_of(co['report'])
for c in co['classes']:
    for key in ('from', 'also'):
        src = c.get(key)
        if not src:
            continue
        if src in detections:
            if f'"KESTREL - {src}"' not in corr:
                errors.append(f"correlation: the report does not read {c['id']} from {src!r}")
        elif src not in corr:
            errors.append(f"correlation: the report does not read {c['id']} from {src!r}")
        if not src.endswith('.csv') and '=' not in src and src not in detections:
            errors.append(f"correlation: {src!r} is not a detection that exists")
tiers = [t['id'] for t in sc['tiers']]
from_tiers = tiers[tiers.index(co['from_tier']):]
if 'tier IN (' + ', '.join(f'"{t}"' for t in from_tiers) + ')' not in corr:
    errors.append(f"correlation: the report does not start from the {co['from_tier']} tier")
if f"classes >= {co['min_classes']}" not in corr or f'outputlookup {co["cases"]}' not in corr:
    errors.append(f"correlation: a case opens at {co['min_classes']} classes, written to {co['cases']}")
if reports.get(co['report'], {}).get('earliest') != f"-{co['window_days']}d@d":
    errors.append(f"correlation: the report reads {co['window_days']} days")

# (7) Investigation.
inv = reg['investigation']
if [s['step'] for s in inv['steps']] != ['triage', 'refer', 'hub', 'decide', 'incident']:
    errors.append('investigation: the steps run triage, refer, hub, decide, incident')
hub = next((s for s in inv['steps'] if s['step'] == 'hub'), {})
for need in ('the PSO', 'program counsel', 'the privacy officer'):
    if need not in hub.get('who', ''):
        errors.append(f'investigation: the hub does not include {need}')
inc = next((s for s in inv['steps'] if s['step'] == 'incident'), {})
if 'IRP Section 2' not in inc.get('does', ''):
    errors.append('investigation: a substantiated case runs as an incident under IRP Section 2')
if not os.path.exists(os.path.join(ROOT, inv.get('record') or 'missing')):
    errors.append("investigation: the PSO's referral intake record is missing")

# (8) The plans.
need = [f"{prof['window_days']} days", str(sc['decay']), 'behavior.yaml'] + [str(t['at']) for t in sc['tiers']] + \
       [str(s['weight']) for s in sc['signals']]
for phrase in need:
    if phrase not in cmp_:
        errors.append(f'CMP Section 11 does not state {phrase!r}')
if inv['referral_request'] not in irp:
    errors.append(f"IRP Section 2 does not name the {inv['referral_request']} request")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Behavior analytics: {len(sc['signals'])} signals over a {prof['window_days']}-day profile, tiers at "
      f"{', '.join(str(a) for a in ats)}, and {len(co['classes'])} indicator sources correlated into cases.")
