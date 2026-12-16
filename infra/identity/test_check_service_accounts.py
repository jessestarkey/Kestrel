"""Prove check_service_accounts.py rejects a broken service account inventory.

Each case writes an edited copy of workloads.yaml and expects the check to fail. The
unedited file must pass.
Run from the repository root: python infra/identity/test_check_service_accounts.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8').read()
CASES = {
    'an account a file names but the inventory does not hold': (
        '  application_accounts:\n    - { name: svc-dtrack,', '  application_accounts:\n    - { name: svc-dtrack-old,'),
    'an account listed twice': (
        '    - name: svc-panos-ldap\n', '    - name: svc-apic-ldap\n'),
    'an account with no service desk request': ('      request: KSD-2316\n', ''),
    'an owner with no directory OU': (
        '      request: KSD-2315\n      owner: Platform Team', '      request: KSD-2315\n      owner: Network Team'),
    'a service account in the cloud': (
        '      request: KSD-2314\n      owner: Platform Team\n      tier: tier0\n      sites: [datacenter]',
        '      request: KSD-2314\n      owner: Platform Team\n      tier: tier0\n      sites: [plat-prod]'),
    'a gMSA with no host group': ('retrievers: { group: KESTREL-T0-ADFS-Hosts, hosts: adfs_servers }', 'retrievers: { group: KESTREL-T0-ADFS-Hosts, hosts: adfs_farm }'),
    'a password account named as a gMSA': ('    - name: svc-keyfactor\n', '    - name: gmsa-keyfactor\n'),
    'a certificate account on the workload TLS profile': ('certificate: { profile: service-account,', 'certificate: { profile: workload-tls,'),
    'a certificate account whose code signs in with a password': (
        'code: infra/ansible/roles/cyberark_safes/tasks/main.yml }', 'code: infra/ansible/roles/dns_logging/tasks/main.yml }'),
    'a secret account with no reason': (
        '      why_not_stronger: Veeam\'s PowerShell sign-in takes a user name and password, and the account must be marked as a Veeam service account.\n', ''),
    'a Tier 1 password in a Tier 0 safe': (
        '      secret: { safe: KESTREL-ServiceAccounts, delivery: ccp }\n      why_not_stronger: The WAPI',
        '      secret: { safe: KESTREL-ServiceAccountsT0, delivery: ccp }\n      why_not_stronger: The WAPI'),
    'a password in a safe the CPM does not manage': ("secret: { safe: KESTREL-ServiceAccountsT0, delivery: cpm-usage }", "secret: { safe: KESTREL-Tier0State, delivery: cpm-usage }"),
    'a password read from a file': ("secret: { safe: KESTREL-ServiceAccountsT0, delivery: cpm-usage }", "secret: { safe: KESTREL-ServiceAccountsT0, delivery: config-file }"),
    'an LDAP bind rotated apart from its apply': (
        'consumer: { kind: opentofu, file: infra/network/aci/variables.tf, variable: ldap_bind_password }',
        'consumer: { kind: opentofu, file: infra/network/aci/variables.tf, variable: ldap_bind_password }\n      secret: { safe: KESTREL-ServiceAccounts, delivery: ccp }'),
    'an OpenTofu variable that is not sensitive': ('variable: ldap_bind_password }\n\n    - name: svc-panos-ldap', 'variable: ldap_bind_dn }\n\n    - name: svc-panos-ldap'),
    'a consumer file that does not name the account': (
        'consumer: { kind: windows-service, file: infra/crypto/pki/monitoring.yaml }', 'consumer: { kind: windows-service, file: infra/crypto/pki/renewal.yaml }'),
    'an application token outside the secrets register': ('secret: dtrack-jira-token,', 'secret: dtrack-jira-password,'),
}
base = subprocess.run([sys.executable, os.path.join(HERE, 'check_service_accounts.py')], capture_output=True, text=True)
if base.returncode:
    sys.exit('the unedited inventory fails the check:\n' + base.stdout)
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches workloads.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_service_accounts.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inventories passed the check')
print(f'{len(CASES)} broken inventories rejected')
