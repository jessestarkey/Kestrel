"""Check the session register. ID-2.6.1 to ID-2.6.8.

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
  (5) Each risk signal is one AMP Section 7 names, with a detection that exists. A session
      is rescored within the access token lifetime, medium risk steps up and high risk
      revokes for both sign-in and user risk, and each response is a policy the Entra root
      builds and the AMP names.
  (6) Continuous access evaluation stays in standard mode. Every single sign-on
      application is listed, and none can keep a revoked session past its session class.
      The proxy refreshes its token within the access token lifetime, and its cookie
      lasts no longer than the mission session.
  (7) Token protection covers the privileged access workstations and VDI session hosts
      the compliance groups hold, sessions.tf builds it from this file, and every
      application holding a shared session is listed as unbound.
  (8) The concurrent session limits match AMP Section 7, a privileged limit is tighter,
      CyberArk's exclusive access rule is set, and each detection exists and counts
      against the register's limits.

Run from the repository root: python infra/identity/check_sessions.py [sessions.yaml]
"""
import glob, os, re, sys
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

# (5) Session risk scoring and the responses to it. ID-2.6.1 to ID-2.6.3.
auth = yaml.safe_load(read('infra', 'identity', 'authentication.yaml'))['risk']
detections = {d['name'] for f in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
              for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']}
entra_tf = ''.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(ROOT, 'infra', 'identity', 'entra', '*.tf'))))
policies = set(re.findall(r'display_name\s*=\s*"(KESTREL [^"$]+)"', entra_tf))
rs = reg['risk_scoring']
risk_para = ' '.join(amp.split('**Session risk.**', 1)[-1].split('\n\n', 1)[0].split()) if '**Session risk.**' in amp else ''
for s in rs['signals']:
    if s['signal'] not in risk_para:
        errors.append(f"risk scoring: AMP Section 7's session risk paragraph does not name {s['signal']!r}")
    if not s.get('detections') and not s.get('splunk'):
        errors.append(f"risk scoring: {s['signal']} names no detection")
    if s.get('splunk') and s['splunk'] not in detections:
        errors.append(f"risk scoring: no Splunk detection is named {s['splunk']!r}")
if rs['rescored_within_minutes'] > reg['access_token_minutes']:
    errors.append('a session is rescored at each token request, so within the access token lifetime')
if rs['levels'] != {'medium': 'step-up', 'high': 'revoke'}:
    errors.append('medium risk steps up and high risk revokes')
if 'medium' not in auth.get('reauthenticate_sign_in_risk', []) or 'medium' not in auth.get('reauthenticate_user_risk', []):
    errors.append('medium sign-in and user risk must both ask for a fresh sign-in every time')
if 'high' not in auth.get('block_sign_in_risk', []) or 'high' not in auth.get('block_user_risk', []):
    errors.append('high sign-in and user risk must both be blocked')
for level, names in reg['responses'].items():
    for n in names:
        if n not in policies:
            errors.append(f'{level}: the Entra root builds no policy named {n!r}')
        if n not in amp:
            errors.append(f'{level}: AMP Section 7 does not name {n!r}')

# (6) Continuous access evaluation. ID-2.6.4.
ca = reg['continuous_access']
sso = yaml.safe_load(read('infra', 'identity', 'sso.yaml'))
classes = sso['session_classes']
if ca['mode'] != 'standard' or 'continuousAccessEvaluation' in entra_tf:
    errors.append('continuous access evaluation stays in standard mode, and no policy changes it')
listed = {a['app']: a for a in ca['applications']}
for name, app in sso['applications'].items():
    a = listed.get(name)
    if not a:
        errors.append(f'continuous access: {name} in the single sign-on register is not listed')
        continue
    cls = classes[app['session']]
    if cls.get('fresh_authentication') and a['refresh_minutes'] != 0:
        errors.append(f'continuous access: {name} asks for a fresh sign-in at every visit, so it holds no session')
    if not cls.get('fresh_authentication') and (a['refresh_minutes'] > cls['max_hours'] * 60 or a.get('session_hours', 99) > cls['max_hours']):
        errors.append(f"continuous access: {name} may keep a revoked session past its class's {cls['max_hours']} hours")
for name in listed:
    if name not in sso['applications']:
        errors.append(f'continuous access: {name} is not in the single sign-on register')
if listed.get('pomerium', {}).get('refresh_minutes', 999) > reg['access_token_minutes']:
    errors.append('the proxy refreshes its Entra ID token within the access token lifetime')
if ca['pomerium_cookie_expire'] != f"{classes['mission']['max_hours']}h":
    errors.append("the proxy's session cookie lasts the mission session class's maximum")

# (7) Token binding. ID-2.6.6.
tb = reg['token_binding']
compliance = yaml.safe_load(read('infra', 'endpoint', 'device-compliance.yaml'))['device_classes']
for prefix in ('KPAW-', 'avd-'):
    if f'-startsWith "{prefix}"' not in tb['devices'] or not any(f'-startsWith "{prefix}"' in c['membership_rule'] for c in compliance.values()):
        errors.append(f'token protection must cover the {prefix} devices the compliance groups hold')
if 'secureSignInSession = { isEnabled = true }' not in sessions_tf or 'local.sessions.token_binding' not in sessions_tf:
    errors.append('sessions.tf must build the token protection policy from this register')
unbound = {u['app'] for u in tb['unbound']}
for name, app in sso['applications'].items():
    if not classes[app['session']].get('fresh_authentication') and name not in unbound:
        errors.append(f'token binding: {name} holds a shared session but is neither bound nor listed as unbound')
for name in unbound - set(sso['applications']):
    errors.append(f'token binding: unbound {name} is not in the single sign-on register')

# (8) Concurrent sessions. ID-2.6.8.
cs = reg['concurrent_sessions']
words = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
if f"A user may hold {words.get(cs['user'])} concurrent sessions, and a privileged role {words.get(cs['privileged'])}" not in amp:
    errors.append('AMP Section 7 must state the concurrent session limits the register holds')
if cs['privileged'] >= cs['user']:
    errors.append('a privileged account gets a tighter limit than a user')
for e in cs['enforced']:
    if 'rule' in e and priv['cyberark']['master_policy'].get(e['rule']) is not True:
        errors.append(f"concurrent sessions: CyberArk's Master Policy does not set {e['rule']}")
for d in cs['detected']:
    if d['detection'] not in detections:
        errors.append(f"concurrent sessions: no Splunk detection is named {d['detection']!r}")
ca_det = read('infra', 'splunk', 'detections', 'continuous-authentication.yaml')
if f"{cs['privileged']}, {cs['user']})" not in ca_det:
    errors.append('the concurrent session detection must count against the register limits')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Sessions: {len(life)} session classes matching AMP Section 7, sign-in every {reg['sign_in_frequency_hours']} hours, "
      f"{reg['access_token_minutes']}-minute access tokens, {len(reg['devices'])} device classes locking within {reg['lock_minutes']} minutes, "
      f"{len(reg['risk_scoring']['signals'])} risk signals, {len(reg['continuous_access']['applications'])} applications under continuous access, "
      f"and concurrent limits of {reg['concurrent_sessions']['user']} and {reg['concurrent_sessions']['privileged']}")
