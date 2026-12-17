"""Prove check.py rejects broken sensitive paths or branch protection.

Each case writes an edited copy of CODEOWNERS, protected-branches.yaml, the security
policy, or the pipeline integrity template, and expects the check to fail.
Run from the repository root: python infra/gitlab/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CO = open(os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
PB = open(os.path.join(HERE, 'protected-branches.yaml'), encoding='utf-8').read()
POL = open(os.path.join(HERE, 'security-policies', 'policy.yml'), encoding='utf-8').read()
TPL = open(os.path.join(os.path.dirname(HERE), 'pipeline', 'templates', 'pipeline-integrity.gitlab-ci.yml'), encoding='utf-8').read()
CASES = {
    'the Security Team section made optional': ('co', '[Security Team review][1]', '^[Security Team review][1]'),
    'a path only the Platform Team owns': ('co', '[Security Team review][1] @kestrel/security-reviewers\n# Pipeline definitions and templates\n/.gitlab-ci.yml\n',
                                           '[Security Team review][1] @kestrel/security-reviewers\n# Pipeline definitions and templates\n'),
    'admission policy left off the list': ('co', '/infra/kubernetes/\n', ''),
    'a dependency manifest left off the list': ('co', 'Cargo.lock\n', ''),
    'AI agent instructions left off the list': ('co', 'AGENTS.md\n', ''),
    'the list no longer covering itself': ('co', '/.gitlab/\n', ''),
    'the intake request type left off the list': ('co', '/infra/jira/\n', ''),
    'direct pushes allowed': ('pb', 'allowed_to_push: no one', 'allowed_to_push: Maintainers'),
    'code owner approval not required': ('pb', 'code_owner_approval_required: true', 'code_owner_approval_required: false'),
    'authors approving their own change': ('pb', 'author_can_approve: false', 'author_can_approve: true'),
    'template release tags unprotected': ('pb', 'templates_release_tags:', 'unused_tags:'),
    'the guard policy disabled': ('pol', 'enabled: true\n    pipeline_config_strategy: inject_policy', 'enabled: false\n    pipeline_config_strategy: inject_policy'),
    'the guard replacing project pipelines': ('pol', 'pipeline_config_strategy: inject_policy', 'pipeline_config_strategy: override_project_ci'),
    'the guard skipped by [skip ci]': ('pol', 'skip_ci:\n      allowed: false', 'skip_ci:\n      allowed: true'),
    'the guard template at a branch': ('pol', '          ref: v1.0.0', '          ref: main'),
    'the guard in an ordinary stage': ('tpl', 'stage: .pipeline-policy-pre', 'stage: test'),
    'the guard script from another release': ('tpl', 'GUARD_REF: v1.0.0', 'GUARD_REF: v0.9.0'),
    'the guard in an unapproved image': ('tpl', 'build-base:2028.01.1', 'build-base:2027.11.5'),
    'the signing key from the templates project': ('pol', '        - project: kestrel/security-policies', '        - project: platform/pipeline-templates'),
    'the guard run from an unverified clone': ('tpl', '    - cosign verify-blob --key /tmp/template-signing.pub --bundle /tmp/templates.sha384.sigstore.json --insecure-ignore-tlog /tmp/templates.sha384\n', ''),
    'the clone never checked against the manifest': ('tpl', '    - (cd /tmp/guard && sha384sum --check --strict --quiet /tmp/templates.sha384)\n', ''),
    'a published manifest that can be replaced': ('pb', 'generic_duplicates_allowed: false', 'generic_duplicates_allowed: true'),
}
failed = []
for name, (which, old, new) in CASES.items():
    texts = {'co': CO, 'pb': PB, 'pol': POL, 'tpl': TPL}
    if which == 'co':
        assert old in CO, f'{name}: the case no longer matches CODEOWNERS'
    else:
        assert texts[which].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[which] = texts[which].replace(old, new)  # in CODEOWNERS, removes a path from both sections
    paths = []
    for text in texts.values():
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
            f.write(text)
        paths.append(f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), *paths], capture_output=True, text=True)
    for x in paths:
        os.unlink(x)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
