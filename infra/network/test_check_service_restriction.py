"""Prove check_service_restriction.py rejects a broken service restriction policy.

Each case writes an edited copy of service-restriction.yaml and expects the check to fail.
Run from the repository root: python infra/network/test_check_service_restriction.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'service-restriction.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a policy that allows by default': ('  default: deny', '  default: allow'),
    'a host offering Telnet': ('      - { name: WinRM over HTTPS, for Ansible, ports: [tcp/5986] }', '      - { name: Telnet for console access, ports: [tcp/23] }'),
    'SMB on 445 without naming SMBv1': ('ports: [tcp/445], distinct_from: smbv1,', 'ports: [tcp/445], distinct_from: none,'),
    'a service on a prohibited port with no how': (', distinct_from: snmp-v1-v2c, how: The device baselines turn SNMP v1 and v2c off and allow only the SNMPv3 users they list }', ' }'),
    'a malformed port': ('      - { name: NTP, on the time servers only, ports: [udp/123] }', '      - { name: NTP, on the time servers only, ports: [123] }'),
    'an enforcement point whose code is missing': ('    built_in: infra/ansible/roles/stig_rhel9', '    built_in: infra/ansible/roles/stig_rhel8'),
    'a planned point with no outcome': ('    planned: { phase: 3, outcome: DI-3.5, note:', '    planned: { phase: 3, note:'),
    'an asset type enforced only by a planned point': ('    enforced_by: [ground-segment-conduits, manufacturer-service-list]', '    enforced_by: [manufacturer-service-list]'),
    'an unknown enforcement point': ('    enforced_by: [paw-firewall, rule-base]', '    enforced_by: [paw-firewall, rule-base, intune]'),
    'a segment no asset type covers': ('    placed_in: [dc-mt1-data-lake, dc-mt2-data-lake, dc-ml-training-zone, dc-shared-reports, dc-forensics]', '    placed_in: [dc-mt1-data-lake, dc-mt2-data-lake, dc-ml-training-zone, dc-forensics]'),
    'a placement that does not exist': ('    placed_in: [vdi]', '    placed_in: [vdi, vdi-legacy]'),
    'an NSG port no asset type offers': ('      - { name: PostgreSQL over TLS, ports: [tcp/5432] }\n', ''),
    'an exempt citation with no reason': ('  F48: The vulnerability', '  F48: ""\n  F49: The vulnerability'),
    'an asset type with no services and no reason': ("    note: Session hosts take connections only through Azure Virtual Desktop's reverse connect, so they offer no inbound service.\n", ''),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches service-restriction.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_service_restriction.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken policies passed the check')
print(f'{len(CASES)} broken policies rejected')
