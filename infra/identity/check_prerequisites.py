"""Check the access prerequisites register. GV-2.4.2 and GV-2.4.3.

The rules:
  (1) Attributes. Each prerequisite's record and the hold list sit in their own extension
      attributes, which Entra Connect Sync carries, apart from every mark and flag the
      enrollment register uses.
  (2) Prerequisites. Each has a unique ID, a title, an owning outcome, a version file
      that names a version, a request type, and the ISSO who validates the signature. It
      is signed again at least each year and within 30 days of a new version, and its
      reminders count down within that year.
  (3) Escalation. Non-acknowledgment and violations each have their steps, every step
      names who acts, the violation path ends with the PSO, and the violation hold is no
      prerequisite's ID, so no sweep clears it.
  (4) The charter's Section 7 states the yearly cycle, the revision window, the
      reminders, the referral period, and the PSO referral. AMP Section 4 grants roles
      only after the acknowledgment, and the access request asks for it.
  (5) The playbooks. Enrollment and vendor account creation refuse a request without a
      record for every prerequisite and write the records. The sweep calls the decider
      and reads the hold attribute from this file.

Run from the repository root: python infra/identity/check_prerequisites.py [prerequisites.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'prerequisites.yaml'), encoding='utf-8'))
enrollment = yaml.safe_load(read('infra', 'identity', 'enrollment.yaml'))
entitlements = yaml.safe_load(read('infra', 'identity', 'entitlements.yaml'))
charter = ' '.join(read('tools', 'github', 'wiki', 'Governance-Program-Charter.md').split('## 7. ', 1)[-1].split('\n## ', 1)[0].split())
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
errors = []
prereqs = reg.get('prerequisites') or []

# (1) Attributes.
used = list(enrollment['marking']['attributes'].values()) + [enrollment['binding']['reproof_attribute']]
mine = [p.get('attribute') for p in prereqs] + [reg.get('hold_attribute')]
for a in mine:
    if not re.fullmatch(r'extensionAttribute(1[0-5]|[1-9])', str(a)):
        errors.append(f'{a}: is not an extension attribute Entra Connect Sync carries')
    elif a in used:
        errors.append(f'{a}: is already a mark or flag in the enrollment register')
if len(mine) != len(set(mine)):
    errors.append('two prerequisites, or a prerequisite and the hold list, share one attribute')
if reg.get('population', {}).get('marked_by') not in enrollment['marking']['attributes']:
    errors.append('the sweep must read the accounts that carry an enrollment mark')

# (2) Prerequisites.
ids = [p.get('id') for p in prereqs]
if not prereqs or len(ids) != len(set(ids)):
    errors.append('the prerequisites need unique IDs')
if 'rules-of-behavior' not in ids:
    errors.append('the rules of behavior acknowledgment must be a prerequisite')
for p in prereqs:
    name = p.get('id')
    for f in ('title', 'outcome', 'request_type', 'verified_by'):
        if not p.get(f):
            errors.append(f'{name}: needs {f}')
    vf = p.get('version_file', '')
    if not vf or not os.path.exists(os.path.join(ROOT, vf)) or not yaml.safe_load(read(vf)).get('version'):
        errors.append(f'{name}: its version file must exist and name a version')
    every, rev = p.get('every_days') or 0, p.get('revision_days') or 0
    if not 0 < every <= 365 or not 0 < rev <= 30:
        errors.append(f'{name}: is signed again at least each year and within 30 days of a new version')
    rem = p.get('remind_days') or []
    if not rem or rem != sorted(set(rem), reverse=True) or not all(0 < d < every for d in rem):
        errors.append(f'{name}: its reminders must count down within the year')

# (3) Escalation.
esc = reg.get('escalation') or {}
for path in ('non_acknowledgment', 'violation'):
    steps = esc.get(path) or []
    if not steps or not all(s.get('when') and s.get('who') and s.get('action') for s in steps):
        errors.append(f'escalation: {path} needs steps that each say when, who, and what')
if (esc.get('violation') or [{}])[-1].get('who') != 'The PSO':
    errors.append('escalation: a violation leaves the security organization with the PSO')
if not esc.get('violation_hold') or esc.get('violation_hold') in ids:
    errors.append('escalation: the violation hold must have a name no prerequisite uses')
if not 0 < (esc.get('held_referral_days') or 0) <= 30:
    errors.append('escalation: a held account is referred within 30 days')

# (4) The charter and the AMP.
rob = next((p for p in prereqs if p.get('id') == 'rules-of-behavior'), {})
rem = rob.get('remind_days') or []
phrases = ['every year', f"within {rob.get('revision_days')} days of a new version",
           ', '.join(str(d) for d in rem[:-1]) + f', and {rem[-1]} days' if rem else 'reminders',
           f"held for {esc.get('held_referral_days')} days", 'refers every violation to the PSO', 'Rules of Behavior Acknowledgment']
for ph in phrases:
    if ph not in charter:
        errors.append(f"the charter's Section 7 does not state \"{ph}\"")
if 'Rules of behavior acknowledged' not in entitlements['request']['prerequisites'] or 'rules of behavior acknowledgment' not in amp:
    errors.append('a role needs the acknowledgment first, in the access request and AMP Section 4')

# (5) The playbooks.
for pb in ('enroll-person.yml', 'create-vendor-account.yml'):
    t = read('infra', 'ansible', pb)
    if 'prerequisites.yaml' not in t or 'loop: "{{ prerequisites.prerequisites }}"' not in t or '$Records' not in t:
        errors.append(f'{pb}: must refuse a request without every prerequisite record and write the records')
sweep = read('infra', 'ansible', 'verify-prerequisites.yml')
if 'identity/prerequisites.py' not in sweep or 'prereq.hold_attribute' not in sweep:
    errors.append('verify-prerequisites.yml must call the decider and read the hold attribute from this file')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Access prerequisites: {len(prereqs)} held to a yearly cycle with reminders at {rob.get('remind_days')} days, "
      f"lapses held on {reg['hold_attribute']}, and violations referred to the PSO")
