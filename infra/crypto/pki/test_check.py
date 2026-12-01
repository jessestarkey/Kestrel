"""Prove check.py rejects certificate settings that break a KMP rule.

Run from the repository root: python infra/crypto/pki/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'certificate-profiles.yaml'), encoding='utf-8').read()
CASES = {
    'RSA 2048 profile': ('size: 3072 }\n    validity_days: 90', 'size: 2048 }\n    validity_days: 90'),
    'wildcards allowed': ('wildcards: false\n    renewal: cert-manager', 'wildcards: true\n    renewal: cert-manager'),
    'online root': ('    kind: root\n    online: false', '    kind: root\n    online: true'),
    'slow revocation': ('revocation_publish_minutes: 60\n    crl_url: http://pki.kestrel.mil/crl/kestrel-issuing-ca-1.crl', 'revocation_publish_minutes: 240\n    crl_url: http://pki.kestrel.mil/crl/kestrel-issuing-ca-1.crl'),
    'long break-glass revocation list': ('crl_validity_days: 7', 'crl_validity_days: 30'),
    'code signing used for authentication': ('eku: [code_signing]', 'eku: [code_signing, client_auth]'),
    'root issues an end-entity certificate': ('    issuer: kestrel-issuing-ca-1\n    template: { name: KESTRELCodeSigning', '    issuer: kestrel-root-ca\n    template: { name: KESTRELCodeSigning'),
    'P-256 mesh key': ('key: { algorithm: EC, curve: P-384 }\n    validity_days: 1', 'key: { algorithm: EC, curve: P-256 }\n    validity_days: 1'),
    'unbounded external anchor': ('trusted_for: [partner API mutual TLS]', 'trusted_for: []'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    shutil.copy(os.path.join(HERE, 'check.py'), tmp)
    for name, case in CASES.items():
        old, new = case
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches certificate-profiles.yaml'
        open(os.path.join(tmp, 'certificate-profiles.yaml'), 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(tmp, 'check.py')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
