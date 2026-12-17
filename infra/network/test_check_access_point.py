"""Prove check_access_point.py rejects a broken access point register.

Each case writes an edited copy of access-point.yaml and expects the check to fail.
Run from the repository root: python infra/network/test_check_access_point.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'access-point.yaml'), encoding='utf-8').read()
CASES = {
    'a boundary flow with no interface': ('  F31: dc-hub\n', ''),
    'a flow on an interface its protection does not name': ('  F11: dc-hub', '  F11: bcap'),
    'an interface for a flow inside the boundary': ('  F44: bcap\n', '  F44: bcap\n  F25: bcap\n'),
    'a site reaching the outside with no interface': ('    zones: [datacenter]', '    zones: [alternate-site]'),
    'a spoke module that keeps learned routes': ('    - bgp_route_propagation_enabled = false', '    - bgp_route_propagation_enabled = true'),
    'a root that builds a public path': ('  refused_resources: [azurerm_public_ip,', '  refused_resources: [azurerm_linux_virtual_machine, azurerm_public_ip,'),
    'a deny policy that does not exist': ('  policies: [kestrel-deny-public-ip, kestrel-deny-internet-paths]', '  policies: [kestrel-deny-public-ip, kestrel-deny-internet-paths, kestrel-deny-tunnels]'),
    'an inbound layer that only alerts': ('    - { layer: Threat Prevention on the hub firewalls, register: infra/network/threat-prevention.yaml, mode: block }\n    - { layer: The DMZ', '    - { layer: Threat Prevention on the hub firewalls, register: infra/network/threat-prevention.yaml, mode: alert }\n    - { layer: The DMZ'),
    'a telemetry rule that does not exist': ('rule: f43-management-logs-to-monitoring', 'rule: f43-logs'),
    'an administrative rule with no reason': ("    - { rule: f48-scanning, reason:", "    - { rule: f48-scanning-retired, reason:"),
    'management sources that differ from the session hosts': ('  sources: [dc-psm, alt-psm, dc-paws, alt-paws]', '  sources: [dc-psm, dc-paws, alt-paws]'),
    'a registration missing an exposed address': ('  exposed: [dmz-edge, dmz-vdi-brokers]', '  exposed: [dmz-edge]'),
    'a registration on the wrong applications': ('  exposed_applications: [ssl]', '  exposed_applications: [ssl, ssh]'),
    'an enclave accepting traffic before approval': ('  status: approved', '  status: requested'),
}
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for label, (old, new) in CASES.items():
        if old not in REG:
            failed.append(f'{label}: the case no longer matches access-point.yaml')
            continue
        path = os.path.join(tmp, 'access-point.yaml')
        open(path, 'w', encoding='utf-8').write(REG.replace(old, new, 1))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_access_point.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(f'{label}: the check passed')
        else:
            print(f'rejected: {label}: {r.stdout.strip().splitlines()[0]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} broken registers rejected')
