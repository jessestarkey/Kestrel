"""Prove check_feeds.py rejects a source register, ledger, or DMP that breaks one of its
rules. DA-1.3.1 and DA-1.3.2.

Each case edits a copy of one file and runs the check against the copies.
Run from the repository root: python infra/catalog/test_check_feeds.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'feeds.yaml': os.path.join(HERE, 'feeds.yaml'), 'ledger.yaml': os.path.join(HERE, 'ledger.yaml'),
       'dmp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')}
CASES = {
    'a feed with no authorization': ('feeds.yaml', "    authorization: The zone owner's release approval and the payload vendor's terms\n", ''),
    'a feed on a flow that does not exist': ('feeds.yaml', '    flow: F18\n', '    flow: F99\n'),
    'a feed owned by an unknown team': ('feeds.yaml', '    owner: Fleet Operations\n', '    owner: Payload Vendor A\n'),
    'a planned feed with no phase': ('feeds.yaml', '    status: planned\n    phase: 2\n\n', '    status: planned\n\n'),
    'a feed landing in an unregistered store': ('feeds.yaml', '    stores: [kestrel-ml-training]\n    rows: [7]\n    status: active\n', '    stores: [kestrel-ml-scratch]\n    rows: [7]\n    status: active\n'),
    'a feed carrying a row its stores may not hold': ('feeds.yaml', '    stores: [kestrel-ml-training]\n    rows: [7]\n    status: active\n', '    stores: [kestrel-ml-training]\n    rows: [7, 8]\n    status: active\n'),
    'an ingest store no feed reaches': ('feeds.yaml', '    stores: [prior-collection, kestrel-mt1-data-lake,', '    stores: [kestrel-mt1-data-lake,'),
    'a ledger in governance mode': ('ledger.yaml', 'mode: compliance', 'mode: governance'),
    'a ledger without versioning': ('ledger.yaml', '  versioning: enabled\n', '  versioning: suspended\n'),
    'a writer that may delete': ('ledger.yaml', '{ principal: ingest-gate, actions: ["s3:PutObject"] }', '{ principal: ingest-gate, actions: ["s3:PutObject", "s3:DeleteObject"] }'),
    'a writer that may read': ('ledger.yaml', '{ principal: processing-pipelines, actions: ["s3:PutObject"] }', '{ principal: processing-pipelines, actions: ["s3:PutObject", "s3:GetObject"] }'),
    'a reader that may lift the lock': ('ledger.yaml', '{ principal: catalog-scan, actions: ["s3:GetObject",', '{ principal: catalog-scan, actions: ["s3:PutObjectRetention", "s3:GetObject",'),
    'entries that do not chain': ('ledger.yaml', 'fields: [seq, time, record, source, flow, step, inputs, output, actor, prev]', 'fields: [seq, time, record, source, flow, step, inputs, output, actor]'),
    'a signing key outside the inventory': ('ledger.yaml', '  inventory: provenance-ledger\n', '  inventory: ledger-signing\n'),
    'a signing algorithm the inventory does not record': ('ledger.yaml', '  algorithm: ECDSA P-384 with SHA-384\n', '  algorithm: RSA-3072 with SHA-384\n'),
    'a DMP that never names the register': ('dmp.md', 'registered in [`infra/catalog/feeds.yaml`](https://github.com/jessestarkey/Kestrel/blob/main/infra/catalog/feeds.yaml)', 'registered in the source register'),
    'a DMP missing an active feed': ('dmp.md', 'The second is `training-release`,', 'The second is the training release,'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        for k, src in SRC.items():
            shutil.copy(src, os.path.join(tmp, k))
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_feeds.py'), os.path.join(tmp, 'feeds.yaml'),
                            os.path.join(tmp, 'ledger.yaml'), os.path.join(tmp, 'dmp.md')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers and ledgers rejected')
