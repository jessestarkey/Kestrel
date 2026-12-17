"""Prove check_adaptive_access.py rejects a broken adaptive access register.

Each case writes an edited copy of adaptive-access.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_adaptive_access.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'adaptive-access.yaml'), encoding='utf-8').read()
CASES = {
    'a decision AMP Section 7 does not hold': ('result: Step up, enforced_by: KESTREL reauthenticate', 'result: Deny, enforced_by: KESTREL reauthenticate'),
    'a decision missing from the register': ('  - { condition: Medium sign-in risk on a privileged activation, result: Step up, enforced_by: KESTREL reauthenticate risky sign-ins every time }\n', ''),
    'a policy the Entra root does not build': ('enforced_by: KESTREL block device code sign-in }', 'enforced_by: KESTREL block legacy sign-in }'),
    'an enforcement with no policy or phase': ('enforced_by: Phase 3, with each nation', 'enforced_by: Later, with each nation'),
    'a party group the Entra root lacks': ('    group: performer_users', '    group: contractor_users'),
    'a delivery record that does not exist': ('delivery-parent-org-devices.md', 'delivery-parent-org-laptops.md'),
    'an agreement that is not signed': ('    agreement: KESTREL-ISA-2027-04', '    agreement: KESTREL-ISA-2027-99'),
    'an egress inside the address plan': ('egress_ranges: [203.0.113.0/27]', 'egress_ranges: [10.20.0.0/24]'),
    'two parties sharing an egress': ('egress_ranges: [203.0.113.0/27]', 'egress_ranges: [192.0.2.0/28]'),
    'a quarantine slower than 15 minutes': ('    quarantine_within_minutes: 15\n  parent-org', '    quarantine_within_minutes: 60\n  parent-org'),
    'program office staff given the desktops': ('  parent-org: [proxy]', '  parent-org: [proxy, vdi]'),
    'a desktop application ID the vendor path does not use': ('app_id: 270efc09-cd0d-444b-a71f-39af4910ec45', 'app_id: 00000000-cd0d-444b-a71f-39af4910ec45'),
}
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for label, (old, new) in CASES.items():
        if old not in REG:
            failed.append(f'{label}: the case no longer matches adaptive-access.yaml')
            continue
        path = os.path.join(tmp, 'adaptive-access.yaml')
        open(path, 'w', encoding='utf-8').write(REG.replace(old, new, 1))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_adaptive_access.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(f'{label}: the check passed')
        else:
            print(f'rejected: {label}: {r.stdout.strip().splitlines()[0]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} broken registers rejected')
