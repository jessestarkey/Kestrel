"""Check account and access control containment. RS-3.2.2, under IRP Section 5.

The rules:
  (1) Triggers. A compromised account is contained one account at a time, and a
      significant-risk holder by every account carrying their DoD ID number, each through
      a playbook that exists with that scope.
  (2) Order. Each containment playbook disables the account before it revokes the sessions,
      and revokes them before it strips the memberships, so nothing re-issues a token.
  (3) Period. The account is disabled within 60 minutes, which IRP Section 5 states, and a
      Tier 0 account is handled by a person within the same period.
  (4) Reinstatement. It has an owner and an approver, every containment action has its
      reversal, and the reinstatement playbook exists.
  (5) Grants. The Entra identity may remove administrative memberships and never grant
      one, and the job template exists and decides through account_containment.py.
  (6) Inventory. Every SOAR identity in playbooks.yaml is in the non-person entity
      inventory, with an owner. CCB-2027-155.

Run from the repository root:
    python infra/response/check_account_containment.py [register] [playbooks] [irp] [inventory]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'account-containment.yaml'), encoding='utf-8'))
PB = yaml.safe_load(open(args[1] or os.path.join(ROOT, 'infra', 'splunk', 'playbooks.yaml'), encoding='utf-8'))
IRP = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
INV = yaml.safe_load(open(args[3] or os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml'), encoding='utf-8'))
errors = []

pbs = {p['id']: p for p in PB.get('playbooks') or []}
sec5 = re.search(r'^## 5\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec5 = sec5.group(0) if sec5 else ''

# (1) Triggers.
want = {'compromised': 'account', 'significant_risk': 'person'}
for name, scope in want.items():
    t = (REG.get('triggers') or {}).get(name) or {}
    p = pbs.get(t.get('playbook')) or {}
    if t.get('scope') != scope or p.get('scope') != scope or p.get('owner') != 'RS-3.2.2':
        errors.append(f'{name}: must be contained at {scope} scope through an RS-3.2.2 playbook of that scope')
    # (2) Order.
    steps = p.get('steps') or []
    order = [s for s in steps if s in ('account-disable', 'session-revoke', 'privilege-strip')]
    if order != ['account-disable', 'session-revoke', 'privilege-strip']:
        errors.append(f"{t.get('playbook')}: must disable, then revoke sessions, then strip memberships, not {order}")

# (3) Period.
if not isinstance(REG.get('disable_within_minutes'), int) or REG['disable_within_minutes'] > 60:
    errors.append('disable_within_minutes: AC-2(13) needs a defined period of at most 60 minutes')
if 'disabled within 1 hour' not in sec5:
    errors.append('IRP Section 5 must state that the account is disabled within 1 hour')
t0 = REG.get('tier0') or {}
if t0.get('action') != 'task' or t0.get('within_minutes', 999) > REG.get('disable_within_minutes', 0):
    errors.append('tier0: a Tier 0 account becomes a task, due within the same period')

# (4) Reinstatement.
re_ = REG.get('reinstatement') or {}
if not re_.get('owner') or not re_.get('approved_by') or len(re_.get('conditions') or []) < 2:
    errors.append('reinstatement: needs an owner, an approver, and its conditions')
for s in ('account-disable', 'session-revoke', 'privilege-strip'):
    if not (re_.get('actions') or {}).get(s):
        errors.append(f'reinstatement: {s} needs its reversal path')
rp = pbs.get(re_.get('playbook')) or {}
if 'account-reinstate' not in (rp.get('steps') or []):
    errors.append('reinstatement: its playbook must take the account-reinstate step')

# (5) Grants and the job template.
entra = (PB.get('identities') or {}).get('entra') or {}
held = set(entra.get('permissions') or [])
for p in ('PrivilegedEligibilitySchedule.Remove.AzureADGroup', 'PrivilegedAssignmentSchedule.Remove.AzureADGroup'):
    if p not in held:
        errors.append(f'entra: privilege-strip needs {p}')
if {x for x in held if 'Schedule.ReadWrite' in x}:
    errors.append('entra: a ReadWrite schedule permission could grant a membership, so it must stay left out')
jt = REG.get('job_template') or {}
jt_path = os.path.join(ROOT, jt.get('playbook', ''))
if not os.path.isfile(jt_path) or 'account_containment.py' not in open(jt_path, encoding='utf-8').read():
    errors.append('job_template: its playbook must exist and decide through account_containment.py')
aap = (PB.get('identities') or {}).get('aap') or {}
if aap.get('roles') != [f"Execute on the {jt.get('name')} job template"]:
    errors.append('aap: the SOAR account may execute the containment job template and nothing else')

# (6) Inventory.
apps = {a['name']: a for a in INV.get('application_identities') or []}
for k, i in (PB.get('identities') or {}).items():
    m = re.match(r'(KESTREL SOAR [A-Za-z ]+?)(,|$)', str(i.get('holder', '')))
    if not m:
        errors.append(f'identity {k}: its holder must be named "KESTREL SOAR ..." so the inventory can hold it')
        continue
    a = apps.get(m.group(1))
    if not a or not a.get('owner') or a.get('soar') is not True:
        errors.append(f'{m.group(1)}: a SOAR identity must be in the non-person entity inventory with its owner')

if errors:
    sys.exit('Account containment check failed:\n  ' + '\n  '.join(errors))
print(f"Account containment: {len(want)} triggers in order, disabled within {REG['disable_within_minutes']} minutes, "
      f"every action reversible, and {len(PB.get('identities') or {})} SOAR identities inventoried")
