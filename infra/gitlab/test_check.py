"""Prove check.py rejects broken sensitive paths or branch protection.

Each case writes an edited copy of CODEOWNERS or protected-branches.yaml and expects the
check to fail.
Run from the repository root: python infra/gitlab/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CO = open(os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
PB = open(os.path.join(HERE, 'protected-branches.yaml'), encoding='utf-8').read()
CASES = {
    'the Security Team section made optional': ('co', '[Security Team review][1]', '^[Security Team review][1]'),
    'a path only the Platform Team owns': ('co', '[Security Team review][1] @kestrel/security-reviewers\n# Pipeline definitions and templates\n/.gitlab-ci.yml\n',
                                           '[Security Team review][1] @kestrel/security-reviewers\n# Pipeline definitions and templates\n'),
    'admission policy left off the list': ('co', '/infra/kubernetes/\n', ''),
    'a dependency manifest left off the list': ('co', 'Cargo.lock\n', ''),
    'AI agent instructions left off the list': ('co', 'AGENTS.md\n', ''),
    'the list no longer covering itself': ('co', '/.gitlab/\n', ''),
    'direct pushes allowed': ('pb', 'allowed_to_push: no one', 'allowed_to_push: Maintainers'),
    'code owner approval not required': ('pb', 'code_owner_approval_required: true', 'code_owner_approval_required: false'),
    'authors approving their own change': ('pb', 'author_can_approve: false', 'author_can_approve: true'),
}
failed = []
for name, (which, old, new) in CASES.items():
    co, pb = CO, PB
    if which == 'co':
        assert old in co, f'{name}: the case no longer matches CODEOWNERS'
        co = co.replace(old, new)  # removes a path from both sections, or edits one section
    else:
        assert pb.count(old) == 1, f'{name}: the case no longer matches protected-branches.yaml'
        pb = pb.replace(old, new)
    paths = []
    for text in (co, pb):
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
