"""Prove the estate scan flags each use outside the baseline, and the findings check rejects
each broken register. DA-3.1.3.

The first part runs noncompliance.violations() on observations inside and outside KMP
Section 1. The second copies the files check_noncompliance.py reads into a temporary
tree, edits one, and expects the check to fail naming the rule it broke.
Run from the repository root: python infra/crypto/test_noncompliance.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import noncompliance as N  # noqa: E402

b, mods = N.baseline(), N.module_ids()
failed = []

GOOD = [
    {'kind': 'tls', 'target': 'a', 'version': 'TLS 1.3', 'suite': 'TLS_AES_256_GCM_SHA384', 'group': 'P-384'},
    {'kind': 'tls', 'target': 'a', 'version': 'TLS 1.2', 'suite': 'TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384', 'group': 'P-384'},
    {'kind': 'ssh', 'target': 'a', 'kex': 'ecdh-sha2-nistp384', 'cipher': 'aes256-gcm@openssh.com', 'mac': 'hmac-sha2-512'},
    {'kind': 'certificate', 'target': 'a', 'key': 'RSA-3072', 'hash': 'SHA-384'},
    {'kind': 'certificate', 'target': 'a', 'key': 'EC-P-384', 'hash': 'SHA512'},
    {'kind': 'key', 'target': 'a', 'key': 'AES-256'},
    {'kind': 'module', 'target': 'a', 'module': 'nshield-5'},
]
for o in GOOD:
    if N.violations(o, b, mods):
        failed.append(f'an approved use was flagged: {o}')

BAD = {
    'TLS 1.1': ({'kind': 'tls', 'target': 'a', 'version': 'TLS 1.1'}, 'tls-version'),
    'an AES-128 suite under TLS 1.3': ({'kind': 'tls', 'target': 'a', 'version': 'TLS 1.3', 'suite': 'TLS_AES_128_GCM_SHA256'}, 'tls-suite'),
    'a CBC suite under TLS 1.2': ({'kind': 'tls', 'target': 'a', 'version': 'TLS 1.2', 'suite': 'TLS_ECDHE_RSA_WITH_AES_256_CBC_SHA384'}, 'tls-suite'),
    'a P-256 key exchange': ({'kind': 'tls', 'target': 'a', 'version': 'TLS 1.3', 'group': 'P-256'}, 'tls-group'),
    'curve25519 for SSH': ({'kind': 'ssh', 'target': 'a', 'kex': 'curve25519-sha256'}, 'ssh-kex'),
    'AES-128 for SSH': ({'kind': 'ssh', 'target': 'a', 'cipher': 'aes128-ctr'}, 'ssh-cipher'),
    'a SHA-1 MAC': ({'kind': 'ssh', 'target': 'a', 'mac': 'hmac-sha1'}, 'ssh-mac'),
    'an RSA-2048 certificate': ({'kind': 'certificate', 'target': 'a', 'key': 'RSA-2048'}, 'cert-key'),
    'a SHA-256 signature': ({'kind': 'certificate', 'target': 'a', 'key': 'RSA-4096', 'hash': 'SHA-256'}, 'cert-hash'),
    'a P-256 key in a vault': ({'kind': 'key', 'target': 'a', 'key': 'EC-P-256'}, 'key-strength'),
    'an OAEP wrap with SHA-1': ({'kind': 'key', 'target': 'a', 'key': 'RSA-3072', 'hash': 'SHA-1'}, 'key-hash'),
    'an unlisted module': ({'kind': 'module', 'target': 'a', 'module': 'unidentified'}, 'module-unlisted'),
}
for name, (o, rule) in BAD.items():
    if rule not in [r for _, r, _ in N.violations(o, b, mods)]:
        failed.append(f'{name}: expected rule {rule}, got {N.violations(o, b, mods)}')

CHECK = os.path.join(HERE, 'check_noncompliance.py')
FILES = ['infra/crypto/noncompliance.yaml', 'infra/crypto/inventory.yaml', 'tools/github/wiki/Key-Management-Plan.md', 'tools/clock.json', 'tools/poam/poam.yaml']
REG = 'infra/crypto/noncompliance.yaml'
CASES = {
    'a rule the scan does not raise': (REG, 'rule: tls-group', 'rule: tls-weak', 'a known rule'),
    'an entry the inventory lacks': (REG, 'inventory: splunk-forwarding', 'inventory: splunk', 'an inventory entry'),
    'a remediation later than its severity allows': (REG, '    due: 2028-12-08\n    poam: POAM-2028-003\n    action: Record whether Splunk', '    due: 2028-12-08\n    action: Record whether Splunk', 'later than its Moderate severity allows'),
    'a POA&M item that does not exist': (REG, '    poam: POAM-2028-003\n    action: Record whether Splunk', '    poam: POAM-2028-099\n    action: Record whether Splunk', 'later than its Moderate severity allows'),
    'a remediation with no owner': (REG, '    owner: Security\n', '', 'names its owner'),
    'a mitigation the inventory lacks': (REG, 'mitigation: M12', 'mitigation: M99', 'does not hold'),
    'a mitigation for another entry': (REG, 'mitigation: M10', 'mitigation: M11', 'not advisory-feeds'),
    'no disposition': (REG, '    disposition: mitigation\n    mitigation: M1', '    disposition: accepted\n    mitigation: M1', 'must be remediate or mitigation'),
    # Every module finding is closed, so the case puts an unidentified module back in the inventory.
    'an unidentified module with no finding': ('infra/crypto/inventory.yaml', '    module: [nshield-5, boringcrypto]\n    owner: Platform', '    module: [nshield-5, unidentified]\n    owner: Platform', 'with no open finding'),
    'a closed finding with no record': (REG, '  - id: CF-2028-009\n', '  - id: CF-2028-009\n    status: closed\n', 'says when and how'),
    # Every remediation is closed, so the case reopens CF-2028-006 past its due date.
    'an overdue remediation': (REG, '    disposition: remediate\n    status: closed\n    closed: 2029-02-26\n    how: The contract engineers moved cert-manager', '    disposition: remediate\n    how: The contract engineers moved cert-manager', 'is still open'),
    'a KMP that does not name the register': ('tools/github/wiki/Key-Management-Plan.md', '[`infra/crypto/noncompliance.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/crypto/noncompliance.yaml)', 'the register', 'KMP Section 1'),
}


def run(edit=None):
    tmp = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.join(tmp, os.path.dirname(f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(tmp, f))
        if edit:
            path, old, new = edit
            p = os.path.join(tmp, path)
            t = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
            if path == 'tools/clock.json':
                import re
                t = re.sub(r'"as_of": "[0-9-]+"', '"as_of": "2028-06-30"', t)
            assert old in t, f'{path}: the case text was not found'
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
        return subprocess.run([sys.executable, CHECK, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)


ok = run()
if ok.returncode != 0:
    failed.append('the committed register fails: ' + ok.stdout + ok.stderr)
for name, (path, old, new, expect) in CASES.items():
    r = run((path, old, new))
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure naming "{expect}", got {r.returncode}: {r.stdout.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The estate scan flags {len(BAD)} kinds of non-compliant use and passes {len(GOOD)} approved ones, '
      f'and the findings check rejects all {len(CASES)} broken registers')
