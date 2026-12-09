"""Test the Dependency-Track and due-date checks against broken copies of the repository.

Run from the repository root: python infra/kubernetes/dependency-track/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DT = 'infra/kubernetes/dependency-track/'
FILES = [DT + f for f in ('values.yaml', 'settings.yaml', 'namespace.yaml', 'jira-template.peb')] + [
    'infra/network/rulebase.yaml', 'infra/artifactory/repositories.yaml', 'infra/identity/workloads.yaml',
    'infra/crypto/keys/cmk-register.yaml', 'infra/landing-zone/spokes/plat-prod.tfvars',
    'infra/landing-zone/databases/kestrel.auto.tfvars', 'infra/pipeline/templates/sbom.gitlab-ci.yml',
    'infra/pipeline/scripts/vpmp_clock.py', 'infra/jira/vpmp-due-dates.yaml',
    'tools/github/wiki/Vulnerability-and-Patch-Management-Plan.md']
CHECKS = [os.path.join(HERE, 'check.py'), os.path.join(ROOT, 'infra', 'jira', 'check_due_dates.py')]
V, S, N = DT + 'values.yaml', DT + 'settings.yaml', DT + 'namespace.yaml'
CASES = {
    'an image pulled straight from ghcr.io': (V, 'registry: artifactory.kestrel.mil/ghcr', 'registry: ghcr.io'),
    'an image by tag': (V, 'tag: "sha256:fd15b6cdc38692518a703eab0ed2867fa34e1276034cbe00773c61a9975cf719"', 'tag: "5.2.2"'),
    'an extra outbound host': (V, 'storage.googleapis.com,servicedesk', 'storage.googleapis.com,example.com,servicedesk'),
    'a feed the firewall does not allow': ('infra/network/rulebase.yaml', 'urls: [nvd.nist.gov, api.github.com, storage.googleapis.com]', 'urls: [nvd.nist.gov, api.github.com]'),
    'a feed reached by any pod name': (N, '        - matchName: storage.googleapis.com\n', '        - matchName: storage.googleapis.com\n        - matchName: pypi.org\n'),
    'weekly analysis': (V, 'value: "86400000"', 'value: "604800000"'),
    'telemetry left on': (V, 'name: DT_TELEMETRY_SUBMISSION_DEFAULT_ENABLED\n      value: "false"', 'name: DT_TELEMETRY_SUBMISSION_DEFAULT_ENABLED\n      value: "true"'),
    'a database connection that trusts any certificate': (V, 'sslmode=verify-full', 'sslmode=require'),
    'a server without pg_trgm': ('infra/landing-zone/databases/kestrel.auto.tfvars', 'extensions = ["PG_TRGM"]', 'extensions = []'),
    'PostgreSQL 13': ('infra/landing-zone/databases/kestrel.auto.tfvars', 'version    = "17"', 'version    = "13"'),
    'a database password in the values': (V, '  existingSecret:\n    name: dtrack-db', '  password: "Notional-Pass1"\n  existingSecret:\n    name: dtrack-db'),
    'a vault secret read without a grant': ('infra/identity/workloads.yaml', '      - { spoke: plat-prod, kind: secret, name: dtrack-kek, role: Key Vault Secrets User }\n', ''),
    'GitHub reached with a personal token': (S, 'auth: github-app', 'auth: personal-token'),
    'OSV turned off': (S, 'osv: { enabled: true', 'osv: { enabled: false'),
    'sign-in from any branch': (S, 'condition: \'claims.ref_type == "tag" && claims.ref_protected == "true"\'', 'condition: \'claims.ref_type == "tag"\''),
    'a pipeline token for another audience': ('infra/pipeline/templates/sbom.gitlab-ci.yml', '      aud: https://dtrack.plat-prod.az.kestrel.mil', '      aud: https://example.com'),
    'a release without its clock tag': ('infra/pipeline/templates/sbom.gitlab-ci.yml', 'projectTags=$CLOCK,fielded', 'projectTags=fielded'),
    'tickets with the default template': (S, 'template: jira-template.peb', 'template: default'),
    'a critical deadline longer than the VPMP': ('infra/jira/vpmp-due-dates.yaml', 'critical: { standard: 15, faster: 7 }', 'critical: { standard: 30, faster: 7 }'),
    'unrated findings on the longest clock': ('infra/jira/vpmp-due-dates.yaml', 'unrated: critical', 'unrated: low'),
    'a template without severity labels': (DT + 'jira-template.peb', '"vpmp-{{ subject.vulnerability.severity | lower }}"', '"vulnerability"'),
}


def run(root):
    return any(subprocess.run([sys.executable, c, root], capture_output=True, text=True).returncode for c in CHECKS)


if run(ROOT):
    sys.exit('the repository itself fails a check')
failed = []
for name, (f, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for x in FILES:
            os.makedirs(os.path.dirname(os.path.join(tmp, x)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, x), os.path.join(tmp, x))
        text = open(os.path.join(tmp, f), encoding='utf-8').read()
        assert old in text, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text.replace(old, new, 1))
        rejected = run(tmp)
    finally:
        shutil.rmtree(tmp)
    failed += [] if rejected else [name]
    print(f"{'rejected' if rejected else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed')
print(f'{len(CASES)} broken settings rejected')
