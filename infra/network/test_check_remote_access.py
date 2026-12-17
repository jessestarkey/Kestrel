"""Prove check_remote_access.py rejects a broken remote access register.

Each case writes an edited copy of remote-access.yaml and expects the check to fail.
Run from the repository root: python infra/network/test_check_remote_access.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'remote-access.yaml'), encoding='utf-8').read()
CASES = {
    'a path on a flow that does not exist': ('flow: F17, via: pool, pool: cssp', 'flow: F99, via: pool, pool: cssp'),
    'a path to a pool the register lacks': ('flow: F37, via: pool, pool: vendor', 'flow: F37, via: pool, pool: partner'),
    'an entry that admits more than HTTPS': ('  applications: [ssl]\n  # Remote access', '  applications: [ssl, ms-rdp]\n  # Remote access'),
    'a pool range that differs from its subnet': ('    range: 10.20.35.0/24', '    range: 10.20.37.0/24'),
    'a pool missing one of its rules': ('    rules: [f51-session-hosts-to-shared-services, f17-cssp-pool-to-monitoring]', '    rules: [f51-session-hosts-to-shared-services]'),
    'a pool reaching a rule that does not admit it': ('    rules: [f51-session-hosts-to-shared-services, f54-developer-pool-to-coding-agent]', '    rules: [f51-session-hosts-to-shared-services, f54-developer-pool-to-coding-agent, f17-cssp-pool-to-monitoring]'),
    'clipboard redirection turned on': ('  redirectclipboard: "i:0"', '  redirectclipboard: "i:1"'),
    'drive redirection turned on': ('  drivestoredirect: "s:"', '  drivestoredirect: "s:*"'),
    'the smart card kept from the desktop': ('  redirectsmartcards: "i:1"', '  redirectsmartcards: "i:0"'),
    'a public host pool': ('  host_pool_public_network_access: Disabled', '  host_pool_public_network_access: Enabled'),
    'a split tunnel exception': ('  tunnel_offered: false\n  exceptions: []', '  tunnel_offered: false\n  exceptions: [local printing]'),
    'a JIT window longer than the CMP allows': ('  max_hours: 3', '  max_hours: 8'),
    'a JIT priority past the final deny': ('  priority_range: [3900, 3949]', '  priority_range: [3900, 4100]'),
    'a standing SSH rule with no reason': ("    - { spoke: vdi, rule: fw-f48-scanning-tcp,", "    - { spoke: vdi, rule: fw-f48-scanning-tcp-retired,"),
    'a credential the KMP does not cover': ('  - { kind: SSH host keys,', '  - { kind: Shared SSH keys,'),
    'a proxy session longer than the sign-in frequency': ('  cookie_expire: 8h', '  cookie_expire: 14h'),
    'a root that builds a refused tunnel resource': ('refused_resources: [azurerm_point_to_site_vpn_gateway, ', 'refused_resources: [azurerm_linux_virtual_machine, azurerm_point_to_site_vpn_gateway, '),
    'a host pool category the root does not send': ('  host_pool_categories: [Checkpoint,', '  host_pool_categories: [AgentHealthStatus, Checkpoint,'),
    'a workspace category left out': ('  workspace_categories: [Checkpoint, Error, Management, Feed]', '  workspace_categories: [Checkpoint, Error, Management]'),
    'a failed connection threshold the detection does not use': ('  failed_connections_per_user: 5', '  failed_connections_per_user: 3'),
    'a host name pattern the hosts do not match': ("  host_name_pattern: '^avd-[a-z]{2,4}-[0-9]{2}$'", "  host_name_pattern: '^vdi-[a-z]{2,4}-[0-9]{2}$'"),
    'sessions ended by a group with no role on the spoke': ('  performed_by: KESTREL Platform Cloud Administrators', '  performed_by: KESTREL Platform Team Leads'),
    'sessions ended without the ISSO or ISSM': ('  approved_by: [ISSO on call, ISSM]', '  approved_by: [Platform Team lead]'),
    'a time limit the IRP does not state': ('  within_minutes: 15', '  within_minutes: 60'),
    'an idle limit past 15 minutes': ('  - { point: VDI session hosts, minutes: 15,', '  - { point: VDI session hosts, minutes: 30,'),
    'an idle limit that differs from what sets it': ('  - { point: Network device management sessions, minutes: 10,', '  - { point: Network device management sessions, minutes: 5,'),
}
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for label, (old, new) in CASES.items():
        if old not in REG:
            failed.append(f'{label}: the case no longer matches remote-access.yaml')
            continue
        path = os.path.join(tmp, 'remote-access.yaml')
        open(path, 'w', encoding='utf-8').write(REG.replace(old, new, 1))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_remote_access.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(f'{label}: the check passed')
        else:
            print(f'rejected: {label}: {r.stdout.strip().splitlines()[0]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} broken registers rejected')
