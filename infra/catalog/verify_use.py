"""Decide whether a point of use may take a record, from its provenance. DA-1.3.3, under
DMP Section 2 and infra/catalog/consumers.yaml.

Each point of use calls this with the ledger's entries, the record it is about to read,
and the SHA-384 hash of the object it holds. The answer is admit, or the point's
on_unverified action, block or flag, with every reason the record failed. A flagged
record is used and shown as unverified, and every block or flag is logged for the Data
Team. The four conditions are in consumers.yaml.

Usage (from the repository root):
    python infra/catalog/verify_use.py <consumer> <record> <sha384> <entries-dir> <public-key.pem>
It prints the decision as JSON, and exits 1 on a block.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import provenance  # noqa: E402

load = lambda name: yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))
CONSUMERS = {c['id']: c for c in load('consumers.yaml')['consumers']}
FEEDS = {f['id']: f for f in load('feeds.yaml')['feeds']}


def custody(chain, record, digest, feeds=FEEDS):
    """Every reason the record's chain of custody is missing, incomplete, or does not match."""
    steps = [e for e in chain if e.get('record') == record]
    if not steps:
        return [f'{record} has no provenance entry']
    out = []
    first, store = steps[0], record.split('/', 1)[0]
    feed = feeds.get(first.get('source'))
    if first.get('inputs') or not str(first.get('step', '')).startswith('ingest to '):
        out.append(f'{record}: its first entry is not an ingest, so its origin is missing')
    if not feed:
        out.append(f"{record}: its source {first.get('source')} is not a registered feed")
    elif store not in feed['stores']:
        out.append(f"{record}: feed {feed['id']} may not land in {store}")
    for before, after in zip(steps, steps[1:]):
        if before.get('output') not in (after.get('inputs') or []):
            out.append(f"{record}: entry {after.get('seq')} does not take entry {before.get('seq')}'s output, so a step is missing")
    if steps[-1].get('output') != digest:
        out.append(f'{record}: the object differs from its last recorded output, so it changed outside a recorded step')
    return out


def decide(consumer, chain, record, digest, check_signature, feeds=FEEDS):
    """admit, or the consumer's on_unverified action, with the reasons."""
    c = CONSUMERS[consumer]
    reasons = []
    if record.split('/', 1)[0] not in c['stores']:
        reasons.append(f"{consumer} does not read {record.split('/', 1)[0]}")
    broken = provenance.verify(chain, check_signature)
    if broken:
        reasons.append('the ledger chain does not verify: ' + '; '.join(broken))
    reasons += custody(chain, record, digest, feeds)
    return {'consumer': consumer, 'record': record, 'decision': c['on_unverified'] if reasons else 'admit', 'reasons': reasons}


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    consumer, record, digest, entries, pub = sys.argv[1:]
    d = decide(consumer, provenance.read_dir(entries), record, digest, provenance.openssl_verifier(pub))
    print(json.dumps(d, sort_keys=True))
    sys.exit(1 if d['decision'] == 'block' else 0)
