"""Prove check_host_protection.py rejects a broken host protection register.

Each case edits a copy of host-protection.yaml or the defender_endpoint role's defaults,
and expects the check to fail for its own reason.
Run from the repository root: python infra/endpoint/test_check_host_protection.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DE = os.path.join(ROOT, 'infra', 'ansible', 'roles', 'defender_endpoint', 'defaults', 'main.yml')
ORIG = {'register': open(os.path.join(HERE, 'host-protection.yaml'), encoding='utf-8').read(),
        'defender': open(DE, encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'controlled folder access only auditing': ('defender', '  controlled_folder_access: 1', '  controlled_folder_access: 2', 'controlled folder access must block'),
    'network protection off on servers': ('defender', '  network_protection_on_server: 1', '  network_protection_on_server: 0', 'servers included'),
    'control flow guard off': ('defender', '    cfg: true', '    cfg: false', 'turn on cfg'),
    'memory integrity off': ('defender', '    memory_integrity: 1', '    memory_integrity: 0', 'memory integrity'),
    'DMA protection required on Azure': ('defender', '    platform_security: 1', '    platform_security: 3', 'Secure Boot only'),
    'Credential Guard skipped on member servers': ('defender', '    credential_guard_except: [domain_controllers]', '    credential_guard_except: [domain_controllers, adfs_servers]', 'only on the domain controllers'),
    'protected folders for a group that does not exist': ('defender', '    veeam_backup_servers:\n      folders:', '    veeam_servers:\n      folders:', 'protected folders must name'),
    'RHEL ASLR weakened': ('defender', '    kernel.randomize_va_space: "2"', '    kernel.randomize_va_space: "1"', 'full address space layout randomization'),
    'SELinux permissive': ('defender', '  selinux: Enforcing', '  selinux: Permissive', 'SELinux enforcing'),
    'a Linux gap with no cover': ('register', ' covered_by: The hub firewalls\' threat prevention and the DNS resolvers\' malicious domain filtering block the same connections on the network }', ' }', 'what covers the rest'),
    'a protection with no activity': ('register', '    activity: DI-5.2.2\n', '', 'names no activity'),
    'a port the asset type does not offer': ('register', "    app_hosts: { os: rhel, asset_type: rhel-server, ports: [tcp/443] }", "    app_hosts: { os: rhel, asset_type: rhel-server, ports: [tcp/443, tcp/8080] }", 'does not offer'),
    'an asset type the policy lacks': ('register', 'asset_type: privileged-access-workstation', 'asset_type: admin-workstation', 'names no asset type'),
    'a group the inventory lacks': ('register', '    postgresql_servers: { os: rhel,', '    postgres_servers: { os: rhel,', 'the inventory does not have'),
    'a host with no firewall group': ('register', "    cyberark_vaults: { os: windows, asset_type: windows-server, ports: [tcp/1858, tcp/5986] }\n", '', 'in no firewall group'),
    'a Windows host given only a Linux group': ('register', "    certificate_authorities: { os: windows,", "    certificate_authorities: { os: rhel,", 'in no firewall group'),
    'inbound allowed by default': ('register', '  rhel_default_zone: drop', '  rhel_default_zone: public', 'deny inbound by default'),
    'a planned allowlist with nothing left to do': ('register', '    note: The VDI image takes the same allowlist', '    detail: The VDI image takes the same allowlist', 'says what remains'),
    'no web categories blocked': ('register', '  blocked_categories: [Adult content, High bandwidth, Legal liability, Leisure, Uncategorized]', '  blocked_categories: []', 'at least one category'),
}
check = os.path.join(HERE, 'check_host_protection.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory() as tmp:
        reg, de = os.path.join(tmp, 'host-protection.yaml'), os.path.join(tmp, 'defender.yml')
        for path, key in ((reg, 'register'), (de, 'defender')):
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, HOST_PROTECTION_DEFENDER=de)
        r = subprocess.run([sys.executable, check, reg], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
