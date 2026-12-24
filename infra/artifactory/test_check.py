"""Prove check.py rejects broken package sources.

Each case writes an edited copy of repositories.yaml and expects the check to fail.
Run from the repository root: python infra/artifactory/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'repositories.yaml'), encoding='utf-8').read()
CASES = {
    'a remote that does not exclude reserved names': ('    excludes: "@kestrel/**"\n', ''),
    'a package type with no virtual repository': ('    virtual: maven\n', ''),
    'an approved language with no ecosystem': ('    languages: [Rust]\n', '    languages: []\n'),
    'an upstream the firewall does not allow': ('    upstream: https://registry.npmjs.org\n    hosts: [registry.npmjs.org]\n',
                                                '    upstream: https://registry.yarnpkg.com\n    hosts: [registry.yarnpkg.com]\n'),
    'a firewall host no repository uses': ('    hosts: [index.crates.io, static.crates.io]\n', '    hosts: [index.crates.io]\n'),
    'two repositories sharing a key': ('    remote: cargo-upstream\n', '    remote: cargo-kestrel\n'),
    'an image path that does not match its upstream': ('      paths: [ironbank/]\n', '      paths: [redhat/]\n'),
    'a manifest image from a namespace the remote does not serve': ('clamav/, aquasec/, contrast/]', 'clamav/, contrast/]'),
    'an upstream over plain HTTP': ('    upstream: https://proxy.golang.org\n', '    upstream: http://proxy.golang.org\n'),
    'a quarantine window shorter than the release-age criterion': ('  days: 14\n', '  days: 7\n'),
    'a quarantine window that only reports': ('  action: block\n', '  action: dry run\n'),
    'waivers anyone may approve': ('decision_owner: Security Team', 'decision_owner: Developers'),
    'waivers that last a year': ('max_days: 30 }', 'max_days: 365 }'),
    'no rollback target kept': ('  rollback_depth: 1\n', '  rollback_depth: 0\n'),
    'a retention window the ASP does not state': ('candidate: 90,', 'candidate: 60,'),
    'an image repository the runners need, missing': ('    gitlab:\n      upstream: https://registry.gitlab.com\n      hosts: [registry.gitlab.com]\n      paths: [gitlab-org/, security-products/]\n      purpose: GitLab\'s runner helper, and its security scanner images under security-products\n', ''),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches repositories.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
