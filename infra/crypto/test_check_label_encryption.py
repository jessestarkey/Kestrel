"""Prove infra/crypto/check_label_encryption.py rejects a broken label-to-encryption
mapping or DMP Section 5. DA-2.1.1 to DA-2.1.3.

Each case edits a copy of one file, written outside the repository, and runs the check.
Run from the repository root: python infra/crypto/test_check_label_encryption.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'map': os.path.join(HERE, 'label-encryption.yaml'),
       'dmp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')}
CASES = {
    'a row in no tier': ('map', '    rows: [6, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18]\n', '    rows: [8, 9, 10, 11, 12, 14, 15, 16, 17, 18]\n'),
    'row 13 in a store tier': ('map', '    rows: [6, 8, 9, 10, 11, 12, 14,', '    rows: [6, 8, 9, 10, 11, 12, 13, 14,'),
    'an algorithm the KMP does not allow': ('map', '    algorithm: AES-256\n    granularity: object\n', '    algorithm: AES-128\n    granularity: object\n'),
    'a zone with no key': ('map', '  - id: zone-mt2\n    bucket: kestrel-mt2-data-lake\n', '  - id: zone-mt2\n    bucket: kestrel-mt2-archive\n'),
    'a vendor the label set lacks': ('map', '    selects: { kestrel-vendor: Payload Vendor B }', '    selects: { kestrel-vendor: Payload Vendor C }'),
    'two keys selected by the same labels': ('map', '    selects: { kestrel-owner: Mission Team 2 }', '    selects: { kestrel-owner: Mission Team 1 }'),
    'a holder the baselines lack': ('map', '    holders: [mt2-workloads, report-readers]', '    holders: [mt2-workloads, partner-readers]'),
    'a prefix no grant uses': ('map', '    prefix: mission-team-2/\n', '    prefix: team-two/\n'),
    'keys from outside the security world': ('map', '  generated_in: nshield\n', '  generated_in: key-vault\n'),
    'keys that rotate too slowly': ('map', '  rotation_days: 365\n', '  rotation_days: 730\n'),
    'a scanner that reads bodies': ('map', '  reads: [s3:ListBucket, s3:HeadObject]', '  reads: [s3:ListBucket, s3:HeadObject, s3:GetObject]'),
    'a scanner with write access': ('map', '  identity: catalog-scan\n', '  identity: data-team\n'),
    'a scan output no source reads': ('map', '  output: /var/log/kestrel/encryption-scan.json', '  output: /var/log/kestrel/scan.json'),
    'a DMP table missing a tier': ('dmp', '| Every other store | Volume or service | AES-256 |', '| Every remaining store | Volume or service | AES-256 |'),
}

orig = {k: open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n') for k, p in SRC.items()}
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_label_encryption.py')], capture_output=True, text=True)
assert r.returncode == 0, f'the real files must pass:\n{r.stdout}{r.stderr}'
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        assert orig[which].count(old) == 1, f'{name}: the case no longer matches {os.path.basename(SRC[which])}'
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in SRC.items()}
        for k in SRC:
            open(paths[k], 'w', encoding='utf-8', newline='\n').write(orig[k].replace(old, new) if k == which else orig[k])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_label_encryption.py'), paths['map'], paths['dmp']],
                           capture_output=True, text=True)
        assert r.returncode != 0, f'{name}: the check passed a broken copy'
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f'{len(CASES)} broken copies rejected')
