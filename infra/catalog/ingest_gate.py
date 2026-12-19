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
TRUST = load('poisoning.yaml')['trust_boundary']
TRAINING_STORE = 'kestrel-ml-training'


def training_refusals(feed, key):
    """AI-2.1.1. The ML training zone takes only a feed with a training tier, under that
    tier's prefix, in a format listed for the feed. A format that runs code on load is
    refused whatever its source, judged by extension here and by bytes at the screen."""
    t = feed.get('training')
    if not t:
        return [f"{feed['id']} has no training tier, so it may not land in the ML training zone"]
    out = []
    if not str(key).startswith(TRUST['prefix'].format(tier=t['tier'])):
        out.append(f"{key} is outside the {t['tier']} tier's prefix")
    low = str(key).lower()
    restricted = [f for f, exts in TRUST['restricted_formats'].items() if any(low.endswith(e) for e in exts)]
    fmt = next((f for f, exts in TRUST['approved_formats'].items() if any(low.endswith(e) for e in exts)), None)
    if restricted:
        out.append(f'{key} is in {restricted[0]} format, which runs code when it loads')
    elif fmt not in t.get('formats', []):
        out.append(f"{key} is not in a format {feed['id']} may land in the training zone")
    return out


def refuse(store, labels, feeds=FEEDS, key=None):
    """Every reason the object may not land, or an empty list. The ML training zone also
    needs the object's key, for its tier and format."""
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
    if store == TRAINING_STORE and feed and not out:
        out += training_refusals(feed, key or '')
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
    reasons = refuse(store, labels, key=key)
    if reasons:
        sys.exit('\n'.join(reasons))
    print(json.dumps(event(store, key, labels, digest), sort_keys=True))
