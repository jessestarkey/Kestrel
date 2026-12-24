"""Prove check_credentials.py rejects each way a pipeline could hold a stored credential.

Each case copies the templates, the credential register, and the identity registers to a
temporary tree, makes one edit, and expects the check to fail.
Run from the repository root: python infra/pipeline/test_check_credentials.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
T = 'infra/pipeline/templates/'
CASES = {
    'a token from a CI/CD variable': (T + 'sbom.gitlab-ci.yml', '    - jq -e \'.token\' upload.json > /dev/null',
                                      '    - jq -e \'.token\' upload.json > /dev/null\n    - curl -H "PRIVATE-TOKEN: $DEPLOY_TOKEN" "$CI_API_V4_URL/projects"'),
    'an ID token for another audience': (T + 'dependency-review.gitlab-ci.yml', '      aud: https://artifactory.kestrel.mil', '      aud: https://gitlab.kestrel.mil'),
    'the guard token back in a CI/CD variable': (T + 'pipeline-integrity.gitlab-ci.yml',
                                                 '    - export PIPELINE_GUARD_TOKEN="$(python3.12 /tmp/guard/scripts/vault_secret.py kv-kestrel-plat-prod gitlab-guard-token)"\n', ''),
    'a vault read of another secret': (T + 'inventory-registration.gitlab-ci.yml', 'kv-kestrel-plat-prod jira-assets-release', 'kv-kestrel-plat-prod dtrack-jira-token'),
    'a literal token in template variables': (T + 'governance-scans.gitlab-ci.yml', '  rules:\n    - if: $CI_PIPELINE_SOURCE == "schedule" && $GOVERNANCE_REPORT != "monthly"',
                                              '  variables:\n    API_HELPER: glpat-0123456789abcdefghij\n  rules:\n    - if: $CI_PIPELINE_SOURCE == "schedule" && $GOVERNANCE_REPORT != "monthly"'),
    'an exchanged token from nowhere': (T + 'sbom.gitlab-ci.yml', '--data-urlencode "subject_token=$DTRACK_ID_TOKEN"\n      --data-urlencode "workload_identity_provider=kestrel-gitlab"\n      --data-urlencode "service_account=candidate-enrichment"',
                                        '--data-urlencode "subject_token=$OTHER"\n      --data-urlencode "workload_identity_provider=kestrel-gitlab"\n      --data-urlencode "service_account=candidate-enrichment"'),
    'a runner without the guard token': ('infra/identity/workloads.yaml',
                                         '      - { spoke: plat-devtest, kind: key, name: devtest-signing, role: Key Vault Crypto User }\n      - { spoke: plat-prod, kind: secret, name: gitlab-guard-token, role: Key Vault Secrets User }\n      - { spoke: plat-prod, kind: secret, name: contrast-stage-token, role: Key Vault Secrets User }\n    azure_roles: [{ spoke: mt1-devtest',
                                         '      - { spoke: plat-devtest, kind: key, name: devtest-signing, role: Key Vault Crypto User }\n      - { spoke: plat-prod, kind: secret, name: contrast-stage-token, role: Key Vault Secrets User }\n    azure_roles: [{ spoke: mt1-devtest'),
    'a team runner reading the governance token': ('infra/identity/workloads.yaml',
                                                   '      - { spoke: plat-prod, kind: secret, name: gitlab-guard-token, role: Key Vault Secrets User }\n    azure_roles: [{ spoke: ml-devtest',
                                                   '      - { spoke: plat-prod, kind: secret, name: gitlab-guard-token, role: Key Vault Secrets User }\n      - { spoke: plat-prod, kind: secret, name: gitlab-governance-token, role: Key Vault Secrets User }\n    azure_roles: [{ spoke: ml-devtest'),
    'a masked CI/CD variable': ('infra/pipeline/credentials.yaml', '    level: instance\n    type: file\n', '    level: instance\n    type: file\n    masked: true\n'),
    'a credential allowed as a CI/CD variable': ('infra/pipeline/credentials.yaml', '  - key: KESTREL_ROOT_CA', '  - key: KESTREL_DEPLOY_TOKEN'),
    'a registered credential no template uses': ('infra/pipeline/credentials.yaml', 'credentials:\n',
                                                 'credentials:\n  - name: OLD_SIGNING_PASSWORD\n    mechanism: vault-secret\n    vault: kv-kestrel-plat-prod\n    secret: old-signing\n    runners: [platform]\n    used_for: Nothing now\n'),
}
COPY = ['infra/pipeline/templates', 'infra/pipeline/scripts', 'infra/pipeline/credentials.yaml', 'infra/identity/secrets.yaml', 'infra/identity/workloads.yaml']


def tree():
    tmp = tempfile.mkdtemp()
    for c in COPY:
        src, dst = os.path.join(ROOT, c), os.path.join(tmp, c)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)
    return tmp


def check(tmp):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check_credentials.py'), tmp], capture_output=True, text=True)


failed = []
tmp = tree()
r = check(tmp)
shutil.rmtree(tmp)
if r.returncode:
    sys.exit(f'the unedited copy fails the check:\n{r.stdout}')
for name, (path, old, new) in CASES.items():
    tmp = tree()
    p = os.path.join(tmp, path)
    text = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    # A case edits every place the text appears, since a template may read one secret in two jobs.
    assert text.count(old) >= 1, f'{name}: the case no longer matches {path}'
    open(p, 'w', encoding='utf-8').write(text.replace(old, new))
    r = check(tmp)
    shutil.rmtree(tmp)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
