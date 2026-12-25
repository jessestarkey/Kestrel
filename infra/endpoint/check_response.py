"""Check KESTREL's endpoint response baseline. DI-5.5.1 to DI-5.5.6.

The rules:
  (1) Device groups have unique tags and ranks running from 1, with Ungrouped devices
      last. The Tier 0 group ranks first, runs no automated response, and no playbook
      isolates there, and the same holds for Ungrouped devices. Every automation level is
      one of Microsoft's. A group a playbook may isolate names an IRP Section 5 row that
      runs the same way: unattended for automatic, with approval for approval. Only the
      non-production group is automatic.
  (2) The defender_endpoint role tags exactly the coverage baseline's Tier 0 classes'
      inventory groups as Tier 0, and sets every tag a device group matches on.
  (3) Every device group names a role that reaches it. The Tier 0 role is held by a Tier 0
      group of the identity baseline, and reaches the Tier 0 group and Ungrouped devices
      only. The other role reaches neither. No role grants a permission it leaves out,
      and each leaves out Core security settings, which changes tamper protection. The
      responders' groups hold no Entra directory role, which would reach every device group.
      Each role matches its custom role in the identity baseline, held by its group.
  (4) Every action names its activity and systems. Isolation names what it keeps, its
      release criteria, and raises an alert before Microsoft's automatic release. An
      action Microsoft offers on Windows only says what covers RHEL.
  (5) Every library script exists in response-scripts/, matches its system, keeps to
      Microsoft's name characters, and is under the US Government 5 MB library limit.
      Unsigned script execution stays off.
  (6) Every XDR source names a Splunk source that exists. A source Defender XDR does not
      correlate says why, and the Defender XDR incident joins the record in automation.yaml.
  (7) The playbook identity holds only read and isolate, and its guard exists.
  (8) CMP Section 7 and IRP Section 5 link this register, and the IRP lists each row.
  (9) Automated response names its remediation actions, is approved by a responder group
      reading the queue before Microsoft's timeout, and needs approval for a wide
      expansion. Attack disruption excludes every group a playbook may not isolate, a
      policy application keeps device containment off production, and the break-glass
      accounts are never disabled automatically. CMP Section 7 states the boundaries.
  (10) Live response runs only under the roles named, which are the only roles granting
      it, each held by a group activated through PIM for Groups with a ticket. The
      incident pattern takes an incident record ID, every session is recorded in its
      command log and the Action center, an API session names its incident, sessions are
      reconciled weekly by a standing group, and CMP Section 7 states the procedure.

Run from the repository root: python infra/endpoint/check_response.py [response.yaml] [irp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'response.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
CMP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
cov = yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))
idr = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'privileged.yaml'), encoding='utf-8'))
bg = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'break-glass.yaml'), encoding='utf-8'))
src = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))
auto = open(os.path.join(ROOT, 'infra', 'splunk', 'automation.yaml'), encoding='utf-8').read()
# The test points RESPONSE_DEFENDER at an edited copy of the sensor role's defaults.
role_defaults = yaml.safe_load(open(os.environ.get('RESPONSE_DEFENDER') or os.path.join(
    ROOT, 'infra', 'ansible', 'roles', 'defender_endpoint', 'defaults', 'main.yml'), encoding='utf-8'))
errors = []
LEVELS = {'No automated response', 'Semi - require approval for all folders', 'Semi - require approval for core folders remediation',
          'Semi - require approval for non-temp folders remediation', 'Full - remediate threats automatically'}
UNGROUPED = 'Ungrouped devices (default)'

# (1) Device groups.
groups = reg.get('device_groups') or []
ranked = [g for g in groups if g.get('name') != UNGROUPED]
if [g.get('rank') for g in ranked] != list(range(1, len(ranked) + 1)):
    errors.append('device groups must rank from 1 in order, each once')
if not groups or groups[-1].get('name') != UNGROUPED:
    errors.append(f'{UNGROUPED} must be listed, and last, since its rank cannot change')
tags = [g.get('tag') for g in ranked]
if len(set(tags)) != len(tags) or not all(tags):
    errors.append('every ranked device group matches on its own tag')
tier0 = ranked[0] if ranked else {}
sec5 = IRP.split('## 5. Containment Authorities', 1)[-1].split('\n## ', 1)[0]
rows = {m.group(1).strip(): m.group(3).strip() for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5, re.M)}
for g in groups:
    n = g.get('name')
    if g.get('automation') not in LEVELS:
        errors.append(f"{n}: automation level {g.get('automation')!r} is not one of Microsoft's")
    p = g.get('playbook')
    if p not in ('automatic', 'approval', 'prohibited'):
        errors.append(f'{n}: playbook must be automatic, approval, or prohibited')
    elif p == 'prohibited':
        if not g.get('reason'):
            errors.append(f'{n}: says no playbook isolates here, without the reason')
    else:
        how = rows.get(g.get('irp_row', ''))
        if how is None:
            errors.append(f"{n}: names no IRP Section 5 row, or one the IRP lacks: {g.get('irp_row')!r}")
        elif p == 'automatic' and how != 'Unattended':
            errors.append(f'{n}: is automatic under a row that runs {how}')
        elif p == 'approval' and 'approval' not in how:
            errors.append(f'{n}: needs approval under a row that runs {how}')
    if p == 'automatic' and 'Non-Production' not in str(n):
        errors.append(f'{n}: only the non-production group may isolate unattended')
for g in (tier0, groups[-1] if groups else {}):
    if g.get('automation') != 'No automated response' or g.get('playbook') != 'prohibited':
        errors.append(f"{g.get('name')}: runs no automated response, and no playbook isolates there")
if tier0.get('tag') != 'KESTREL-T0':
    errors.append('the Tier 0 device group must rank first, on the KESTREL-T0 tag')

# (2) The tag the sensor role sets.
t0_groups = {grp for c in cov.get('classes') or [] if c.get('tier') == 'tier0' for grp in c.get('groups') or []}
if set(role_defaults.get('defender_endpoint_tier0_groups') or []) != t0_groups:
    errors.append(f"the defender_endpoint role must tag exactly the Tier 0 classes' groups as Tier 0, {sorted(t0_groups)}")
expr = str(role_defaults.get('defender_endpoint_device_tag', ''))
for t in tags:
    if f"'{t}'" not in expr:
        errors.append(f'the defender_endpoint role never sets the tag {t}')

# (3) Roles.
roles = {r.get('name'): r for r in reg.get('roles') or []}
id_groups = {g['group']: g for g in idr.get('groups') or []}
for g in groups:
    r = roles.get(g.get('role'))
    if not r or g.get('name') not in (r.get('device_groups') or []):
        errors.append(f"{g.get('name')}: its role {g.get('role')!r} does not reach it")
for n, r in roles.items():
    held = id_groups.get(r.get('group'))
    scope = set(r.get('device_groups') or [])
    if not held:
        errors.append(f"{n}: its group {r.get('group')!r} is not in the identity baseline")
        continue
    if set(r.get('permissions') or []) & set(r.get('left_out') or []):
        errors.append(f'{n}: grants a permission it says it leaves out')
    if 'Core security settings (Manage)' not in (r.get('left_out') or []):
        errors.append(f'{n}: must leave out Core security settings (Manage), which changes tamper protection')
    if any(x.startswith('entra/') for x in held.get('roles') or []) and held.get('tier') != 'tier0':
        errors.append(f"{r['group']}: holds an Entra directory role, which reaches every device group")
    if {tier0.get('name'), UNGROUPED} & scope:
        if held.get('tier') != 'tier0' or scope - {tier0.get('name'), UNGROUPED}:
            errors.append(f'{n}: reaches Tier 0, so a Tier 0 group must hold it and it reaches nothing else')
    cat = next((c for c in (idr.get('custom_roles') or {}).get('defender') or [] if c.get('role') == n), None)
    if not cat or set(cat.get('device_groups') or []) != scope or set(cat.get('permissions') or []) != set(r.get('permissions') or []) \
            or f'defender/{n}' not in held.get('roles', []):
        errors.append(f"{n}: must match its custom role in the identity baseline, held by {r['group']}")
    unknown = scope - {g.get('name') for g in groups}
    if unknown:
        errors.append(f'{n}: reaches device groups that do not exist, {sorted(unknown)}')

# (4) Actions.
actions = reg.get('actions') or {}
for k in ('isolate', 'device_remediation', 'file_quarantine', 'file_restore'):
    a = actions.get(k)
    if not a or not re.fullmatch(r'DI-5\.5\.\d', str(a.get('activity'))) or not set(a.get('os') or []) <= {'windows', 'rhel'} or not a.get('os'):
        errors.append(f'{k}: must name its activity and the systems it works on')
        continue
    if a['os'] == ['windows'] and not a.get('other_os'):
        errors.append(f'{k}: works on Windows only, without saying what covers RHEL')
iso = actions.get('isolate') or {}
if not iso.get('keeps') or len(iso.get('release_when') or []) < 2:
    errors.append('isolate: must name what stays connected and at least two release criteria')
if not 0 < iso.get('alert_after_days', 0) < iso.get('auto_release_days', 0):
    errors.append("isolate: must alert before Microsoft's automatic release")

# (5) The live response library.
lib = reg.get('library') or []
EXT = {'windows': '.ps1', 'rhel': '.sh'}
for s in lib:
    name = str(s.get('name'))
    path = os.path.join(HERE, 'response-scripts', name)
    if not re.fullmatch(r'[A-Za-z0-9._-]+', name):
        errors.append(f'{name}: live response names use only letters, digits, -, _, and .')
    if not os.path.isfile(path):
        errors.append(f'{name}: not in response-scripts/')
    elif os.path.getsize(path) >= 5 * 1024 * 1024:
        errors.append(f'{name}: over the 5 MB library limit')
    if not name.endswith(EXT.get(s.get('os'), '-')) or not s.get('does'):
        errors.append(f'{name}: its extension must match its system, and it must say what it does')
listed = {s.get('name') for s in lib}
for f in os.listdir(os.path.join(HERE, 'response-scripts')):
    if f not in listed:
        errors.append(f'response-scripts/{f}: not in the library')
if (reg.get('settings') or {}).get('live_response_unsigned_scripts') is not False:
    errors.append('unsigned live response scripts must stay off')

# (6) XDR sources.
ids = {s['id'] for s in src.get('sources') or []}
xdr = reg.get('xdr') or {}
for s in xdr.get('sources') or []:
    if s.get('splunk_source') not in ids:
        errors.append(f"{s.get('source')}: names no Splunk source that exists, {s.get('splunk_source')!r}")
    if s.get('correlates_in') not in ('defender-xdr', 'splunk-es'):
        errors.append(f"{s.get('source')}: correlates in Defender XDR or Splunk Enterprise Security")
    elif s['correlates_in'] == 'splunk-es' and not s.get('reason'):
        errors.append(f"{s.get('source')}: Defender XDR does not correlate it, without the reason")
need = {'endpoint', 'identity', 'cloud', 'network'}
if not need <= {s.get('source') for s in xdr.get('sources') or []}:
    errors.append(f'the XDR view must cover {sorted(need)}')
if f"{xdr.get('joins')}:" not in auto:
    errors.append('the Defender XDR incident must join the incident record in automation.yaml')

# (7) The playbook identity.
pi = reg.get('playbook_identity') or {}
if set(pi.get('permissions') or []) != {'Machine.Read.All', 'Machine.Isolate'}:
    errors.append('the playbook identity holds only Machine.Read.All and Machine.Isolate')
if not os.path.isfile(os.path.join(ROOT, str(pi.get('guard')))):
    errors.append('the playbook identity names no guard that exists')

# (8) The plans.
if 'infra/endpoint/response.yaml' not in CMP.split('## 7. Endpoint Security Controls', 1)[-1].split('\n## ', 1)[0]:
    errors.append('CMP Section 7 must link the endpoint response baseline')
if 'infra/endpoint/response.yaml' not in sec5:
    errors.append('IRP Section 5 must link the endpoint response baseline')

# (9) Automated response. DI-5.5.2.
sec7 = CMP.replace('\r\n', '\n').split('## 7. Endpoint Security Controls', 1)[-1].split('\n## ', 1)[0]
ar = reg.get('automated_response') or {}
ap = ar.get('approvals') or {}
if not ar.get('remediation_actions'):
    errors.append('automated response: names the remediation actions it may take')
if ap.get('by') not in id_groups or 'Action center' not in str(ap.get('where')):
    errors.append('automated response: pending actions are approved in the Action center by a group in the identity baseline')
if not 0 < (ap.get('review_every_days') or 0) < (ap.get('pending_timeout_days') or 0):
    errors.append("automated response: the queue is read before Microsoft's pending timeout")
if not ap.get('expansion_approval_devices'):
    errors.append('automated response: a wide expansion needs approval')
ad = ar.get('attack_disruption') or {}
prohibited = {g.get('name') for g in groups if g.get('playbook') == 'prohibited'}
if prohibited - set(ad.get('excluded_groups') or []):
    errors.append(f'attack disruption: must exclude every group no playbook isolates, {sorted(prohibited)}')
for n in ad.get('excluded_groups') or []:
    g = next((x for x in groups if x.get('name') == n), {})
    if g.get('automation') != 'No automated response':
        errors.append(f'attack disruption: {n} is excluded only at No automated response')
prod = [g for g in groups if g.get('playbook') == 'approval']
pa = {p.get('tag'): set(p.get('disables') or []) for p in ad.get('policy_applications') or []}
for g in prod:
    if not set(ad.get('device_actions') or ['?']) <= pa.get(g.get('tag'), set()):
        errors.append(f"attack disruption: {g.get('name')} needs approval to isolate, so a policy application on {g.get('tag')} turns off every device action")
need = {a.get('upn') for s in bg.get('sets') or [] for a in s.get('accounts') or [] if a.get('upn')} \
    | {a.get('sam') for s in bg.get('sets') or [] if s.get('name') == 'Directory' for a in s.get('accounts') or []
       if a.get('sam') and not str(a.get('id', '')).endswith('-local')}
if need - set(ad.get('user_exclusions') or []):
    errors.append(f"attack disruption: never disables a break-glass account, {sorted(need - set(ad.get('user_exclusions') or []))}")
if '**Automated investigation.**' not in sec7 or 'attack disruption' not in sec7:
    errors.append('CMP Section 7 must state the automated response scope and approval boundaries')

# (10) Live response. DI-5.5.6.
lr = reg.get('live_response') or {}
LR = {'Basic live response (Manage)', 'Advanced live response (Manage)'}
granting = {r.get('role') for r in (idr.get('custom_roles') or {}).get('defender') or [] if LR & set(r.get('permissions') or [])}
granting |= {n for n, r in roles.items() if LR & set(r.get('permissions') or [])}
if set(lr.get('roles') or []) != granting or not granting:
    errors.append(f'live response: only the roles named may grant it, and the roles granting it are {sorted(granting)}')
pim = {g.get('group') for g in priv.get('entra_groups') or []}
for n in lr.get('roles') or []:
    held = (roles.get(n) or {}).get('group')
    if held not in pim or (id_groups.get(held) or {}).get('jit') != lr.get('activation', '-'):
        errors.append(f'live response: {n} must be held by a group activated through PIM for Groups')
if not (priv.get('activation') or {}).get('require_ticket_info') or lr.get('activation') != 'pim-group':
    errors.append('live response: every activation must carry its incident record as the ticket')
try:
    pat = re.compile(str(lr.get('incident_pattern')))
    if not pat.match('INC-2099-0042') or pat.match('INC-2099-42') or pat.match('IR-2099-0042'):
        raise ValueError
except (re.error, ValueError):
    errors.append('live response: the incident pattern takes an incident record ID, INC-YYYY-NNNN, and nothing else')
rec = ' '.join(lr.get('recorded_in') or [])
if 'command log' not in rec or 'Action center' not in rec or lr.get('api_comment_names_incident') is not True:
    errors.append('live response: every session is recorded in its command log and the Action center, and an API session names its incident')
if not 0 < (lr.get('reconcile_every_days') or 0) <= 7 or lr.get('reconciled_by') not in id_groups:
    errors.append('live response: sessions are reconciled at least weekly by a group in the identity baseline')
if (reg.get('settings') or {}).get('live_response') is not True:
    errors.append('live response: must be on in the tenant settings')
if '**Live response.**' not in sec7:
    errors.append('CMP Section 7 must state the live response procedure')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(groups)} device groups, {len(roles)} response roles, {len(actions)} actions, and "
      f"{len(lib)} library scripts hold to the coverage baseline, the identity baseline, and the IRP")
