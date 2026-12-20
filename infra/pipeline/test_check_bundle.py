"""Prove check_bundle.py rejects a bundle integrity template that could be got around.

Each case writes an edited copy of bundle-integrity.gitlab-ci.yml and expects the check
to fail.
Run from the repository root: python infra/pipeline/test_check_bundle.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = open(os.path.join(HERE, 'templates', 'bundle-integrity.gitlab-ci.yml'), encoding='utf-8').read().replace('\r\n', '\n')
SIGN = '    - cosign sign-blob --key "$RELEASE_SIGNING_KEY" --tlog-upload=false --bundle release-manifest.sigstore.json release-manifest.json\n'
VERIFY = '    - cosign verify-blob --key "$RELEASE_SIGNING_PUBLIC_KEY" --insecure-ignore-tlog --bundle release-manifest.sigstore.json release-manifest.json\n'
CASES = {
    'assembled on a team runner': ('  tags: [release]\n  rules:\n    - if: $CI_COMMIT_TAG\n  variables:', '  tags: [mt1]\n  rules:\n    - if: $CI_COMMIT_TAG\n  variables:'),
    'the manifest left unsigned': (SIGN, ''),
    'signed with the dev/test key': ('--key "$RELEASE_SIGNING_KEY"', '--key "$DEVTEST_SIGNING_KEY"'),
    'the signature not checked': (VERIFY, ''),
    'checked against a key outside the repository': ('RELEASE_SIGNING_PUBLIC_KEY: infra/crypto/signing/release-signing.pub', 'RELEASE_SIGNING_PUBLIC_KEY: /tmp/release.pub'),
    'members checked before the signature': (VERIFY + '    - python3.12 infra/pipeline/scripts/bundle_manifest.py verify release-manifest.json "$BUNDLE_DIR" --tag "$CI_COMMIT_TAG"\n',
                                             '    - python3.12 infra/pipeline/scripts/bundle_manifest.py verify release-manifest.json "$BUNDLE_DIR" --tag "$CI_COMMIT_TAG"\n' + VERIFY),
    'a verification failure allowed': ('  allow_failure: false\n  script:\n', '  allow_failure: true\n  script:\n'),
    'a failed member check passed over': ('--tag "$CI_COMMIT_TAG"\n', '--tag "$CI_COMMIT_TAG" || true\n'),
    'any tag accepted at deployment': ('verify release-manifest.json "$BUNDLE_DIR" --tag "$CI_COMMIT_TAG"', 'verify release-manifest.json "$BUNDLE_DIR" --tag "$MANIFEST_TAG"'),
}
failed = []
for name, (old, new) in CASES.items():
    assert TPL.count(old) == 1, f'{name}: the case no longer matches the template'
    with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
        f.write(TPL.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_bundle.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken templates passed the check')
print(f'{len(CASES)} broken templates rejected')
