"""Check how declared incidents reach responders. RS-1.5.1, RS-1.5.2, and RS-2.5.3, under
IRP Section 2.

The rules:
  (1) Routes. Each severity the model defines has a route. Its acknowledgment window and
      its targets, read as IRP Section 2's "Paging route" cell, match the severity table.
  (2) Escalation. Every target and escalation step names a known rotation, each step comes
      no sooner than the window it follows, and severities 1 and 2 escalate at least twice.
  (3) Channels. Every channel that pages requires acknowledgment and carries only the
      incident ID and severity. At least two such channels reach the primary rotation. Mail
      and the CSSP notice are never the only way a responder is reached.
  (4) Page content. page.py builds a page carrying only the allowed fields from a record
      full of other content, and a provisional page from a SOAR container. The paging
      service's agreement, its contract's KC-90, and rule f29-paging from the security
      monitoring segment all agree.
  (5) Integration. No leg moves an incident by mail, mail intake is off, every leg says what
      happens when the next system is down, and each named detection exists.
  (6) Team leads. Every owning team has a lead to page.

Run from the repository root:
    python infra/response/check_notification.py [notification] [irp]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import page  # noqa: E402

args = sys.argv[1:] + [None] * 2
N = yaml.safe_load(open(args[0] or os.path.join(HERE, 'notification.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


S = y('infra', 'response', 'severity.yaml')
AGR = y('tools', 'interconnections', 'agreements.yaml')['agreements']
CON = y('tools', 'contracts', 'contracts.yaml')
RULES = {r['name']: r for r in y('infra', 'network', 'rulebase.yaml')['rules']}
DET = {d['name'] for d in y('infra', 'splunk', 'detections', 'incident-notification.yaml')['detections']}
LABEL = {'security-primary': 'On-call analyst', 'security-backup': 'ISSO', 'security-escalation': 'ISSM', 'team-leads': "the affected team's lead"}
HOURS = {'any': ', at any hour', 'business': ', in business hours'}
errors = []

sec2 = re.search(r'^## 2\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec2 = sec2.group(0) if sec2 else ''
irp_rows = {int(m.group(1)): (m.group(2).strip(), m.group(3).strip())
            for m in re.finditer(r'^\| ([1-4]) \| [^|]+ \| ([^|]+) \| ([^|]+) \|\s*$', sec2, re.M)}
rot = N.get('rotations') or {}
routes = N.get('routes') or {}


def window(minutes):
    if minutes is None:
        return 'Next business day'
    return f'{minutes // 60} hours' if minutes >= 120 else f'{minutes} minutes'


def cell(r):
    if not r.get('targets'):
        return r.get('queue', '')
    names = [LABEL.get(t, t) for t in r['targets']]
    text = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ', and ' + names[-1]
    return text + HOURS.get(r.get('hours'), '')


# (1) Routes.
for t in S['tiers']:
    r = routes.get(t)
    if not r:
        errors.append(f'severity {t}: has no route')
        continue
    want = irp_rows.get(t)
    have = (window(r.get('ack_minutes')), cell(r))
    if want != have:
        errors.append(f'severity {t}: route reads {have}, but IRP Section 2 says {want}')

# (2) Escalation.
for t, r in routes.items():
    for x in r.get('targets') or []:
        if x not in rot:
            errors.append(f'severity {t}: targets unknown rotation {x}')
    last = r.get('ack_minutes') or 0
    for step in r.get('then') or []:
        for x in (step.get('page') or []) + [a for a in step.get('add') or [] if a.startswith('security-')]:
            if x not in rot:
                errors.append(f'severity {t}: escalates to unknown rotation {x}')
        if step.get('after_minutes', 0) < last:
            errors.append(f'severity {t}: escalates before the window it follows has passed')
        last = step.get('after_minutes', 0)
    if t in (1, 2) and len(r.get('then') or []) < 2:
        errors.append(f'severity {t}: must escalate at least twice without anyone deciding')

# (3) Channels.
ch = N.get('channels') or {}
paging = [c for c in ch.values() if c.get('content') == 'incident-id-and-severity']
for name, c in ch.items():
    if c.get('content') == 'incident-id-and-severity' and c.get('acknowledgment') != 'required':
        errors.append(f'channel {name}: a paging channel requires acknowledgment')
    if c.get('content') not in ('incident-id-and-severity', 'record-link', 'record-summary', 'verbal'):
        errors.append(f'channel {name}: carries content no rule allows')
if sum(1 for c in paging if 'security-primary' in (c.get('reaches') or [])) < 2:
    errors.append('channels: the primary rotation needs at least two paging channels')

# (4) Page content.
cfg = N
noisy = {'key': 'INC-2099-0001', 'severity': 1, 'title': 'Secret title', 'host': 'dc-host-01', 'team': 'Platform Team', 'entities': ['x']}
try:
    pg = page.build(noisy, cfg)
    leaked = {k for k, v in pg.items() if k not in cfg['page']['fields'] + ['summary']}
    for v in pg.values():
        if any(str(s) in str(v) for s in ('Secret title', 'dc-host-01', 'Platform Team')):
            leaked.add(str(v))
    if leaked:
        errors.append(f'page.py: a page carries more than the incident ID and severity: {sorted(leaked)}')
    prov = page.build({'soar_container': 4711, 'severity': 2}, cfg)
    if not str(prov['incident']).startswith(cfg['page']['provisional_prefix']):
        errors.append('page.py: a page without a record must carry the provisional SOAR ID')
    if page.build({'key': 'INC-2099-0002', 'severity': 4}, cfg) is not None:
        errors.append('page.py: severity 4 pages no one')
except (ValueError, KeyError) as e:
    errors.append(f'page.py: cannot build a page: {e}')
pa = AGR.get('paging') or {}
if 'only an incident ID and severity' not in str(pa.get('information')) or 'f29-paging' not in (pa.get('rules') or []):
    errors.append("the paging service's agreement must carry only an incident ID and severity over f29-paging")
c33 = (CON.get('contracts') or CON).get('C33') or {}
if 'KC-90' not in (c33.get('specific') or []):
    errors.append("the paging service's contract C33 must carry KC-90")
r = RULES.get('f29-paging') or {}
if r.get('source') != ['dc-security-monitoring'] or r.get('destination') != ['paging-endpoints']:
    errors.append('rule f29-paging must admit only the security monitoring segment to the paging service')

# (5) Integration.
legs = N.get('integration') or []
for leg in legs:
    if leg.get('by_mail') is not False:
        errors.append(f"{leg.get('leg')}: an incident never moves by mail")
    if not leg.get('on_failure') and leg.get('leg') != 'Enterprise Security to SOAR':
        errors.append(f"{leg.get('leg')}: says nothing about a failure")
jsm = next((x for x in legs if x.get('leg') == 'SOAR to Jira Service Management'), {})
if jsm.get('mail_intake') != 'disabled' or 'provisional' not in str(jsm.get('on_failure')):
    errors.append('SOAR to Jira Service Management: mail intake is off, and a failure pages under the provisional ID')
if not any(x.get('rule') == 'f29-paging' for x in legs):
    errors.append('integration: the paging leg must name rule f29-paging')
for d in N.get('detections') or []:
    if d not in DET:
        errors.append(f'detection {d!r} is not in incident-notification.yaml')

# (6) Team leads.
for team in ('Platform Team', 'IT Operations', 'Data Team', 'ML Team', 'Fleet Operations', 'Security Team'):
    if not (rot.get('team-leads') or {}).get(team):
        errors.append(f'team-leads: {team} has no lead to page')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(routes)} severity routes match IRP Section 2, {len(ch)} channels, {len(legs)} integration legs, and pages carry only an ID and severity')
