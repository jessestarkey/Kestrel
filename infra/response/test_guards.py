"""Prove the containment guards refuse what no playbook may touch. RS-3.1.1 and RS-3.1.3.

The identity guard reads the break-glass register and the Tier 0 account group from the
identity code, and the workload guard reads the containment register.
Run from the repository root: python infra/response/test_guards.py
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import identity_guard, workload_guard  # noqa: E402

tfvars = open(os.path.join(ROOT, 'infra', 'identity', 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
TIER0 = re.search(r'tier0_accounts\s*=\s*"([^"]+)"', tfvars).group(1)
CONT = yaml.safe_load(open(os.path.join(HERE, 'containment.yaml'), encoding='utf-8'))
OWNER = 'KESTREL SOAR Identity Containment'
CASES = [
    ('a break-glass account', identity_guard.decide({'kind': 'user', 'userPrincipalName': 'BG-FIDO2@kestrel.onmicrosoft.us'}), 'refuse'),
    ('a Tier 0 account', identity_guard.decide({'kind': 'user', 'userPrincipalName': 't0-owen@kestrel.mil', 'memberOf': [TIER0]}), 'refuse'),
    ('an ordinary account', identity_guard.decide({'kind': 'user', 'userPrincipalName': 'ana.silva@kestrel.mil', 'memberOf': []}), 'approval'),
    ('a user with no name', identity_guard.decide({'kind': 'user'}), 'refuse'),
    ("SOAR's own identity", identity_guard.decide({'kind': 'servicePrincipal', 'displayName': OWNER, 'owners': [OWNER]}), 'refuse'),
    ("a SOAR identity entered in the inventory", identity_guard.decide({'kind': 'servicePrincipal', 'displayName': 'KESTREL SOAR Recovery Watch', 'owners': [OWNER]}), 'refuse'),
    ('an agent identity SOAR owns', identity_guard.decide({'kind': 'servicePrincipal', 'displayName': 'mission-planning-agent', 'owners': [OWNER]}), 'approval'),
    ('an identity SOAR does not own', identity_guard.decide({'kind': 'servicePrincipal', 'displayName': 'release-runner', 'owners': []}), 'refuse'),
    ('a device object', identity_guard.decide({'kind': 'device', 'displayName': 'x'}), 'refuse'),
    ('a workload the register allows', workload_guard.decide('aks-plat-prod', CONT), 'approval'),
    ('a workload the register prohibits', workload_guard.decide('agw-dmz-edge', CONT), 'refuse'),
    ('a fleet asset', workload_guard.decide('spare-gcs-01', CONT), 'refuse'),
    ('a workload the register lacks', workload_guard.decide('vm-unknown-01', CONT), 'approval'),
    ('an empty asset name', workload_guard.decide('', CONT), 'refuse'),
]
failed = []
for name, out, want in CASES:
    ok = out['decision'] == want
    print(f"{'ok' if ok else 'WRONG'}: {name} ({out['decision']})")
    if not ok:
        failed.append(name)
if workload_guard.decide('vm-unknown-01', CONT).get('approver') != 'The ISSM':
    failed.append('an unlisted workload is approved by the ISSM')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} guard decisions right')
