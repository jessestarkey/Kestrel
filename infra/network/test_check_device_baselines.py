"""Prove check_device_baselines.py rejects a register that breaks one of its rules.

Each case edits a copy of device-baselines.yaml and runs the check on the copy.
Run from the repository root: python infra/network/test_check_device_baselines.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_device_baselines.py')
ORIG = open(os.path.join(HERE, 'device-baselines.yaml'), encoding='utf-8').read()
CASES = {
    'a class with no STIG release': ('      - { name: Palo Alto Networks IDPS STIG, release: V3R2, date: 2024-12-19 }',
                                     '      - { name: Palo Alto Networks IDPS STIG, release: null, date: 2024-12-19 }'),
    'a Phase 1 STIG with no date': ('      - { name: Cisco ACI Router STIG, release: V1R2, date: 2025-12-11 }',
                                    '      - { name: Cisco ACI Router STIG, release: V1R2, date: null }'),
    'a deviation with no board decision': ('    checked_with: STIG Manager manual review of the APIC\'s exported configuration\n    phase: 1\n    deviations: []',
                                           '    checked_with: STIG Manager manual review of the APIC\'s exported configuration\n    phase: 1\n    deviations:\n      - { rule: V-271924, reason: One server only, decision: pending, expires: 2099-01-01 }'),
    'an expired deviation': ('    checked_with: STIG Manager manual review of the APIC\'s exported configuration\n    phase: 1\n    deviations: []',
                             '    checked_with: STIG Manager manual review of the APIC\'s exported configuration\n    phase: 1\n    deviations:\n      - { rule: V-271924, reason: One server only, decision: CCB-2027-001, expires: 2020-01-01 }'),
    'the fabric root in no class': ('    configured_by: infra/network/aci\n', '    configured_by: The APIC by hand\n'),
    'one directory server': ('      - { name: dc-adds-02, address: dc-adds-02.kestrel.mil }\n', ''),
    'plain LDAP': ('    port: 636\n', '    port: 389\n'),
    'an unverified directory certificate': ('    verify_certificate: true\n', '    verify_certificate: false\n'),
    'two local accounts': ('{ count: 1, console_only: true, safe: KESTREL-Network }', '{ count: 2, console_only: true, safe: KESTREL-Network }'),
    'an admin source outside Tier 0': ('    - { name: alt-psm, address: 10.30.9.32/28 }', '    - { name: alt-psm, address: 10.30.20.0/24 }'),
    'Telnet left on': ('  disabled_services: [telnet, http, snmp]', '  disabled_services: [http, snmp]'),
    'SNMP below version 3': ('  snmp: { enabled: false, version: v3-authpriv }', '  snmp: { enabled: true, version: v2c }'),
    'a 30 minute idle timeout': ('  idle_timeout_minutes: 10\n', '  idle_timeout_minutes: 30\n'),
    'lockout after five failures': ('  lockout: { failed_attempts: 3, lockout_minutes: 15 }', '  lockout: { failed_attempts: 5, lockout_minutes: 15 }'),
    'an unknown IPv6 disposition': ('{ location: IT/OT DMZ, disposition: disabled,', '{ location: IT/OT DMZ, disposition: maybe,'),
    'a tunneling application the rule base allows': ('  tunneling_applications: [teredo, ipv6, 6to4, isatap, iptunnel]', '  tunneling_applications: [teredo, ipv6, 6to4, isatap, iptunnel, ssh]'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'device-baselines.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches device-baselines.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
