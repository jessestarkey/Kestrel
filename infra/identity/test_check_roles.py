"""Prove check_roles.py rejects a broken privileged role catalog or group baseline.

Each case writes an edited copy of roles.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_roles.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'roles.yaml'), encoding='utf-8').read()
CASES = {
    'a refused role with no reason': ('adopted: false, reason: "Application Administrator already covers app registrations, so a second overlapping role adds nothing" }', 'adopted: false }'),
    'an adopted role with a malformed ID': ('id: e8611ab8-c189-46e8-94e1-60213ab1f814', 'id: e8611ab8'),
    'a group holding a refused role': ('roles: [defender/KESTREL Endpoint Responder] }', 'roles: [defender/KESTREL Endpoint Responder, entra/Global Administrator] }'),
    'a Defender role changing tamper protection': ('permissions: [Security data basics (Read), Alerts (Manage), Response (Manage), Basic live response (Manage), Advanced live response (Manage)]\n      device_groups: [KESTREL Production', 'permissions: [Security data basics (Read), Core security settings (Manage)]\n      device_groups: [KESTREL Production'),
    'an adopted role no group holds': ('aks/Azure Kubernetes Service RBAC Reader, cyberark/Auditors', 'cyberark/Auditors'),
    'the ground segment with no administrator': ('jit: cyberark, surfaces: [ground-segment], roles: [cyberark/Safe user] }', 'jit: cyberark, surfaces: [datacenter], roles: [cyberark/Safe user] }'),
    'a team administering another team\'s spoke': ('surfaces: ["spoke:mt1-prod", "spoke:mt1-devtest"]', 'surfaces: ["spoke:mt1-prod", "spoke:mt2-devtest"]'),
    'the Data Team given a cloud role': ('team: ML, jit: pim-azure', 'team: Data Team, jit: pim-azure'),
    'a mission team administering the hub': ('team: Mission Team 2, jit: pim-azure, surfaces: ["spoke:mt2-prod"', 'team: Mission Team 2, jit: pim-azure, surfaces: [hub, "spoke:mt2-prod"'),
    'a Tier 0 role in a Tier 1 group': ('never Tier 0\'s",\n      roles: [entra/User Administrator,', 'never Tier 0\'s",\n      roles: [entra/Privileged Role Administrator, entra/User Administrator,'),
    'a unit administrator without its unit roles': ('never Tier 0\'s",\n      roles: [entra/User Administrator, entra/Groups Administrator,', 'never Tier 0\'s",\n      roles: [entra/Groups Administrator,'),
    'a unit-scoped role with no stated scope': ('scope: "Each team\'s administrative unit, never Tier 0\'s",', ''),
    'an approver group with an admin role': ('jit: standing, surfaces: [pki-hsm], roles: [cyberark/Safe approver] }\n  - { group: KESTREL PKI Officers', 'jit: standing, surfaces: [pki-hsm], roles: [cyberark/Safe approver, cyberark/Vault Admins] }\n  - { group: KESTREL PKI Officers'),
    'one Tier 0 administrator': ('tier0_administrators: [Owen Pritchard, Lena Marsh]', 'tier0_administrators: [Owen Pritchard]'),
    'the CSSP given a write role': ('roles: [azure/Reader, azure/Security Reader, azure/Log Analytics Reader, splunk/user] }', 'roles: [azure/Reader, azure/Contributor, azure/Log Analytics Reader, splunk/user, azure/Security Reader] }'),
    'an exception carried by the wrong group': ('  logging-admin: KESTREL Logging Administrators', '  logging-admin: KESTREL Security Readers'),
    'a gap renamed away from its custom role': ('  - { need: "Run containment playbooks"', '  - { need: "Run response playbooks"'),
    'a gap no custom role fills': ('filled_by: splunk/kestrel_detection_deployer }', 'outcome: ID-4.1.2 }'),
    'a Splunk custom role importing admin': ('      import_roles: []', '      import_roles: [admin]'),
    'a Splunk custom role writing every app': ('      app_write: [kestrel_detections]', '      app_write: []'),
    'a Splunk custom role holding a refused capability': ('capabilities: [edit_correlationsearches, schedule_search, search]', 'capabilities: [edit_correlationsearches, schedule_search, search, delete_by_keyword]'),
    'a custom role that stops naming what it leaves out': ('change_authentication, delete_by_keyword, can_delete,', 'change_authentication, delete_by_keyword,'),
    'a SOAR role editing playbook code': ('        Playbooks: [View, Execute]', '        Playbooks: [View, Execute, Edit Code]'),
    'a SOAR role over every repository': ('      repositories: [kestrel-containment]', "      repositories: ['*']"),
    'a custom role held by a group and a pipeline': ('      repositories: [kestrel-containment]', '      held_by: The containment pipeline\n      repositories: [kestrel-containment]'),
    'a containment group the exception does not name': ('containment: [KESTREL Containment Operators, KESTREL CSSP Containment Operators]', 'containment: [KESTREL Containment Operators]'),
    'a group spanning the HSMs and the tenant': ('jit: cyberark, surfaces: [pki-hsm, vault, backup]', 'jit: cyberark, surfaces: [pki-hsm, vault, backup, tenant]'),
    'a standing administering group': ('team: Mission Team 1, jit: pim-azure', 'team: Mission Team 1, jit: standing'),
    'a cluster group whose ID does not match the spoke': ('object_id: 00000000-0000-0000-0000-000000000113', 'object_id: 00000000-0000-0000-0000-000000000199'),
    'a safe user missing from the baseline': ('  - { group: KESTREL Platform Database Administrators', '  - { group: KESTREL Platform DB Administrators'),
    'a surface KESTREL does not have': ('surfaces: [ground-segment], roles: [cyberark/Safe approver] }', 'surfaces: [launch-site], roles: [cyberark/Safe approver] }'),
    'server administrators reaching the logging servers': ('  - { group: KESTREL Platform Server Administrators, excludes: [security-platform], ', '  - { group: KESTREL Platform Server Administrators, '),
    'a Platform Team group administering the logging platform': ('jit: cyberark, surfaces: [datacenter, alternate-site], roles: [cyberark/Safe user] }\n  - { group: KESTREL Fleet Operations Maintainers', 'jit: cyberark, surfaces: [datacenter, alternate-site, security-platform], roles: [cyberark/Safe user] }\n  - { group: KESTREL Fleet Operations Maintainers'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches roles.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_roles.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
