"""Prove check_privileged.py rejects a broken privileged access policy.

Each case writes an edited copy of privileged.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_privileged.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'privileged.yaml'), encoding='utf-8').read()
CASES = {
    'Tier 0 administered from the VDI pool': ('    admin_device: paw\n', '    admin_device: admin-vdi\n'),
    'a PAW rule that skips compliance': ('rule: device.trustType -eq "ServerAD" -and device.isCompliant -eq True -and', 'rule: device.trustType -eq "ServerAD" -and'),
    'a Tier 0 silo without the domain controllers': (', "OU=Domain Controllers"]', ']'),
    'an eight-hour Tier 0 ticket': ('    tgt_lifetime_minutes: 240', '    tgt_lifetime_minutes: 480'),
    'Tier 0 for four hours': ('  tier0:\n    max_activation: PT1H', '  tier0:\n    max_activation: PT4H'),
    'Tier 0 without approval': ('    max_activation: PT1H\n    require_approval: true', '    max_activation: PT1H\n    require_approval: false'),
    'eligibility for a year': ('  tier1:\n    max_activation: PT4H\n    require_approval: false\n    eligible_expire_after: P90D', '  tier1:\n    max_activation: PT4H\n    require_approval: false\n    eligible_expire_after: P365D'),
    'activation without a fresh sign-in': ('  require_multifactor_authentication: true', '  require_multifactor_authentication: false'),
    'activation without a ticket number': ('  require_ticket_info: true', '  require_ticket_info: false'),
    'Owner as Tier 1': ('{ role: Owner, id: 8e3af657-a8ff-443c-a75c-2fe8c4bcb635, tier: tier0 }', '{ role: Owner, id: 8e3af657-a8ff-443c-a75c-2fe8c4bcb635, tier: tier1 }'),
    'a group the Entra root does not build': ('  - group: KESTREL IT Operations Account Administrators', '  - group: KESTREL Helpdesk'),
    'backup without dual control': ('Backup Administrators, approvers: KESTREL ISSOs, dual_control: true', 'Backup Administrators, approvers: KESTREL ISSOs, dual_control: false'),
    'logging without dual control': ('Logging Administrators, approvers: KESTREL ISSOs, dual_control: true', 'Logging Administrators, approvers: KESTREL ISSOs, dual_control: false'),
    'no safe for the hypervisors': ('name: KESTREL-Hypervisors, holds: "KVM host root accounts",', 'name: KESTREL-Hypervisors, holds: \"Spare accounts\",'),
    'session recording off': ('    record_and_save_session_activity: true', '    record_and_save_session_activity: false'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches privileged.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_privileged.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken policies passed the check')
print(f'{len(CASES)} broken policies rejected')
