"""Prove check_secret_detection.py rejects broken secret scanning settings or policies.

Each case writes an edited copy of settings.yaml or policy.yml and expects the check to
fail. The unedited files must pass.
Run from the repository root: python infra/gitlab/test_check_secret_detection.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'settings': os.path.join(HERE, 'secret-detection', 'settings.yaml'),
         'policy': os.path.join(HERE, 'security-policies', 'policy.yml')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
CASES = {
    'a rule with no sample': ('settings', "  kestrel-splunk-hec-token:\n    finds: 'Authorization: Splunk 5a1e0000-0000-4000-8000-00000000c0de'\n    passes: 'Authorization: Splunk <HEC token, set from Key Vault>'\n", ''),
    'a rule that misses its sample': ('settings', 'finds: \'ldap_bind_password = "NotionalSample-Bind-91"\'', 'finds: \'ldap_bind_password = "short"\''),
    'a rule that flags a harmless line': ('settings', "passes: 'jira_token: $JIRA_TOKEN'", "passes: 'jira_token: NotionalSampleAbCdEfGhIjKlMnOpQrStUvWxYz9999'"),
    'a sample that would be reported': ('settings', "finds: 'Authorization: Splunk 5a1e0000-0000-4000-8000-00000000c0de'", "finds: 'Authorization: Splunk 7b2e4c11-9a0d-4f3e-8b21-6c5d4e3f2a10'"),
    'a project excluded from push protection': ('settings', '  projects_to_exclude: []', '  projects_to_exclude: [412]'),
    'push protection off': ('settings', '  secret_push_protection_enabled: true', '  secret_push_protection_enabled: false'),
    'a skip that is not a disclosure': ('settings', '    default: disclosure', '    default: false-positive'),
    'a skip Splunk does not raise': ('settings', '  skip_detection: Secret push protection skipped', '  skip_detection: Push skipped'),
    'a weekly scan on another day than the policy': ('settings', 'schedule: "0 2 * * 0"', 'schedule: "0 2 * * 6"'),
    'a finding with no verdict': ('settings', 'file: infra/pipeline/test_check_credentials.py, verdict: false-positive,', 'file: infra/pipeline/test_check_credentials.py, verdict: pending,'),
    'a real secret never rotated': ('settings', 'file: docs/03-sadd/07-data.md, verdict: false-positive,', 'file: docs/03-sadd/07-data.md, verdict: true-positive,'),
    'removal before rotation in the procedure': ('settings', 'remediation_order: [rotate, revoke, remove]', 'remediation_order: [remove, rotate, revoke]'),
    'a sweep not rescanned clean': ('settings', '    rescan: Clean with gitleaks.toml, at the same head', '    rescan: Not yet'),
    'secret detection on the default branch only': ('policy', '      - type: pipeline\n        branch_type: all', '      - type: pipeline\n        branch_type: default'),
    'the weekly scan not historic': ('policy', '          SECRET_DETECTION_HISTORIC_SCAN: "true"', '          SECRET_DETECTION_HISTORIC_SCAN: "false"'),
    'the ruleset read from a branch': ('policy', '\n    rules:\n      - type: pipeline\n        branch_type: all\n    actions:\n      - scan: secret_detection\n        variables:\n          SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/gitlab/security-products\n          SECRET_DETECTION_RULESET_GIT_REFERENCE: gitlab-ci-token:$CI_JOB_TOKEN@gitlab.kestrel.mil/platform/pipeline-templates@v1.0.0',
                                       '\n    rules:\n      - type: pipeline\n        branch_type: all\n    actions:\n      - scan: secret_detection\n        variables:\n          SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/gitlab/security-products\n          SECRET_DETECTION_RULESET_GIT_REFERENCE: gitlab-ci-token:$CI_JOB_TOKEN@gitlab.kestrel.mil/platform/pipeline-templates@main'),
    'a dismissed secret allowed to merge': ('policy', '        scanners: [secret_detection]\n        vulnerabilities_allowed: 0\n        severity_levels: [critical, high, medium, low, info, unknown]\n        vulnerability_states: [new_needs_triage, new_dismissed]',
                                            '        scanners: [secret_detection]\n        vulnerabilities_allowed: 0\n        severity_levels: [critical, high, medium, low, info, unknown]\n        vulnerability_states: [new_needs_triage]'),
    'only high secrets held': ('policy', 'severity_levels: [critical, high, medium, low, info, unknown]', 'severity_levels: [critical, high]'),
    'a secret approved by the PMO ISSE': ('policy', '        group_approvers: [kestrel/security-team]', '        group_approvers: [kestrel/pmo-isse]'),
}


def run(paths):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check_secret_detection.py'), paths['settings'], paths['policy']],
                          capture_output=True, text=True)


base = run(FILES)
if base.returncode:
    sys.exit('the unedited files fail the check:\n' + base.stdout)
failed = []
for name, (which, old, new) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches {os.path.basename(FILES[which])}'
    paths = dict(FILES)
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG[which].replace(old, new))
    paths[which] = f.name
    r = run(paths)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
