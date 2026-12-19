"""Prove the provenance ledger detects tampering, and the ingest gate refuses what the
source register does not admit. DA-1.3.1 and DA-1.3.2.

The test builds a chain of entries signed with a throwaway P-384 key, standing in for the
HSM key, then edits, deletes, reorders, and re-signs entries with another key, and checks
that the verifier reports each one. It needs the openssl command.
Run from the repository root: python infra/catalog/test_provenance.py
"""
import datetime, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ingest_gate, provenance

failed = []


def expect(name, ok):
    print(f"{'pass' if ok else 'FAIL'}: {name}")
    if not ok:
        failed.append(name)


def keypair(tmp, name):
    key, pub = os.path.join(tmp, f'{name}.pem'), os.path.join(tmp, f'{name}.pub')
    subprocess.run(['openssl', 'ecparam', '-name', 'secp384r1', '-genkey', '-noout', '-out', key], check=True, capture_output=True)
    subprocess.run(['openssl', 'ec', '-in', key, '-pubout', '-out', pub], check=True, capture_output=True)
    return key, pub


with tempfile.TemporaryDirectory() as tmp:
    key, pub = keypair(tmp, 'ledger')
    other, _ = keypair(tmp, 'other')
    sign, check = provenance.openssl_signer(key), provenance.openssl_verifier(pub)
    now = datetime.datetime(2028, 6, 30, 12, 0, tzinfo=datetime.timezone.utc)

    # A notional day at the media intake station: three files of prior collection land in
    # the intake store, and one is curated into Mission Team 1's zone.
    labels = {'kestrel-info-type': '1', 'kestrel-cui-category': 'General Intelligence', 'kestrel-dissemination': 'NOFORN',
              'kestrel-owner': 'Mission Team 1', 'kestrel-vendor': 'Payload Vendor A', 'kestrel-source': 'prior-collection'}
    chain = []
    for i, store in enumerate(['prior-collection', 'prior-collection', 'prior-collection', 'kestrel-mt1-data-lake']):
        expect(f'the gate admits registered object {i + 1}', ingest_gate.refuse(store, labels) == [])
        ev = ingest_gate.event(store, f'intake/2028-06-30/pass-{i % 3 + 1}.ntf', labels, f'{i:096x}')
        chain.append(provenance.append(chain, ev, sign, now))
    expect('an untouched chain verifies', provenance.verify(chain, check) == [])

    def tampered(name, broken):
        expect(f'the verifier reports {name}', provenance.verify(broken, check) != [])

    edited = [dict(e) for e in chain]
    edited[1]['output'] = 'f' * 96
    tampered('an edited output hash', edited)
    tampered('a deleted entry', chain[:1] + chain[2:])
    tampered('a dropped first entry', chain[1:])
    tampered('two entries swapped', [chain[0], chain[2], chain[1], chain[3]])
    forged = [dict(e) for e in chain]
    forged[2]['actor'] = 'someone-else'
    forged[2]['signature'] = provenance.openssl_signer(other)(provenance.canonical(forged[2]))
    tampered('an entry re-signed with another key', forged)
    # Even the ledger's own key cannot rewrite history, because the next entry still
    # carries the old entry's hash.
    resigned = [dict(e) for e in chain]
    resigned[1]['step'] = 'ingest to kestrel-mt2-data-lake'
    resigned[1]['signature'] = sign(provenance.canonical(resigned[1]))
    tampered('an entry edited and re-signed with the ledger key', resigned)
    unsigned = [dict(e) for e in chain]
    del unsigned[0]['signature']
    tampered('an unsigned entry', unsigned)
    try:
        provenance.append(chain, {'record': 'r'}, sign, now)
        expect('an event missing its fields is refused', False)
    except ValueError:
        expect('an event missing its fields is refused', True)

# The gate's refusals.
base = {'kestrel-info-type': '1', 'kestrel-cui-category': 'General Intelligence', 'kestrel-dissemination': 'NOFORN',
        'kestrel-owner': 'Mission Team 1', 'kestrel-vendor': 'Payload Vendor A', 'kestrel-source': 'prior-collection'}
REFUSE = {
    'an object naming no feed': ('prior-collection', {k: v for k, v in base.items() if k != 'kestrel-source'}),
    'an unregistered feed': ('prior-collection', {**base, 'kestrel-source': 'thumb-drive'}),
    'a planned feed': ('kestrel-mt1-data-lake', {**base, 'kestrel-source': 'aircraft-recordings'}),
    'a store the feed may not reach': ('kestrel-shared-reports', base),
    'a row the feed may not carry': ('prior-collection', {**base, 'kestrel-info-type': '5'}),
    'a row the store may not hold': ('kestrel-mt1-data-lake', {**base, 'kestrel-info-type': '7'}),
    'a missing required label': ('prior-collection', {k: v for k, v in base.items() if k != 'kestrel-vendor'}),
}
for name, (store, lab) in REFUSE.items():
    expect(f'the gate refuses {name}', ingest_gate.refuse(store, lab) != [])

# AI-2.1.1. The ML training zone takes a feed only with its training tier, under that
# tier's prefix, in a format listed for the feed.
train = {**base, 'kestrel-info-type': '7', 'kestrel-source': 'training-release'}
expect('the gate admits a released frame under the program tier',
       ingest_gate.refuse('kestrel-ml-training', train, key='tiers/program/eoir/f1.tif') == [])
TRAIN_REFUSE = {
    'a training object outside its tier prefix': ('tiers/edge/eoir/f1.tif', train, 'prefix'),
    'a pickle in the training zone': ('tiers/program/eoir/f1.pkl', train, 'runs code'),
    'a format the feed may not land': ('tiers/program/eoir/f1.safetensors', train, 'not in a format'),
    'a training object with no key': ('', train, 'prefix'),
}
for name, (key, lab, want) in TRAIN_REFUSE.items():
    got = ingest_gate.refuse('kestrel-ml-training', lab, key=key)
    expect(f'the gate refuses {name}', any(want in r for r in got))
feeds = {k: dict(v) for k, v in ingest_gate.FEEDS.items()}
feeds['training-release'].pop('training')
expect('the gate refuses a feed with no training tier',
       any('no training tier' in r for r in ingest_gate.refuse('kestrel-ml-training', train, feeds=feeds, key='tiers/program/eoir/f1.tif')))

if failed:
    sys.exit(f'{len(failed)} provenance cases failed')
print('every tampered chain and unregistered source was caught')
