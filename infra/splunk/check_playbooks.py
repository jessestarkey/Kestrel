"""Check KESTREL's Splunk SOAR containment playbooks. RS-3.1.1 to RS-3.1.3, under IRP Section 5.

The rules:
  (1) Playbooks. Each runbook with a SOAR step has exactly one playbook, whose steps are the
      runbook's SOAR steps in order and whose IRP version is the runbook's. IDs are unique.
  (2) Actions. Every step is in the catalog, every catalog action is a SOAR action in
      threat-protection.yaml under the same IRP Section 5 row, or host isolation from the
      endpoint response baseline, and every row it names is in IRP Section 5's table.
  (3) Identities. Each platform an action calls has an identity, which holds no permission
      it lists as left out and none of the tenant-wide write grants. The Defender XDR
      identity matches the endpoint response baseline.
  (4) Guards. Every action that can disrupt a system names a guard that exists.
  (5) Approval. Each IRP Section 5 row's disruption maps to the approval class that runs it
      the same way. The deadlines and the timeout rule match IRP Section 5, and a CSSP run is
      reviewed by the next business day through a detection that exists.
  (6) Integration. Each step writes back enough to reconstruct the action, and the playbooks
      start from the SOAR server automation.yaml sends findings to.
  (7) Who runs them. The repository is the one the Containment Operator role reaches, and
      each group that runs playbooks holds that role.

Run from the repository root:
    python infra/splunk/check_playbooks.py [playbooks] [irp]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
P = yaml.safe_load(open(args[0] or os.path.join(HERE, 'playbooks.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


RB = y('infra', 'response', 'runbooks.yaml')['runbooks']
TP = y('infra', 'response', 'threat-protection.yaml')['actions']
EP = y('infra', 'endpoint', 'response.yaml')
AUTO = y('infra', 'splunk', 'automation.yaml')
ROLES = y('infra', 'identity', 'roles.yaml')
DET = {d['name'] for d in y('infra', 'splunk', 'detections', 'soar-playbooks.yaml')['detections']}
FORBIDDEN = {'User.ReadWrite.All', 'Application.ReadWrite.All', 'Directory.ReadWrite.All', 'RoleManagement.ReadWrite.Directory', 'Policy.ReadWrite.ConditionalAccess'}
errors = []

sec5 = re.search(r'^## 5\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec5 = sec5.group(0) if sec5 else ''
rows = {m.group(1).strip(): (m.group(2).strip(), m.group(3).strip())
        for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5.split('**Endpoint response.**', 1)[0], re.M)}
rows = {k: v for k, v in rows.items() if k != 'Action' and not set(k) <= {'-'}}

# (1) Playbooks.
cat = P.get('actions') or {}
pbs = P.get('playbooks') or []
ids = [p.get('id') for p in pbs]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: duplicate playbook ID')
by_rb = {}
for p in pbs:
    if p.get('runbook'):
        by_rb.setdefault(p['runbook'], []).append(p)
    elif not p.get('owner'):
        errors.append(f"{p.get('id')}: names no runbook and no owning activity")
    if not isinstance(p.get('version'), int) or p['version'] < 1:
        errors.append(f"{p.get('id')}: needs a version, starting at 1")
for r in RB:
    soar = [s['action'] for ph in r['phases'].values() for s in ph or [] if 'action' in s and str(TP.get(s['action'], {}).get('runs', '')).startswith('soar')]
    mine = by_rb.get(r['id'], [])
    if soar and len(mine) != 1:
        errors.append(f"{r['id']}: has SOAR steps, so it needs exactly one playbook, and has {len(mine)}")
    for p in mine:
        if p.get('steps') != soar:
            errors.append(f"{p['id']}: steps {p.get('steps')} are not runbook {r['id']}'s SOAR steps {soar}")
        if str(p.get('irp_version')) != str(r['irp_version']):
            errors.append(f"{p['id']}: carries IRP version {p.get('irp_version')}, but runbook {r['id']} was reviewed with {r['irp_version']}")
for rid in sorted(set(by_rb) - {r['id'] for r in RB}):
    errors.append(f'a playbook names runbook {rid}, which does not exist')

# (2) Actions.
for p in pbs:
    for s in p.get('steps') or []:
        if s not in cat:
            errors.append(f"{p.get('id')}: step {s} is not in the action catalog")
for name, a in cat.items():
    want = a.get('irp_row')
    want = want if isinstance(want, list) else [want]
    for row in want:
        if row not in rows:
            errors.append(f'{name}: runs under {row!r}, which is not a row of IRP Section 5')
    if name == 'host-isolate':
        if 'isolate' not in (EP.get('actions') or {}):
            errors.append('host-isolate: the endpoint response baseline has no isolate action')
    elif name not in TP or not str(TP[name].get('runs', '')).startswith('soar') or [TP[name].get('irp_row')] != want:
        errors.append(f'{name}: must be a SOAR action in threat-protection.yaml under the same IRP row')

# (3) Identities.
ids_ = P.get('identities') or {}
for name, a in cat.items():
    if a.get('platform') not in ids_:
        errors.append(f"{name}: calls {a.get('platform')}, which has no identity")
for k, i in ids_.items():
    held = set(i.get('permissions') or []) | set(i.get('roles') or [])
    if held & set(i.get('left_out') or []):
        errors.append(f'identity {k}: holds what it lists as left out: {sorted(held & set(i["left_out"]))}')
    if held & FORBIDDEN:
        errors.append(f'identity {k}: holds a tenant-wide write grant: {sorted(held & FORBIDDEN)}')
    if not i.get('left_out'):
        errors.append(f'identity {k}: names what a broader grant would have carried')
pi = EP.get('playbook_identity') or {}
dx = ids_.get('defender-xdr') or {}
if set(dx.get('permissions') or []) != set(pi.get('permissions') or []) or pi.get('app') not in str(dx.get('holder')):
    errors.append('identity defender-xdr: must match the playbook identity in infra/endpoint/response.yaml')

# (4) Guards.
for name, a in cat.items():
    rws = a['irp_row'] if isinstance(a['irp_row'], list) else [a['irp_row']]
    if any(rows.get(r, ('', ''))[0] == 'High' for r in rws):
        if not a.get('guard') or not os.path.exists(os.path.join(ROOT, a['guard'])):
            errors.append(f'{name}: can disrupt a system, so it names a guard that exists')

# (5) Approval.
ap = P.get('approval') or {}
cls = ap.get('classes') or {}
RUNS = {'Unattended': 'unattended', 'Security Team approval in the playbook': 'approval'}
for row, (disruption, how) in rows.items():
    c = cls.get(disruption.lower()) or {}
    if c.get('runs') != RUNS.get(how):
        errors.append(f"IRP Section 5 row {row!r}: runs {how}, but the {disruption.lower()} class runs {c.get('runs')}")
dl = ap.get('deadline_minutes') or {}
if 'within 15 minutes for severity 1 and within 1 hour otherwise' not in sec5 or dl.get(1) != 15 or any(dl.get(s) != 60 for s in (2, 3, 4)):
    errors.append('approval: deadlines must be 15 minutes for severity 1 and 1 hour otherwise, as IRP Section 5 says')
if ap.get('on_timeout') != 'held' or 'the action stays held' not in sec5:
    errors.append('approval: an undecided action stays held, as IRP Section 5 says')
co = ap.get('cssp_override') or {}
if co.get('review_by') != 'next business day' or 'by the next business day' not in sec5 or co.get('review_detection') not in DET:
    errors.append('approval: a CSSP run is reviewed by the next business day, through a detection that exists')
for f in ('approver', 'decision', 'decided_at'):
    if f not in (ap.get('decision_fields') or []):
        errors.append(f'approval: the decision record must carry {f}')

# (6) Integration.
wb = P.get('writeback') or {}
for f in ('playbook', 'playbook_version', 'action', 'class', 'target', 'run_by', 'decision', 'approver', 'result'):
    if f not in (wb.get('fields') or []):
        errors.append(f'writeback: every step must record {f}')
if 'Jira Service Management' not in str(wb.get('to')) or 'refused' not in str(wb.get('when')):
    errors.append('writeback: every step, refused ones included, writes to the incident record')
if (P.get('soar') or {}).get('server') != AUTO['soar']['server']:
    errors.append('soar: the playbooks run on the server automation.yaml sends findings to')

# (7) Who runs them.
role = next((r for r in ROLES['custom_roles'].get('soar', []) if r['role'] == 'KESTREL Containment Operator'), {})
if (P.get('soar') or {}).get('repository') not in (role.get('repositories') or []):
    errors.append('soar: the repository must be the one the Containment Operator role reaches')
groups = {g['group']: g for g in ROLES['groups']}
for g in (P.get('soar') or {}).get('run_by') or []:
    if 'soar/KESTREL Containment Operator' not in (groups.get(g) or {}).get('roles', []):
        errors.append(f'{g}: runs playbooks, so it must hold the Containment Operator role')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(pbs)} playbooks match their runbooks, {len(cat)} actions under IRP Section 5 rows, and {len(ids_)} least-privilege identities')
