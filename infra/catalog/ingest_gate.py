"""Decide whether an object may land in a store, from the source register. DA-1.3.1.

Every ingest job, the media intake station's included, calls this before it writes an
object, with the store and the labels it is about to write. The gate refuses an object
whose kestrel-source names no registered feed, a feed that is not active, a store the
feed may not reach, an information type the feed or the store may not carry, or a
missing required label. An admitted object gets its provenance event, which the job signs and adds to the
ledger (provenance.py) before the object counts as ingested.

Usage (from the repository root):
    python infra/catalog/ingest_gate.py <store> <object-key> <labels.json> <sha384-of-object>
It prints the provenance event and exits 0, or prints each reason and exits 1.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    return yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))


FEEDS = {f['id']: f for f in load('feeds.yaml')['feeds']}
STORES = {s['id']: s for s in load('stores.yaml')['stores']}
LABELS = load('labels.yaml')


def refuse(store, labels, feeds=FEEDS):
    """Every reason the object may not land, or an empty list."""
    out = []
    src = labels.get('kestrel-source')
    feed = feeds.get(src)
    if not src:
        out.append('the object names no source feed')
    elif not feed:
        out.append(f'{src} is not a registered feed')
    elif feed['status'] != 'active':
        out.append(f"{src} is {feed['status']}, not active")
    elif store not in feed['stores']:
        out.append(f'{src} may not land in {store}')
    elif str(labels.get('kestrel-info-type')) not in {str(r) for r in feed['rows']}:
        out.append(f"{src} may not carry information type {labels.get('kestrel-info-type')}")
    elif str(labels.get('kestrel-info-type')) not in {str(r) for r in STORES[store]['rows']}:
        out.append(f"{store} may not hold information type {labels.get('kestrel-info-type')}")
    for k, spec in LABELS['keys'].items():
        if spec.get('required') and not labels.get(k):
            out.append(f'the object has no {k} label')
    return out


def event(store, key, labels, digest, feeds=FEEDS):
    """The provenance event for an admitted object, ready for the ledger."""
    feed = feeds[labels['kestrel-source']]
    return {'record': f'{store}/{key}', 'source': feed['id'], 'flow': feed['flow'],
            'step': f'ingest to {store}', 'inputs': [], 'output': digest, 'actor': 'ingest-gate'}


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    store, key, labels, digest = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')), sys.argv[4]
    reasons = refuse(store, labels)
    if reasons:
        sys.exit('\n'.join(reasons))
    print(json.dumps(event(store, key, labels, digest), sort_keys=True))
