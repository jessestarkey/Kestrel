"""Prove check_device_compliance.py rejects a register that breaks one of its rules.

Each case edits a copy of device-compliance.yaml and runs the check on the copy.
Run from the repository root: python infra/endpoint/test_check_device_compliance.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_device_compliance.py')
ORIG = open(os.path.join(HERE, 'device-compliance.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'a check the CMP does not list': ('cmp: App Control for Business enforced', 'cmp: App Control for Business audited'),
    'a CMP check left out': ('    cmp: Virtualization-based security and Credential Guard on\n', '    cmp: BitLocker on, with Secure Boot and a healthy TPM\n'),
    'a discovery script that never reports compliant': ("if ($dg.CodeIntegrityPolicyEnforcementStatus -eq 2) { 'Compliant' }", "if ($dg.CodeIntegrityPolicyEnforcementStatus -eq 2) { 'OK' }"),
    'a patch age that differs from its script': ('max_age_days: 14', 'max_age_days: 30'),
    # (2)
    'a check setting the policy does not require': ('      tpmRequired: true\n      codeIntegrityEnabled: true\n', '      codeIntegrityEnabled: true\n'),
    'a policy that ignores the baseline': ('configurationManagerComplianceRequired: true', 'configurationManagerComplianceRequired: false'),
    # (3)
    'a filter that does not exist': ('filter: admin-vdi', 'filter: vendor-vdi'),
    'a group missing the filter devices': ('-startsWith "KPAW-"', '-startsWith "KADM-"'),
    'a group of the wrong join type': ('(device.deviceTrustType -eq "AzureAD")', '(device.deviceTrustType -eq "ServerAD")'),
    'planned enrollment with nothing remaining': (', note: No code builds the host pools yet. The host pool code sets enrollment when it is written.', ''),
    # (4)
    'a quarantine OU inside the silo': ('quarantine_ou: "OU=Quarantined Workstations,OU=Tier 0"', 'quarantine_ou: "OU=Servers,OU=Tier 0"'),
    'a quarantine OU the directory does not build': ('quarantine_ou: "OU=Quarantined Workstations,OU=Tier 0"', 'quarantine_ou: "OU=Held Workstations,OU=Tier 0"'),
    'another silo': ('silo: KESTREL-Tier0', 'silo: KESTREL-Tier1'),
    # (5)
    'a site server outside the inventory': ('site_server: dc-cm-01.kestrel.mil', 'site_server: dc-cm-02.kestrel.mil'),
    # (6)
    'events the detections do not search': ('events: { removed: 4101, restored: 4102 }', 'events: { removed: 4201, restored: 4202 }'),
    'a reimage threshold the detection misses': ('reimage_after_hours: 24', 'reimage_after_hours: 48'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'device-compliance.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, encoding='utf-8')

if run(ORIG).returncode != 0:
    failed.append('the unchanged register')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the register')
        continue
    r = run(ORIG.replace(old, new, 1))
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_device_compliance.py rejected all {len(CASES)} broken copies')
