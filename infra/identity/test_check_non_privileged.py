"""Prove check_non_privileged.py rejects a broken non-privileged access model.

Each case writes an edited copy of non-privileged.yaml or unauthenticated.yaml and
expects the check to fail. The unedited files must pass.
Run from the repository root: python infra/identity/test_check_non_privileged.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'reg': 'non-privileged.yaml', 'unauth': 'unauthenticated.yaml'}
ORIG = {k: open(os.path.join(HERE, f), encoding='utf-8').read() for k, f in FILES.items()}
CASES = {
    'members may register applications': ('reg', '      allowedToCreateApps: false', '      allowedToCreateApps: true'),
    'members may create security groups': ('reg', '      allowedToCreateSecurityGroups: false', '      allowedToCreateSecurityGroups: true'),
    'directory reading turned off': ('reg', '      allowedToReadOtherUsers: true', '      allowedToReadOtherUsers: false'),
    'user consent set here instead of ID-1.6': ('reg', '      allowedToCreateTenants: false', '      allowedToCreateTenants: false\n      permissionGrantPoliciesAssigned: []'),
    'self-service password reset left on': ('reg', '      allowedToUseSSPR: false', '      allowedToUseSSPR: true'),
    'users may join computers': ('reg', '    ms-DS-MachineAccountQuota: 0', '    ms-DS-MachineAccountQuota: 10'),
    'GitLab allows public projects': ('reg', '    restricted_visibility_levels: [public]', '    restricted_visibility_levels: []'),
    'a refused role with no reason': ('reg', 'adopted: false, reason: "Backlogs live in Jira, so no one plans work in GitLab" }', 'adopted: false }'),
    'an Azure role with no ID': ('reg', 'id: fb879df8-f326-4884-b1cf-06f3ad86be52', 'id: fb879df8'),
    'people given a workload-only vault role': ('reg', 'id: 4633458b-17de-408a-b874-0445c86b69e6, adopted: false, reason: "The Key Vault role separation policy lets only a workload hold it" }',
                                                'id: 4633458b-17de-408a-b874-0445c86b69e6, adopted: true, note: "Developers read test secrets" }'),
    'a grant holding a refused role': ('reg', '      - { platform: azure, role: Desktop Virtualization User, scope: vdi:cssp }', '      - { platform: azure, role: Virtual Machine Administrator Login, scope: vdi:cssp }'),
    'an adopted role no grant holds': ('reg', 'adopted: false, reason: "Backlogs live in Jira, so no one plans work in GitLab" }', 'adopted: true, note: "Plans work" }'),
    'a bundle with no grant entry': ('reg', '  - bundle: it-operations\n    roles:\n      - { platform: jira, role: jira-software-users, scope: jira:it-operations }\n      - { platform: jira, role: Service Desk Customer, scope: jira:servicedesk }\n      - { platform: confluence, role: confluence-users, scope: confluence:it-operations }\n', ''),
    'an analyst reaching the other team\'s space': ('reg', 'confluence:mission-team-1 }', 'confluence:mission-team-2 }'),
    'a data engineer in the ML group': ('reg', 'scope: gitlab:kestrel/data-team }', 'scope: gitlab:kestrel/ml-team }'),
    'a bundle in a pool it cannot request': ('reg', '      - { platform: azure, role: Desktop Virtualization User, scope: vdi:platform }', '      - { platform: azure, role: Desktop Virtualization User, scope: vdi:cssp }'),
    'the CSSP reaching the shared reports': ('reg', '      - { platform: azure, role: Desktop Virtualization User, scope: vdi:cssp }', '      - { platform: azure, role: Desktop Virtualization User, scope: vdi:cssp }\n      - { platform: confluence, role: confluence-users, scope: confluence:mission-reports }'),
    'a partner reaching a team space': ('reg', '      - { platform: custom, role: partner-nation-reader, scope: app:partner-api }', '      - { platform: custom, role: partner-nation-reader, scope: app:partner-api }\n      - { platform: jira, role: Service Desk Customer, scope: jira:servicedesk }'),
    'a custom role scoped to another application': ('reg', 'scope: app:workbench }', 'scope: app:analyst-portal }'),
    'a custom role holding an administrative permission': ('reg', 'permissions: [products.read, products.annotate, reports.draft]', 'permissions: [products.read, products.annotate, reports.draft, users.manage]'),
    'a custom role with a permission its application lacks': ('reg', 'permissions: [signals.read, signals.annotate, reports.draft]', 'permissions: [signals.read, signals.annotate, reports.draft, signals.export]'),
    'a permission left out without a reason': ('reg', '      - { permission: collection.retask, reason: "Retasking a collection is an operator decision taken at the station, not in the workbench" }\n', ''),
    'one team holding the other team\'s role': ('reg', '{ platform: custom, role: mt2-analyst, scope: app:workbench }', '{ platform: custom, role: mt1-analyst, scope: app:analyst-portal }'),
    'a custom role on no edge application': ('reg', '    application: workbench\n', '    application: signals-console\n'),
    'an app role with no ID': ('reg', '    app_role_id: 05029d36-4a20-4c04-bec1-04ce94ed3c0c\n', ''),
    'an action with no justification': ('unauth', '    justification: A user cannot authenticate without first reaching the page that authenticates them.\n', ''),
    'the revocation responder not inventoried': ('unauth', 'where: pki.kestrel.mil/crl and ocsp.kestrel.mil', 'where: pki.kestrel.mil/crl'),
    'the health probes not inventoried': ('unauth', '    covers: [health_path]\n', ''),
    'a removed path no longer held off': ('unauth', 'setting: kestrel-acr-anonymous-pull-disabled }', 'setting: kestrel-acr-anonymous-pull-allowed }'),
    'no answer on emergency functions': ('unauth', 'emergency_functions: none', 'emergency_functions:'),
}


def run(paths):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check_non_privileged.py'), paths['reg'], paths['unauth']],
                          capture_output=True, text=True)


base = run({k: os.path.join(HERE, f) for k, f in FILES.items()})
if base.returncode:
    sys.exit('the unedited files fail the check:\n' + base.stdout)
failed = []
for name, (which, old, new) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches {FILES[which]}'
    paths = {k: os.path.join(HERE, f) for k, f in FILES.items()}
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG[which].replace(old, new))
    paths[which] = f.name
    r = run(paths)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken models passed the check')
print(f'{len(CASES)} broken models rejected')
