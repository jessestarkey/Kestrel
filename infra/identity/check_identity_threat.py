"""Check identity threat detection and the tenant hardening baseline. ID-1.4.1 and ID-1.4.2.

The rules:
  (1) The baseline lists each of the SCuBA Entra ID baseline's 35 policies exactly once.
  (2) A met policy names a file that exists and a setting found in it. A policy that does
      not apply says why. A gap names an outcome in the SIP that is not yet done.
  (3) The methods the tenant disables include every one MS.AAD.3.5 names, and
      Microsoft Authenticator is disabled when MS.AAD.3.3 is marked not applicable.
  (4) High-risk users and sign-ins are blocked, medium-risk sign-ins sign in again, and
      device code sign-in is blocked, as AMP Section 7 says.
  (5) Every detection the baseline cites exists, and the alert source pulls both Defender
      for Identity and Entra ID Protection alerts.
  (6) Every domain controller runs Defender for Endpoint, which carries the identity
      sensor, and the Defender for Identity playbook.
  (7) AMP Sections 2 and 7 link the baseline and the risk policy.
  (8) No user, group owner, or team owner may consent, the admin consent workflow's
      reviewers are an administrative group the Entra root builds and its requests
      expire, no application may add a password, application credentials stay within
      the SCuBA lifetimes, a detection watches consents, and AMP Section 12 states the
      consent rule. ID-1.6.1.

Run from the repository root: python infra/identity/check_identity_threat.py [baseline [authentication]]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
base = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'tenant-baseline.yaml'), encoding='utf-8'))
auth = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'authentication.yaml'), encoding='utf-8'))
status = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
errors = []

# The SCuBA Entra ID baseline's policies, as read on the date in the baseline's source.
SCUBA = ['1.1v1', '2.1v1', '2.2v1', '2.3v2', '2.4v1', '3.1v1', '3.2v2', '3.3v2', '3.4v1', '3.5v2', '3.6v1', '3.7v1',
         '3.8v1', '3.9v1', '4.1v1', '5.1v1', '5.2v1', '5.3v1', '5.5v1', '5.6v1', '5.7v1', '6.1v1', '7.1v1', '7.2v1',
         '7.3v1', '7.4v1', '7.5v1', '7.6v1', '7.7v1', '7.8v1', '7.9v1', '8.1v1', '8.2v1', '8.3v1', '9.1v1']
SCUBA = [f'MS.AAD.{p}' for p in SCUBA]

# (1)
listed = [p['id'] for p in base['policies']]
for pid in SCUBA:
    if listed.count(pid) != 1:
        errors.append(f'{pid}: must be listed exactly once, is listed {listed.count(pid)} times')
for pid in set(listed) - set(SCUBA):
    errors.append(f'{pid}: is not a policy of the SCuBA Entra ID baseline')

# (2)
for p in base['policies']:
    st = p.get('status')
    if st == 'met':
        path = os.path.join(ROOT, p.get('by', ''))
        if not p.get('by') or not os.path.isfile(path):
            errors.append(f"{p['id']}: is met by {p.get('by')}, which does not exist")
        elif str(p.get('setting', '')) not in open(path, encoding='utf-8').read():
            errors.append(f"{p['id']}: {p.get('by')} has no setting {p.get('setting')!r}")
    elif st == 'not_applicable':
        if not p.get('reason'):
            errors.append(f"{p['id']}: does not apply, but says no reason")
    elif st == 'gap':
        o = p.get('outcome')
        if o not in status:
            errors.append(f"{p['id']}: names outcome {o}, which the SIP does not have")
        elif status[o] == 'Done':
            errors.append(f"{p['id']}: waits on {o}, which is done, so the policy should now be met")
        if not p.get('note'):
            errors.append(f"{p['id']}: is a gap with no note on how {o} meets it")
    elif st == 'deviation':
        path = os.path.join(ROOT, p.get('by', ''))
        if not p.get('by') or not os.path.isfile(path) or str(p.get('setting', '')) not in open(path, encoding='utf-8').read():
            errors.append(f"{p['id']}: a deviation must name the file and setting that meet the rest of it")
        if not p.get('reason') or not str(p.get('ccb', '')).startswith('CCB-'):
            errors.append(f"{p['id']}: a deviation must give its reason and the board decision that accepted it")
        elif p['ccb'] not in open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read():
            errors.append(f"{p['id']}: names {p['ccb']}, which the decision log does not have")
    else:
        errors.append(f"{p['id']}: status {st!r} is not met, deviation, not_applicable, or gap")

# (3)
methods = set(base.get('disabled_methods', []))
if not {'Sms', 'Voice', 'Email'} <= methods:
    errors.append('MS.AAD.3.5: SMS, voice, and email must all be disabled')
by_id = {p['id']: p for p in base['policies']}
if by_id.get('MS.AAD.3.3v2', {}).get('status') == 'not_applicable' and 'MicrosoftAuthenticator' not in methods:
    errors.append('MS.AAD.3.3: marked not applicable, so Microsoft Authenticator must be disabled')

# (4)
risk = auth.get('risk', {})
if risk.get('block_user_risk') != ['high'] or risk.get('block_sign_in_risk') != ['high']:
    errors.append('high-risk users and sign-ins must be blocked, as AMP Section 7 says')
if 'medium' not in risk.get('reauthenticate_sign_in_risk', []):
    errors.append('a medium-risk sign-in must sign in again every time')
if risk.get('block_device_code') is not True:
    errors.append('device code sign-in must be blocked')

# (5)
names = set()
for path in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')):
    names |= {d['name'] for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']}
for p in base['policies']:
    if p.get('status') == 'met' and 'splunk/detections' in p.get('by', '') and p.get('setting') not in names:
        errors.append(f"{p['id']}: cites detection {p.get('setting')!r}, which does not exist")
for n in ('Defender for Identity alert on a domain controller', 'Entra ID Protection rated a user high risk'):
    if n not in names:
        errors.append(f'missing the detection: {n}')
src = {x['id']: x for x in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
what = src.get('platform-alerts', {}).get('what', '')
if 'Defender for Identity' not in what or 'Entra ID Protection' not in what:
    errors.append('the platform-alerts source must pull Defender for Identity and Entra ID Protection alerts')

# (6)
ansible = os.path.join(ROOT, 'infra', 'ansible')
for play in ('onboard-defender.yml', 'configure-defender-identity.yml'):
    hosts = [h for x in yaml.safe_load(open(os.path.join(ansible, play), encoding='utf-8')) for h in (x['hosts'] if isinstance(x['hosts'], list) else [x['hosts']])]
    if 'domain_controllers' not in hosts:
        errors.append(f'{play}: must run on the domain controllers')

# (7)
s2 = amp.split('## 2. Authentication Policy', 1)[1].split('\n## ', 1)[0]
s7 = amp.split('## 7. Session', 1)[1].split('\n## ', 1)[0]
if 'infra/identity/tenant-baseline.yaml' not in s2:
    errors.append('AMP Section 2 must link tenant-baseline.yaml')
if 'Defender for Identity' not in s7 or 'infra/identity/authentication.yaml' not in s7:
    errors.append('AMP Section 7 must describe identity threat detection and link the risk policy')

# (8)
c = base.get('consent', {})
if c.get('user_consent_policies') != []:
    errors.append('consent: no user, group owner, or team owner may consent to an application')
tfvars = open(os.path.join(HERE, 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
if f'"{c.get("reviewers")}"' not in tfvars or not 1 <= int(c.get('request_days', 0)) <= 30:
    errors.append('consent: the workflow needs reviewers from an administrative group the Entra root builds, and requests that expire within 30 days')
creds = c.get('app_credentials', {})
if creds.get('block_password_addition') is not True or creds.get('password_max_days', 999) > 180 or creds.get('certificate_max_days', 999) > 365:
    errors.append('consent: applications must add no password, and credentials must last at most 180 days for a password and 365 for a certificate')
if 'Application consent granted' not in names:
    errors.append('consent: missing the detection: Application consent granted')
s12 = amp.split('## 12. ', 1)[1].split('\n## ', 1)[0] if '## 12. ' in amp else ''
if 'admin consent workflow' not in s12:
    errors.append('AMP Section 12 must state the consent rule')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {s: sum(1 for p in base['policies'] if p['status'] == s) for s in ('met', 'deviation', 'not_applicable', 'gap')}
print(f"SCuBA Entra ID baseline: {count['met']} met, {count['deviation']} accepted deviations, {count['not_applicable']} not applicable, "
      f"{count['gap']} waiting on their outcomes; "
      f"risk policies and identity threat detections in place")
