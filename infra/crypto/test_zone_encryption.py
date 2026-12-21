"""Prove zone_encryption.py selects the key a record's labels require and refuses the
rest, and that encryption_scan.py sorts stored records correctly. DA-2.1.2 and DA-2.1.3.

Keys are made at run time, so no key text sits in the repository.
Run from the repository root: python infra/crypto/test_zone_encryption.py
"""
import base64, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zone_encryption as z  # noqa: E402
import encryption_scan as scan  # noqa: E402

A = {'kestrel-info-type': '1', 'kestrel-cui-category': 'General Intelligence', 'kestrel-dissemination': 'NOFORN',
     'kestrel-owner': 'Mission Team 1', 'kestrel-vendor': 'Payload Vendor A'}
B = {**A, 'kestrel-owner': 'Mission Team 2', 'kestrel-vendor': 'Payload Vendor B'}

# Selection.
assert z.select('kestrel-mt1-data-lake', 'raw/frame-1.nitf', A) == ('zone-mt1', [])
assert z.select('kestrel-mt2-data-lake', 'raw/frame-1.nitf', B) == ('zone-mt2', [])
assert z.select('kestrel-ml-training', 'raw/frame-1.nitf', A)[0] == 'zone-ml-training'
assert z.select('kestrel-shared-reports', 'mission-team-1/r1.docx', {**A, 'kestrel-info-type': '3'})[0] == 'reports-mt1'
refused = {
    'a Vendor B record in Vendor A\'s zone': ('kestrel-mt1-data-lake', 'raw/x', B),
    'a record with no vendor label': ('kestrel-mt1-data-lake', 'raw/x', {k: v for k, v in A.items() if k != 'kestrel-vendor'}),
    'a team 2 report under team 1\'s prefix': ('kestrel-shared-reports', 'mission-team-1/r2.docx', B),
    'a bucket the object tier does not cover': ('kestrel-provenance-ledger', 'entries/1.json', A),
}
for name, (b, k, labels) in refused.items():
    kid, reasons = z.select(b, k, labels)
    assert kid is None and reasons, f'{name}: was not refused'

# Headers. The MD5 header is the key's own, and a relabel reads under the old key.
k1, k2 = os.urandom(32), os.urandom(32)
h = z.put_headers(k1)
assert h['x-amz-server-side-encryption-customer-algorithm'] == 'AES256'
assert base64.b64decode(h['x-amz-server-side-encryption-customer-key']) == k1
assert h['x-amz-server-side-encryption-customer-key-MD5'] == base64.b64encode(hashlib.md5(k1).digest()).decode()
r = z.relabel_headers(k1, k2, B)
assert base64.b64decode(r['x-amz-copy-source-server-side-encryption-customer-key']) == k1
assert base64.b64decode(r['x-amz-server-side-encryption-customer-key']) == k2
assert r['x-amz-metadata-directive'] == 'REPLACE' and r['x-amz-meta-kestrel-vendor'] == 'Payload Vendor B'
try:
    z.put_headers(os.urandom(16))
    raise AssertionError('a 128-bit key was accepted')
except ValueError:
    pass

# The scan.
objects = [
    {'bucket': 'kestrel-mt1-data-lake', 'key': 'raw/ok', 'last_modified': '2099-02-01', 'probe': 'zone-mt1', 'result': 'ok', 'labels': A},
    {'bucket': 'kestrel-mt1-data-lake', 'key': 'raw/nolabel', 'last_modified': '2099-02-01', 'probe': 'zone-mt1', 'result': 'ok', 'labels': {'kestrel-vendor': 'Payload Vendor A'}},
    {'bucket': 'kestrel-mt1-data-lake', 'key': 'raw/old', 'last_modified': '2098-01-01', 'probe': 'zone-mt1', 'result': 'plaintext'},
    {'bucket': 'kestrel-mt1-data-lake', 'key': 'raw/new', 'last_modified': '2099-02-01', 'probe': 'zone-mt1', 'result': 'refused'},
    {'bucket': 'kestrel-mt1-data-lake', 'key': 'raw/mislabeled', 'last_modified': '2099-02-01', 'probe': 'zone-mt1', 'result': 'ok', 'labels': B},
]
columns = [
    {'store': 'portal-database', 'table': 'dbo.corrections', 'column': 'analyst_note', 'encryption_type': 'RANDOMIZED'},
    {'store': 'portal-database', 'table': 'dbo.team_workspaces', 'column': 'saved_query', 'encryption_type': None},
    {'store': 'portal-database', 'table': 'dbo.detections', 'column': 'object_class', 'encryption_type': None},
]
tmp = tempfile.mkdtemp()
try:
    po, pc, out = (os.path.join(tmp, n) for n in ('objects.jsonl', 'columns.jsonl', 'out.jsonl'))
    open(po, 'w', encoding='utf-8').write(''.join(json.dumps(o) + '\n' for o in objects))
    open(pc, 'w', encoding='utf-8').write(''.join(json.dumps(c) + '\n' for c in columns))
    rc = scan.main([po, pc, '--enforced-from', '2099-01-01', '--out', out])
    res = {r['item']: r for r in (json.loads(x) for x in open(out, encoding='utf-8'))}
finally:
    shutil.rmtree(tmp, ignore_errors=True)
assert rc == 1, 'enforcement failures and a column finding fail the run'
assert res['raw/ok']['result'] == 'ok' and res['raw/ok']['classified']
assert res['raw/nolabel']['result'] == 'unlabeled' and res['raw/nolabel']['encrypted_as_required']
assert res['raw/old']['result'] == 'plaintext' and res['raw/old']['finding'] == 'backlog'
assert res['raw/new']['result'] == 'wrong-key' and res['raw/new']['finding'] == 'enforcement-failure'
assert res['raw/mislabeled']['result'] == 'wrong-key', 'a record whose labels select another key'
assert res['dbo.corrections.analyst_note']['result'] == 'ok'
assert res['dbo.team_workspaces.saved_query']['result'] == 'column-mismatch'
assert res['dbo.detections.object_class']['result'] == 'ok'
assert all('time' in r for r in res.values())
print('4 selections made, 4 refused, the SSE-C and relabel headers hold, and the scan sorts 8 results correctly')
