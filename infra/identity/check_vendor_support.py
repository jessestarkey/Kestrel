"""Check KESTREL's vendor support register. ID-4.7.1 to ID-4.7.4, under AMP Section 12.

The rules:
  (1) A request needs an open support case, has a record ID, and decides eligibility,
      systems in scope, and a time bound. The service desk field the playbook reads is
      named.
  (2) The approval levels rise from the team lead to the ISSM, no level outlasts the
      vendor account's own limit in external-trust.yaml, and no session is longer than
      eight hours. Escalation goes to the ISSO on call, who may grant no more than the
      team lead, and the owner reviews it.
  (3) Each team's vendor safe is dual control, Tier 1, held by the vendor support group,
      and approved by that team's lead group. No vendor safe is Tier 0, and Tier 0 is
      over-the-shoulder only.
  (4) The vendor support group is a Tier 1 group in the role baseline, never on the
      security platform, and the vendor account playbook adds each vendor to it.
  (5) The Entra root blocks vendor accounts from every cloud app but the desktop apps
      this register allows.
  (6) Every detection the register names is in Splunk, and searches vendor accounts.
  (7) The end-of-engagement playbook exists, reads this register, and carries out every
      step: disable, remove groups, remove the access package, revoke sessions, end PSM
      sessions. Its decision script ends an engagement for each trigger.
  (8) AMP Section 12 traces every ID-4.7 activity, links this register, and states the
      limits it holds.

Run from the repository root: python infra/identity/check_vendor_support.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def load(*p): return yaml.safe_load(read(*p))

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'vendor-support.yaml'), encoding='utf-8'))
trust = load('infra', 'identity', 'external-trust.yaml')['external_users']['vendors']
safes = {s['name']: s for s in load('infra', 'identity', 'privileged.yaml')['cyberark']['safes']}
groups = {g['group']: g for g in load('infra', 'identity', 'roles.yaml')['groups']}
errors = []

# (1)
r = reg['request']
if r.get('requires_open_case') is not True:
    errors.append('a vendor support request must need an open support case')
if not r.get('record_id') or not re.fullmatch(r['record_id'], 'VSA-2028-0001'):
    errors.append('the request needs a record ID like VSA-2028-0001')
if set(r.get('decides', [])) != {'eligibility', 'systems in scope', 'time bound'}:
    errors.append('the approver must decide eligibility, systems in scope, and a time bound')
if not str(r.get('window_end_field', '')).startswith('customfield_'):
    errors.append("the request must name the service desk field holding the window's end")

# (2)
levels = reg['approval_levels']
if [l['id'] for l in levels] != ['team-lead', 'issm']:
    errors.append('approval rises from the team lead to the ISSM')
days = [l['max_engagement_days'] for l in levels]
if days != sorted(days) or days[-1] > trust['max_days']:
    errors.append(f"approval limits must rise by level and stay within the vendor account's {trust['max_days']} days")
for l in levels:
    if l['max_session_hours'] > 8:
        errors.append(f"{l['id']}: a vendor session lasts at most eight hours")
if reg['path']['max_session_hours'] > min(l['max_session_hours'] for l in levels):
    errors.append('the path allows a longer session than any approval')
e = reg['escalation']
if e.get('may_grant') != 'team-lead' or 'ISSO' not in e.get('to', '') or not e.get('reviewed_by_owner_within_business_days'):
    errors.append('an escalated request goes to the ISSO on call, who grants no more than the team lead, and the owner reviews it')

# (3), (4)
vgroup = trust.get('safe_group')
for s in reg['systems']:
    safe = safes.get(s['safe'])
    if not safe:
        errors.append(f"{s['team']}: safe {s['safe']} is not in the privileged access policy")
        continue
    if safe.get('dual_control') is not True:
        errors.append(f"{s['safe']}: a vendor safe must be dual control")
    if safe.get('tier') != 'tier1':
        errors.append(f"{s['safe']}: a vendor safe is Tier 1, never Tier 0")
    if safe.get('users') != vgroup:
        errors.append(f"{s['safe']}: only {vgroup} may use a vendor safe")
    if safe.get('approvers') != s['approver_group']:
        errors.append(f"{s['safe']}: must be approved by {s['approver_group']}")
for name, safe in safes.items():
    if safe.get('users') == vgroup and name not in {s['safe'] for s in reg['systems']}:
        errors.append(f'{name}: vendors hold a safe the register does not name')
if reg.get('tier0') != 'over-the-shoulder only':
    errors.append('Tier 0 systems get no vendor access, only over-the-shoulder support')
g = groups.get(vgroup)
if not g or g.get('tier') != 'tier1' or 'security-platform' not in (g.get('excludes') or []):
    errors.append(f'{vgroup} must be a Tier 1 group in the role baseline, never on the security platform')
if 'vendors.safe_group' not in read('infra', 'ansible', 'create-vendor-account.yml'):
    errors.append('the vendor account playbook must add each vendor to the vendor support group')

# (5)
tf = read('infra', 'identity', 'entra', 'vendor-support.tf')
if '../vendor-support.yaml' not in tf or 'vendor_apps_allowed' not in tf or '"block"' not in tf or 'sign_in_groups["vendor_users"]' not in tf:
    errors.append('the Entra root must block vendor accounts from every app but the vendor desktop')
for a in reg['path']['vendor_apps_allowed']:
    if not re.fullmatch(r'[0-9a-f-]{36}', a['app_id']):
        errors.append(f"{a['name']}: needs its application ID")

# (6)
dets = {}
for f in os.listdir(os.path.join(ROOT, 'infra', 'splunk', 'detections')):
    if f.endswith('.yaml'):
        for d in load('infra', 'splunk', 'detections', f).get('detections') or []:
            dets[d['name']] = d
for n in reg['monitoring']['detections']:
    if n not in dets:
        errors.append(f'detection {n!r} is not in Splunk')
    elif 'kv-*' not in dets[n]['search']:
        errors.append(f'detection {n!r} must search vendor accounts')
if reg['monitoring'].get('recorded') is not True:
    errors.append('every vendor session must be recorded')

# (7)
d = reg['deactivation']
pb_path = os.path.join(ROOT, d['playbook'])
pb = open(pb_path, encoding='utf-8').read() if os.path.exists(pb_path) else ''
if not pb:
    errors.append(f"the end-of-engagement playbook {d['playbook']} does not exist")
for needle, step in (('vendor-support.yaml', 'reads this register'), ('vendor_engagements.py', 'decides with the decision script'),
                     ('Disable-ADAccount', 'disables the account'), ('Remove-ADGroupMember', 'removes its groups'),
                     ('safe_group', 'removes the vendor support group'), ("requestType: adminRemove", 'removes the access package assignment'),
                     ('revokeSignInSessions', 'revokes Entra ID sessions'), ('/Terminate', 'ends live PSM sessions')):
    if pb and needle not in pb:
        errors.append(f'the end-of-engagement playbook must show it {step}')
if len(d.get('steps', [])) != 5 or len(d.get('triggers', [])) != 3:
    errors.append('deactivation needs its three triggers and five steps')
if d.get('backstop_schedule') != 'hourly':
    errors.append('the end-of-engagement playbook runs hourly as a backstop')
sys.path.insert(0, HERE)
import datetime as dt
from vendor_engagements import ended
now = dt.datetime(2028, 1, 1)
a = {'sam': 'kv-x', 'case': 'VSA-2028-0001', 'expires': '2028-01-02T00:00:00'}
probe = [({'VSA-2028-0001': {'status_category': 'done', 'window_end': '2028-01-02T00:00:00'}}, a),
         ({'VSA-2028-0001': {'status_category': 'new', 'window_end': '2027-12-31T00:00:00'}}, a),
         ({'VSA-2028-0001': {'status_category': 'new', 'window_end': '2028-01-02T00:00:00'}}, dict(a, expires='2027-12-31T00:00:00'))]
if any(not ended([acct], cases, now) for cases, acct in probe):
    errors.append('the decision script must end an engagement on each trigger')

# (8)
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
sec = amp.split('## 12. Third-Party and Vendor Access', 1)[1].split('\n## ', 1)[0] if '## 12. Third-Party and Vendor Access' in amp else ''
for i in range(1, 5):
    if f'ID-4.7.{i}' not in sec:
        errors.append(f'AMP Section 12 must trace ID-4.7.{i}')
if 'infra/identity/vendor-support.yaml' not in sec:
    errors.append('AMP Section 12 must link the vendor support register')
words = {7: 'seven', 8: 'eight', 14: '14', 30: '30'}
for l in levels:
    if f"{l['max_engagement_days']} days" not in sec:
        errors.append(f"AMP Section 12 must state the {l['id']} limit of {l['max_engagement_days']} days")
if f"{words.get(reg['path']['max_session_hours'], reg['path']['max_session_hours'])} hours" not in sec:
    errors.append('AMP Section 12 must state the session limit')
for s in reg['systems']:
    if s['safe'] not in sec:
        errors.append(f"AMP Section 12 must name {s['safe']}")
for n in reg['monitoring']['detections']:
    if n.lower() not in sec.lower():
        errors.append(f'AMP Section 12 must name the finding {n!r}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Vendor support: {len(levels)} approval levels up to {days[-1]} days, {len(reg['systems'])} dual-control vendor safes, "
      f"{len(reg['path']['vendor_apps_allowed'])} desktop apps allowed, {len(reg['monitoring']['detections'])} detections, "
      f"and {len(d['steps'])} steps at each engagement's end")
