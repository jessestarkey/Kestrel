"""Prove check_tier0.py rejects a register that breaks one of its rules.

Each case edits a copy of tier0.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_tier0.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_tier0.py')
ORIG = open(os.path.join(HERE, 'tier0.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'unsigned LDAP allowed': ('name: LDAPServerIntegrity, data: 2', 'name: LDAPServerIntegrity, data: 1'),
    'weak certificate mapping accepted': ('name: StrongCertificateBindingEnforcement, data: 2', 'name: StrongCertificateBindingEnforcement, data: 1'),
    'RC4 allowed': ('data: 2147483640', 'data: 2147483644'),
    'the spooler left running': ('disabled_services: [Spooler]', 'disabled_services: []'),
    'unconstrained delegation on a server': ('unconstrained_delegation: [domain controllers]', 'unconstrained_delegation: [domain controllers, dc-app-01]'),
    'constrained delegation with no SIA': ('constrained_delegation: []', 'constrained_delegation: [{ account: svc-app }]'),
    'an AdminSDHolder addition': ('adminsdholder_extra_principals: []', 'adminsdholder_extra_principals: [KESTREL Helpdesk]'),
    'users may join computers': ('machine_account_quota: 0', 'machine_account_quota: 10'),
    # (2)
    'the SAN edit flag kept': ('edit_flags_removed: [EDITF_ATTRIBUTESUBJECTALTNAME2]', 'edit_flags_removed: []'),
    'unencrypted requests accepted': ('interface_flags_set: [IF_ENFORCEENCRYPTICERTREQUEST]', 'interface_flags_set: []'),
    'web enrollment installed': ('absent_features: [ADCS-Web-Enrollment, ', 'absent_features: ['),
    'an enrollment agent': ('enrollment_agents: []', 'enrollment_agents: [svc-enroll]'),
    'a broad CA manager': ('ca_managers: [KESTREL Tier 0 Key Custodians]', 'ca_managers: [Domain Users]'),
    'an online root': ('root_offline: kestrel-root-ca', 'root_offline: kestrel-issuing-ca-1'),
    # (3)
    'a template missing': ('  KESTRELCodeSigning: { subject: request, enroll: [svc-keyfactor] }\n', ''),
    'ESC1 on workload TLS': ('KESTRELWorkloadTLS: { subject: request, enroll: [svc-keyfactor] }', 'KESTRELWorkloadTLS: { subject: request, enroll: [svc-keyfactor, KESTREL Developers] }'),
    'a broad group enrolls in a request template': ('KESTRELFleetDevice: { subject: request, enroll: [svc-keyfactor] }', 'KESTRELFleetDevice: { subject: request, enroll: [Authenticated Users], manager_approval: true }'),
    'break-glass without approval': ('enroll: [KESTREL Tier 0 Key Custodians], manager_approval: true }', 'enroll: [KESTREL Tier 0 Key Custodians] }'),
    'a broad template owner': ('template_owners: [KESTREL Tier 0 Key Custodians]', 'template_owners: [Domain Users]'),
    # (4)
    'two active sync servers': ('alt-sync-01.kestrel.mil: { mode: staging }', 'alt-sync-01.kestrel.mil: { mode: active }'),
    'a sync server outside the inventory': ('dc-sync-01.kestrel.mil: { mode: active }', 'dc-sync-09.kestrel.mil: { mode: active }'),
    'sync servers outside the silo': ('  ou: "OU=Servers,OU=Tier 0"', '  ou: "OU=Data Center,OU=Servers"'),
    'password hash sync granted': ('connector_permissions: [Set-ADSyncBasicReadPermissions, ', 'connector_permissions: [Set-ADSyncPasswordHashSyncPermissions, Set-ADSyncBasicReadPermissions, '),
    'a password Entra connector': ('entra_authentication: application', 'entra_authentication: user'),
    'soft match allowed': ('block_soft_match: true', 'block_soft_match: false'),
    # (5)
    'one krbtgt reset': ('    resets: 2', '    resets: 1'),
    'krbtgt resets too close': ('    wait_hours: 10', '    wait_hours: 2'),
    'krbtgt yearly': ('    every_days: 180', '    every_days: 365'),
    'LAPS passwords in clear': ('    encryption: true', '    encryption: false'),
    'LAPS takes restore mode': ('    backup_dsrm: false', '    backup_dsrm: true'),
    'LAPS every 90 days': ('    password_age_days: 30', '    password_age_days: 90'),
    'a connector in a missing safe': ('safe: KESTREL-Directory', 'safe: KESTREL-Nowhere'),
    'a vaulted account rotated yearly': ('safe: KESTREL-PKI, every_days: 90', 'safe: KESTREL-PKI, every_days: 365'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'tier0.yaml')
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
print(f'check_tier0.py rejected all {len(CASES)} broken copies')
