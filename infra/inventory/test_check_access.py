"""Prove check_access.py rejects broken inventory access.

Each case edits a copy of access.yaml and runs the check on the copy.
Run from the repository root: python infra/inventory/test_check_access.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'access.yaml'), encoding='utf-8').read()
CASES = {
    'the Security Team able to change records': ('    Object Schema Developers: [svc-assets-resource-graph,', '    Object Schema Developers: [KESTREL Security Readers, svc-assets-resource-graph,'),
    'the Security Team with no view role': ('    Object Schema Users: [KESTREL Security Readers]\n', '    Object Schema Users: []\n'),
    'the CSSP given direct access': ('    Object Schema Users: [KESTREL Security Readers]\n', '    Object Schema Users: [KESTREL Security Readers, KESTREL CSSP Readers]\n'),
    'a member that is not a group or integration': ('    Object Schema Managers: [KESTREL Platform Cloud Administrators]\n', '    Object Schema Managers: [KESTREL Platform Cloud Administrators, jdoe]\n'),
    'a read role the Security Team does not hold': ('read_role: splunk/user }', 'read_role: splunk/ess_analyst }'),
    'a group that is not the Security Team': ('security_team_group: KESTREL Security Readers\n', 'security_team_group: KESTREL Platform Cloud Administrators\n'),
    'a discovery account managing the schema': ('    Object Schema Managers: [KESTREL Platform Cloud Administrators]\n', '    Object Schema Managers: [KESTREL Platform Cloud Administrators, svc-assets-apic]\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'access.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches access.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_access.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken access files passed the check')
print(f'{len(CASES)} broken access files rejected')
