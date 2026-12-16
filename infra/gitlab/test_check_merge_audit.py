"""Prove check_merge_audit.py rejects broken merge separation rules or a bypassable job.

Each case writes an edited copy of merge-separation.yaml or the merge-separation template,
and expects the check to fail.
Run from the repository root: python infra/gitlab/test_check_merge_audit.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = open(os.path.join(HERE, 'merge-separation.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
TPL = open(os.path.join(HERE, '..', 'pipeline', 'templates', 'merge-separation.gitlab-ci.yml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a team with no approver group': ('cfg', '    fleet: KESTREL-FLT-Developers\n', ''),
    'an approver group outside the catalog': ('cfg', '    mt2: KESTREL-MT2-Developers', '    mt2: Everyone'),
    'no approval needed': ('cfg', 'min_approvals: 1', 'min_approvals: 0'),
    'people matched by display name': ('cfg', 'person_attribute: employeeId', 'person_attribute: displayName'),
    'the commercial Graph endpoint': ('cfg', 'graph: https://dod-graph.microsoft.us', 'graph: https://graph.microsoft.com'),
    'the check on a team runner': ('tpl', '  tags: [release]', '  tags: [mt1]'),
    'the check allowed to fail': ('tpl', '  allow_failure: false', '  allow_failure: true'),
    'the token from a CI/CD variable': ('tpl', '    - export PIPELINE_GUARD_TOKEN="$(python3.12 infra/pipeline/scripts/vault_secret.py kv-kestrel-plat-prod gitlab-guard-token)"\n', ''),
    'the result discarded': ('tpl', '    paths: [merge-separation.json]', '    paths: []'),
}
failed = []
for name, (which, old, new) in CASES.items():
    texts = {'cfg': CFG, 'tpl': TPL}
    assert texts[which].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[which] = texts[which].replace(old, new)
    paths = []
    for text in (texts['cfg'], texts['tpl']):
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
            f.write(text)
        paths.append(f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_merge_audit.py'), *paths], capture_output=True, text=True)
    for x in paths:
        os.unlink(x)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
