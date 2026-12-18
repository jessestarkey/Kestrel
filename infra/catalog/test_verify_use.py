"""Prove verify_use.py admits a record with a whole chain of custody, and blocks or flags
each way custody breaks. DA-1.3.3.

The test signs a notional chain with a throwaway P-384 key standing in for the HSM key,
as test_provenance.py does, so it needs the openssl command.
Run from the repository root: python infra/catalog/test_verify_use.py
"""
import datetime, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import provenance, verify_use

failed = []


def expect(name, ok):
    print(f"{'pass' if ok else 'FAIL'}: {name}")
    if not ok:
        failed.append(name)


H = lambda n: f'{n:096x}'
with tempfile.TemporaryDirectory() as tmp:
    key, pub = os.path.join(tmp, 'k.pem'), os.path.join(tmp, 'k.pub')
    subprocess.run(['openssl', 'ecparam', '-name', 'secp384r1', '-genkey', '-noout', '-out', key], check=True, capture_output=True)
    subprocess.run(['openssl', 'ec', '-in', key, '-pubout', '-out', pub], check=True, capture_output=True)
    sign, check = provenance.openssl_signer(key), provenance.openssl_verifier(pub)
    now = datetime.datetime(2028, 9, 1, 12, 0, tzinfo=datetime.timezone.utc)
    T, W = 'kestrel-ml-training/released/chip-0001.ntf', 'kestrel-mt1-data-lake/raw/pass-0001.ntf'
    events = [
        {'record': T, 'source': 'training-release', 'flow': 'F18', 'step': 'ingest to kestrel-ml-training', 'inputs': [], 'output': H(1), 'actor': 'ingest-gate'},
        {'record': W, 'source': 'prior-collection', 'flow': 'F28', 'step': 'ingest to kestrel-mt1-data-lake', 'inputs': [], 'output': H(10), 'actor': 'ingest-gate'},
        {'record': T, 'source': 'training-release', 'flow': 'F18', 'step': 'tile and normalize', 'inputs': [H(1)], 'output': H(2), 'actor': 'processing-pipelines'},
    ]

    def build(evs):
        chain = []
        for e in evs:
            chain.append(provenance.append(chain, e, sign, now))
        return chain

    chain = build(events)
    d = lambda consumer, record, digest, c=None: verify_use.decide(consumer, c or chain, record, digest, check)['decision']

    expect('a training snapshot admits a record with a whole chain', d('training-snapshots', T, H(2)) == 'admit')
    expect('a workbench admits a record with a whole chain', d('analyst-workbenches', W, H(10)) == 'admit')
    expect('a snapshot blocks a record changed outside a recorded step', d('training-snapshots', T, H(3)) == 'block')
    expect('a workbench flags, not blocks, a record changed outside a recorded step', d('analyst-workbenches', W, H(11)) == 'flag')
    expect('a snapshot blocks a record with no provenance at all', d('training-snapshots', 'kestrel-ml-training/x.ntf', H(1)) == 'block')
    expect('a snapshot blocks a store it does not read', d('training-snapshots', W, H(10)) == 'block')

    gap = build([events[0], events[1], {**events[2], 'inputs': [H(9)]}])
    expect('a snapshot blocks a record whose step skips the previous output', d('training-snapshots', T, H(2), gap) == 'block')
    unknown = build([{**events[0], 'source': 'thumb-drive'}, events[1], events[2]])
    expect('a snapshot blocks a record from an unregistered source', d('training-snapshots', T, H(2), unknown) == 'block')
    wrong = build([{**events[0], 'source': 'analyst-reports'}, events[1], events[2]])
    expect('a snapshot blocks a record whose feed may not land in its store', d('training-snapshots', T, H(2), wrong) == 'block')
    no_ingest = build([events[1], {**events[2], 'inputs': []}])
    expect('a snapshot blocks a record whose first entry is not an ingest', d('training-snapshots', T, H(2), no_ingest) == 'block')
    edited = [dict(e) for e in chain]
    edited[0]['actor'] = 'someone-else'
    expect('a partner release blocks when the chain was edited', d('cds-transfer', T, H(2), edited) == 'block')
    expect('the report index flags when the chain was edited', d('report-index', 'kestrel-shared-reports/r.json', H(1), edited) == 'flag')

if failed:
    sys.exit(f'{len(failed)} consumption cases failed')
print('every point of use admitted whole custody and acted on each break as consumers.yaml sets')
