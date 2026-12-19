"""Prove check_apis.py rejects a broken runtime API inventory.

Each case edits a copy of the inventory, in a temporary folder outside the repository,
and expects the check to fail.
Run from the repository root: python infra/inventory/test_check_apis.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'apis.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'an intake API with no entry': ("  - id: jira-rest\n    application: jira\n", "  - id: jira-rest\n    application: splunk\n"),
    'GitLab GraphQL with no GraphQL entry': ('    kind: graphql\n', '    kind: rest\n'),
    'a schema intake never recorded': ("    schema: The OpenAPI file Dependency-Track serves at /api/openapi.json", "    schema: A schema someone wrote later"),
    'a route the partner schema does not declare': ('      - POST /partner/v1/nations/{nation}/products/search\n', '      - POST /partner/v1/nations/{nation}/products/search\n      - DELETE /partner/v1/nations/{nation}/products/{productId}\n'),
    'a gateway API missing from the inventory': ('  - id: partner-products\n', '  - id: partner-products-v1\n'),
    'an owner outside the tagging framework': ('    owner: Mission Team 2\n    info_types: [4]', '    owner: The partner cell\n    info_types: [4]'),
    "an owner other than the record's": ('    owner: ML\n    info_types: [2]', '    owner: Data\n    info_types: [2]'),
    'an information type that is not a CCSD row': ('    info_types: [5]\n', '    info_types: [42]\n'),
    'an authentication method outside the list': ('    authentication: mesh-mtls\n', '    authentication: api-key\n'),
    'an unknown method with no task': ('    task: SEC-2101, confirm how Splunk SOAR authenticates to the triage endpoint\n', ''),
    'a confirmed absence with no finding': ('    authentication: unknown\n    task: SEC-2101, confirm how Splunk SOAR authenticates to the triage endpoint\n', '    authentication: none\n'),
    'no authorization stated': ("    authorization: Pomerium's route policies\n", ''),
    'unobserved with no reason': ("    unobserved_reason: It runs in the data center's management segment, outside the cloud gateways and mesh\n    routes:\n      - ANY /PasswordVault/API/*\n", '    routes:\n      - ANY /PasswordVault/API/*\n'),
    'an observer the program does not run': ('    observed_by: [mesh]\n    routes:\n      - ANY /api/v1/*', '    observed_by: [netflow]\n    routes:\n      - ANY /api/v1/*'),
    'a malformed route': ('      - ANY /services/*\n', '      - services\n'),
    'an ID used twice': ('  - id: splunk-rest\n', '  - id: panorama-api\n'),
}


def run(text):
    tmp = tempfile.mkdtemp()
    try:
        p = os.path.join(tmp, 'apis.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_apis.py'), p], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


r = run(REG)
if r.returncode:
    sys.exit(f'the sound inventory failed the check:\n{r.stdout}')
failed = []
for name, (old, new) in CASES.items():
    assert REG.count(old) == 1, f'{name}: the case no longer matches the inventory'
    r = run(REG.replace(old, new))
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inventories passed the check')
print(f'{len(CASES)} broken inventories rejected')
