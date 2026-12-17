"""Prove check_estate.py passes the certificate inventory and rejects each broken copy.
DA-3.9.2.

Each case copies the files the check reads into a temporary tree, edits one, and expects
the check to fail naming the rule it broke.
Run from the repository root: python infra/crypto/pki/test_check_estate.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHECK = os.path.join(HERE, 'check_estate.py')
FILES = ['infra/crypto/pki/inventory.yaml', 'infra/crypto/pki/monitoring.yaml', 'infra/crypto/pki/certificate-profiles.yaml',
         'infra/inventory/tagging.yaml', 'tools/github/wiki/Key-Management-Plan.md']
EST = 'infra/crypto/pki/inventory.yaml'
CASES = {
    'an optional owner': (EST, '  - field: Owner\n    meaning: The team accountable for the certificate, which gets its expiry alert\n    values: the owner-team values in infra/inventory/tagging.yaml\n    required: true',
                          '  - field: Owner\n    meaning: The team accountable for the certificate, which gets its expiry alert\n    values: the owner-team values in infra/inventory/tagging.yaml\n    required: false', 'Owner must be a required field'),
    'no binding location': (EST, '  - field: BindingLocation', '  - field: Location', 'BindingLocation must be a required field'),
    'alerts routed on a field the inventory lacks': ('infra/crypto/pki/monitoring.yaml', 'owner_metadata: Owner', 'owner_metadata: Team', 'which the inventory does not carry'),
    'expiry not read from the certificate': (EST, 'from_certificate: [Issuer, NotAfter,', 'from_certificate: [Issuer,', 'Issuer and NotAfter'),
    'free-text owners': (EST, 'values: the owner-team values in infra/inventory/tagging.yaml', 'values: free text', 'owner-team values'),
    'the unmanaged count hidden at the end': (EST, '    - id: unmanaged\n', '    - id: unmanaged-certs\n', 'the unmanaged panel leads'),
    'no expiration view': (EST, '  upcoming expirations: expiring\n', '', 'upcoming expirations view'),
    'a view with no panel': (EST, '  coverage: coverage\n', '  coverage: estate-coverage\n', 'does not exist'),
    'a panel with no collection': (EST, '      collection: KESTREL missing metadata\n', '', 'names its collection'),
    'a non-compliant view apart from the watch': (EST, '      collection: KESTREL outside the baseline', '      collection: KESTREL weak certificates', 'the third watch alerts on'),
    'coverage by site alone': (EST, '      by: [profile, site]', '      by: [site]', 'by profile'),
    'a dashboard nobody reviews': (EST, '  reviewed: Weekly', '  cadence: Weekly', 'who reviews it'),
    'a KMP that does not name the file': ('tools/github/wiki/Key-Management-Plan.md', 'infra/crypto/pki/inventory.yaml', 'infra/crypto/pki/estate.yaml', 'KMP Section 4'),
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
            assert old in t, f'{path}: the case text was not found'
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
        return subprocess.run([sys.executable, CHECK, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)


ok = run()
assert ok.returncode == 0, ok.stdout + ok.stderr
failed = []
for name, (path, old, new, expect) in CASES.items():
    r = run((path, old, new))
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure naming "{expect}", got {r.returncode}: {r.stdout.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The certificate estate check passes the inventory and rejects all {len(CASES)} broken copies')
