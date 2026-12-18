"""Check KESTREL's terms with its CSSP and its directive record. RS-1.7.1 to RS-1.7.4.

The rules:
  (1) The agreement names a provider in the provider register, its document, its owner,
      and an annual review.
  (2) Every function in the division gives both the CSSP's part and KESTREL's, the
      division covers monitoring, triage, declaration, containment, and reporting, and
      the IRP's Section 8 table lists exactly the same functions.
  (3) The telemetry terms match Splunk's feed: the same receiver, every index, the same
      stall alert, and the CSSP's retention, which never counts toward AU-11.
  (4) Incidents reach the CSSP at declaration with a fallback channel, directives are
      acknowledged within a day and tracked, and an unmet directive goes to the AO.
  (5) Every directive has its receipt, summary, deadline, and an owning team. A closed
      directive has its closing date and evidence, and one closed after its deadline
      records when it went to the AO.
  (6) Advisories arrive as STIX over TAXII on F31, are pulled more often than their stall
      alert, land on matching incident records with the rest queued, and the stall
      detection exists with the same threshold. An assistance request opens from the
      incident record, carries the CSSP's ticket and status back, and has a fallback.
      RS-1.7.4.

Run from the repository root: python tools/cssp/check.py [agreement] [irp-page]
"""
import datetime as dt, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
a = yaml.safe_load(open(args[0] or os.path.join(HERE, 'agreement.yaml'), encoding='utf-8'))
irp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
providers = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'inherited', 'providers.yaml'), encoding='utf-8'))['providers']
splunk = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'platform.yaml'), encoding='utf-8'))
TEAMS = {'Platform Team', 'Security Team', 'IT Operations', 'Data Team', 'ML Team', 'Fleet Operations', 'Program Office'}
errors = []

# (1) The agreement.
ag = a.get('agreement') or {}
if ag.get('provider') not in providers or providers[ag['provider']].get('kind') != 'service provider':
    errors.append('the agreement must name a service provider in the provider register')
if not ag.get('document') or not ag.get('owner') or ag.get('review') != 'annual':
    errors.append('the agreement needs its document, an owner, and an annual review')

# (2) The division, and the IRP's copy of it.
div = a.get('division') or []
funcs = [d.get('function') for d in div]
for d in div:
    if not d.get('cssp') or not d.get('kestrel'):
        errors.append(f"{d.get('function')}: the division must give both the CSSP's part and KESTREL's")
for f in ('Monitoring', 'Triage', 'Incident declaration', 'Containment', 'Reporting'):
    if f not in funcs:
        errors.append(f'the division must cover {f.lower()}')
sec = re.search(r'^## 8\. .*?(?=^## )', irp, re.S | re.M)
rows = re.findall(r'^\| ([^|]+?) \| [^|]+ \| [^|]+ \|\s*$', sec.group(0), re.M) if sec else []
table = [r for r in rows if r not in ('Function', '---')]
if sorted(table) != sorted(funcs):
    errors.append(f'IRP Section 8 lists {sorted(table)}, but the agreement divides {sorted(funcs)}')

# (3) Telemetry against Splunk's feed.
t, feed = a.get('telemetry') or {}, splunk.get('cssp_telemetry') or {}
if t.get('receiver') != feed.get('receiver') or t.get('scope') != 'every index' or feed.get('indexes') != 'all':
    errors.append("the agreement's receiver and scope must match Splunk's feed to the CSSP")
if t.get('stall_alert_minutes') != feed.get('stall_minutes'):
    errors.append("the agreement's stall alert must match the feed's")
if t.get('retention_days') != feed.get('receiver_retention_days') or feed.get('counts_toward_au11') is not False:
    errors.append("the CSSP's retention must match the feed's, and never count toward AU-11")

# (4) Reporting and directives.
rep = a.get('reporting') or {}
to = rep.get('to_cssp') or {}
if not to.get('channel') or 'declaration' not in str(to.get('when', '')) or not to.get('fallback'):
    errors.append('incidents must reach the CSSP at declaration, with a fallback channel')
dirs = rep.get('directives') or {}
if not dirs.get('tracked_in') or dirs.get('acknowledge_within_hours', 99) > 24 or 'AO' not in str(dirs.get('unmet', '')):
    errors.append('directives must be acknowledged within a day, tracked, and taken to the AO when unmet')


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


# (5) Each directive.
for d in a.get('directives') or []:
    did = d.get('id', '?')
    if not all(d.get(k) for k in ('received', 'summary', 'deadline', 'owner')):
        errors.append(f'{did}: needs its receipt, summary, deadline, and owner')
        continue
    if re.split(r',| \(', d['owner'])[0] not in TEAMS:
        errors.append(f"{did}: owner {d['owner']} is not a KESTREL team")
    if day(d['deadline']) < day(d['received']):
        errors.append(f'{did}: its deadline falls before it was received')
    if d.get('status') == 'closed':
        if not d.get('closed') or not d.get('evidence'):
            errors.append(f'{did}: a closed directive needs its closing date and evidence')
        elif day(d['closed']) > day(d['deadline']) and not d.get('escalated_to_ao'):
            errors.append(f'{did}: closed after its deadline without going to the AO')
    elif d.get('status') != 'open':
        errors.append(f'{did}: status must be open or closed')

# (6) Advisories and assistance. RS-1.7.4.
adv, asst = a.get('advisories') or {}, a.get('assistance') or {}
if 'TAXII' not in str(adv.get('feed', '')) or adv.get('flow') != 'F31':
    errors.append('advisories must arrive as STIX over TAXII on F31')
if not adv.get('lands_on') or not adv.get('unmatched') or not adv.get('match_on'):
    errors.append('advisories must land on matching incident records, with the rest queued')
stall = adv.get('stall_alert_minutes') or 0
if not adv.get('pull_minutes') or adv['pull_minutes'] >= stall:
    errors.append('advisories must be pulled more often than their stall alert')
dets = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'cssp-feed.yaml'), encoding='utf-8'))['detections']
det = next((d for d in dets if d.get('name') == adv.get('stall_detection')), None)
if not det or det.get('earliest') != f'-{stall}m':
    errors.append(f"the advisory stall detection must exist and look back {stall} minutes")
if not all(asst.get(k) for k in ('request_type', 'opened_from', 'channel', 'returns', 'fallback')):
    errors.append('an assistance request opens from the incident record, returns the CSSP\'s ticket and status, and has a fallback')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
ds = a.get('directives') or []
print(f"{len(funcs)} functions divided with the CSSP and matched in the IRP, feed terms matched to Splunk, advisories and assistance automated, "
      f"{len(ds)} directives ({sum(1 for d in ds if d.get('status') == 'open')} open).")
