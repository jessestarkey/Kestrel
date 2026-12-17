"""Prove check_entitlements.py rejects a broken entitlement catalog.

Each case writes an edited copy of entitlements.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_entitlements.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'entitlements.yaml'), encoding='utf-8').read()
CASES = {
    'a role with no bundle': ('  - id: data-engineer\n    role: Data engineers and stewards', '  - id: data-engineer\n    role: Data wranglers'),
    'imagery analysts reaching Mission Team 2': ('    raw_collection: Mission Team 1\n', '    raw_collection: Mission Team 2\n'),
    'developers reaching raw collection': ("    raw_collection: none\n    approver: The team's lead", "    raw_collection: Mission Team 1\n    approver: The team's lead"),
    'IT Operations approving a bundle': ('    approver: ML Team lead\n\n  - id: platform-operator', '    approver: IT Operations lead\n\n  - id: platform-operator'),
    'provisioning before approval': ('  workflow: [Open, Approved, Provisioned, Closed]', '  workflow: [Open, Provisioned, Approved, Closed]'),
    'an approver allowed to provision': ('  approver_is_not_provisioner: true', '  approver_is_not_provisioner: false'),
    'no training prerequisite': ('  prerequisites: [Training complete, Rules of behavior acknowledged]', '  prerequisites: [Rules of behavior acknowledged]'),
    'a departure that keeps access': ('  on_departure: remove every bundle within 24 hours', '  on_departure: disable sign-in'),
    'no one approving the coding agent': ('      - { use_case: AIUC-007,', '      - { use_case: AIUC-004,'),
    'a privileged group in a bundle': ('    group: KESTREL-PLT-Operators', '    group: KESTREL Platform Cloud Administrators'),
    'a VDI pool the Entra root does not build': ('    - { pool: vendor,', '    - { pool: mission,'),
    'a VDI pool requested by a stranger': ('requestors: [cssp-analyst]', 'requestors: [contractor]'),
    'a yearly VDI review': ('  review: quarterly', '  review: annual'),
    'undecided members kept': ('  on_no_decision: removeAccess', '  on_no_decision: keepAccess'),
    'unused grants kept a year': ('  unused_days: 90', '  unused_days: 365'),
    'undecided proposals kept': ('  on_no_decision: remove\n', '  on_no_decision: keep\n'),
    'cloud roles never analyzed': ('    cloud_role: The last write', '    cloud_roles: The last write'),
    'a slow decision': ('  decision_days: 14', '  decision_days: 30'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches entitlements.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_entitlements.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken catalogs passed the check')
print(f'{len(CASES)} broken catalogs rejected')
