"""Check how people authenticate to KESTREL's OT and legacy components. ID-2.1.6.

The rules, from the SADD's ID-2.1 design and AMP Section 2:
  (1) Every component the system description deploys as a Cyber-Physical System
      (OT/ICS) has one entry, and every entry names such a component.
  (2) An entry that accepts a phishing-resistant authenticator names it. One that does
      not says why, and names at least two compensating controls of known kinds, one of
      them monitored, so no weak sign-in goes unseen.
  (3) A shared or local password is vaulted, and the safe is one privileged.yaml builds,
      with a Master Policy that makes each checkout exclusive and one-time.
  (4) An entry reached over a network names a network or gateway control, unless it is
      physical only.
  (5) Splunk raises each checkout from the safe, and the AMP points to this file.

Run from the repository root: python infra/identity/check_ot_authentication.py [ot-authentication.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ot-authentication.yaml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
detections = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml')))
KINDS = {'gateway', 'network', 'vaulted', 'monitored', 'physical'}
errors = []

# (1) Coverage of the OT components.
ot = set(re.findall(r'^\| ([^|]+?) \| [^|]+ \| [^|]*Cyber-Physical System \(OT/ICS\)[^|]* \|', desc, re.M))
listed = [c['component'] for c in reg['components']]
for c in sorted(ot - set(listed)):
    errors.append(f'{c}: an OT component with no authentication entry')
for c in sorted(set(listed) - ot):
    errors.append(f'{c}: not an OT component in the system description')
if len(listed) != len(set(listed)):
    errors.append('a component is listed twice')

# (2) to (4) Each entry.
safe = next((s for s in priv['cyberark']['safes'] if s['name'] == reg['vault']['safe']), None)
mp = priv['cyberark']['master_policy']
if not safe:
    errors.append(f"the vault safe {reg['vault']['safe']} is not one privileged.yaml builds")
if not (mp.get('enforce_check_in_check_out_exclusive_access') and mp.get('enforce_one_time_password_access')):
    errors.append('the Master Policy must make every checkout exclusive and one-time')
for c in reg['components']:
    n = c['component']
    if not c.get('authenticator'):
        errors.append(f'{n}: name the authenticator')
    if c.get('phishing_resistant'):
        continue
    kinds = [x.get('kind') for x in c.get('controls', [])]
    if not c.get('why_not'):
        errors.append(f'{n}: say why it cannot take a phishing-resistant authenticator')
    if set(kinds) - KINDS:
        errors.append(f'{n}: unknown control kinds {sorted(set(kinds) - KINDS)}')
    if len(set(kinds)) < 2 or 'monitored' not in kinds:
        errors.append(f'{n}: needs at least two kinds of compensating control, one of them monitored')
    if any(not x.get('how') for x in c.get('controls', [])):
        errors.append(f'{n}: each control says how it works')
    if re.search(r'password', c['authenticator'], re.I) and 'vaulted' not in kinds:
        errors.append(f'{n}: a password must be vaulted')
    if set(kinds) & {'vaulted'} and 'network' not in kinds and 'gateway' not in kinds and 'physical' not in kinds:
        errors.append(f'{n}: a vaulted credential needs a network, gateway, or physical restriction on where it is used')

# (5) Splunk and the AMP.
if reg['vault']['safe'] not in detections:
    errors.append(f"no Splunk detection raises checkouts from {reg['vault']['safe']}")
if 'ot-authentication.yaml' not in amp:
    errors.append('AMP Section 2 must point to ot-authentication.yaml')

if errors:
    sys.exit('\n'.join(errors))
weak = sum(1 for c in reg['components'] if not c.get('phishing_resistant'))
print(f'{len(listed)} OT components, {weak} with compensating controls in place of a phishing-resistant authenticator')
