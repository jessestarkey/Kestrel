"""Check the session lifetime and device lock register. ID-2.6.5 and ID-2.6.7.

The rules:
  (1) Each session class matches its row in AMP Section 7's Lifetimes table, and the
      Tier 0 and Tier 1 maximums match their PIM activation windows.
  (2) Every population's sign-in policy carries the user maximum as its sign-in
      frequency, the browser never keeps a session, access tokens last an hour, and
      Microsoft 365's web idle timeout is no longer than the user idle timeout.
  (3) The VDI image's Remote Desktop limits are the register's, and the VDI limits are no
      looser than a user session's.
  (4) Every device class locks within the register's limit, the AMP states that limit,
      a PAW locks at the Tier 0 idle timeout, and the only exception is the station one
      CCSD tailoring action 2 approves.

Run from the repository root: python infra/identity/check_sessions.py [sessions.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'sessions.yaml'), encoding='utf-8'))
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
priv = yaml.safe_load(read('infra', 'identity', 'privileged.yaml'))
errors = []
life = {x['id']: x for x in reg['lifetimes']}

# (1)
def hours(text):
    m = re.match(r'(\d+) hours?$', text.strip())
    return int(m.group(1)) if m else None
rows = {}
for line in amp.split('**Lifetimes.**')[-1].split('\n\n')[1].splitlines() if '**Lifetimes.**' in amp else []:
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) == 3 and cells[1].endswith(('hour', 'hours')):
        rows[cells[0]] = (hours(cells[1]), int(cells[2].split()[0]))
for x in reg['lifetimes']:
    if rows.get(x['session']) != (x['max_hours'], x['idle_minutes']):
        errors.append(f"{x['id']}: AMP Section 7 states {rows.get(x['session'])} for {x['session']!r}, the register ({x['max_hours']}, {x['idle_minutes']})")
for tier in ('tier0', 'tier1'):
    window = priv['tiers'][tier]['max_activation']
    if window != f"PT{life[tier]['max_hours']}H":
        errors.append(f'{tier}: its PIM activation window {window} differs from the register\'s {life[tier]["max_hours"]} hours')

# (2)
if reg['sign_in_frequency_hours'] != life['user']['max_hours']:
    errors.append('sign-in frequency must equal the user session maximum')
auth_tf = read('infra', 'identity', 'entra', 'authentication.tf')
if auth_tf.count('sign_in_frequency        = local.sessions.sign_in_frequency_hours') < 2:
    errors.append('the all-users and population policies must both carry the sign-in frequency')
if reg['persistent_browser'] != 'never':
    errors.append('the browser must never keep a session past closing')
if reg['access_token_minutes'] > 60:
    errors.append('access tokens must last at most an hour')
if reg['m365_web_idle_minutes'] > life['user']['idle_minutes']:
    errors.append('Microsoft 365 web apps must idle out no later than a user session')
sessions_tf = read('infra', 'identity', 'entra', 'sessions.tf')
for needle in ('policies/tokenLifetimePolicies', 'policies/activityBasedTimeoutPolicies', 'isOrganizationDefault = true'):
    if needle not in sessions_tf:
        errors.append(f'sessions.tf does not set {needle}')

# (3)
vdi = reg['vdi']
ps = read('infra', 'images', 'vdi', 'harden-vdi.ps1')
for name, minutes in (('MaxIdleTime', vdi['idle_minutes']), ('MaxConnectionTime', vdi['max_minutes']), ('MaxDisconnectionTime', vdi['disconnected_minutes'])):
    if f"Name = '{name}'; Minutes = {minutes} }}" not in ps:
        errors.append(f'harden-vdi.ps1 does not set {name} to {minutes} minutes')
if 'fResetBroken -Value 1' not in ps:
    errors.append('harden-vdi.ps1 must end a session when its limit is reached')
if vdi['idle_minutes'] != life['vdi']['idle_minutes'] or vdi['max_minutes'] != life['vdi']['max_hours'] * 60:
    errors.append('the VDI image limits must match the VDI session row')

# (4)
for dev in reg['devices']:
    if dev['lock_minutes'] > reg['lock_minutes']:
        errors.append(f"{dev['class']}: locks after {dev['lock_minutes']} minutes, beyond {reg['lock_minutes']}")
    if 'exception' in dev:
        row = next((l for l in read('docs', '02-ccsd.md').splitlines() if l.startswith('| 2 | AC-11 |')), '')
        if dev['exception'] != 'CCSD tailoring action 2' or not row.rstrip().endswith('| Approved |'):
            errors.append(f"{dev['class']}: its exception must be CCSD tailoring action 2, approved")
if f"locks after {reg['lock_minutes']} minutes of inactivity" not in amp:
    errors.append(f"AMP Section 7 does not state the {reg['lock_minutes']}-minute device lock")
paw = yaml.safe_load(read('infra', 'ansible', 'roles', 'paw_baseline', 'defaults', 'main.yml'))
if paw.get('paw_baseline_inactivity_seconds') != life['tier0']['idle_minutes'] * 60:
    errors.append('a PAW must lock at the Tier 0 idle timeout')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Sessions: {len(life)} session classes matching AMP Section 7, sign-in every {reg['sign_in_frequency_hours']} hours, "
      f"{reg['access_token_minutes']}-minute access tokens, and {len(reg['devices'])} device classes locking within {reg['lock_minutes']} minutes")
