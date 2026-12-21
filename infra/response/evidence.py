"""Hash evidence at ingest, keep its custody record, and render the evidence bucket's
policy. RS-2.3.3 and RS-2.3.4, under IRP Section 4 and evidence-store.yaml.

A custody entry is a JSON object with the fields evidence-store.yaml lists. Its hash is
SHA-384 over its canonical form (sorted keys, no whitespace), and the next entry's prev
field carries that hash, so an edited, removed, or reordered entry breaks the chain. The
entries sit under compliance-mode Object Lock, and the grid's audit log records who
wrote each one, which the evidence store detections compare with the entry's actor.

Usage (from the repository root):
    python infra/response/evidence.py hash <file>
    python infra/response/evidence.py verify <custody-dir> [<sha384-of-object>]
    python infra/response/evidence.py render [--check]
"""
import datetime, hashlib, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'evidence-store.yaml'), encoding='utf-8'))
POLICY = os.path.join(HERE, 'evidence-bucket-policy.json')
GENESIS = '0' * 96
FIELDS = REG['custody']['fields']
EVENTS = set(REG['custody']['events'])


def sha384_file(path):
    """Hash a capture in chunks, so a memory image never has to fit in memory."""
    h = hashlib.sha384()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def canonical(entry):
    return json.dumps(entry, sort_keys=True, separators=(',', ':')).encode('utf-8')


def entry_hash(entry):
    return hashlib.sha384(canonical(entry)).hexdigest()


def append(chain, event, now=None):
    """Return the next custody entry for an event, chained to the item's last entry."""
    c = REG['custody']
    missing = [f for f in FIELDS if f not in ('seq', 'time', 'prev', 'sha384', 'reason') and not event.get(f)]
    if missing:
        raise ValueError(f'a custody entry needs {missing}')
    if event['event'] not in EVENTS:
        raise ValueError(f"{event['event']} is not a custody event")
    if not re.match(c['item_pattern'], event['item']) or not re.match(c['incident_pattern'], event['incident']):
        raise ValueError('an item and its incident use the custody record\'s identifiers')
    if chain and chain[0]['item'] != event['item']:
        raise ValueError('each item keeps its own chain')
    if not chain and event['event'] != 'collect':
        raise ValueError('an item\'s chain starts with its collection')
    if event['event'] == 'collect' and not re.fullmatch('[0-9a-f]{96}', str(event.get('sha384', ''))):
        raise ValueError('a collection records the capture\'s SHA-384 at ingest')
    if event['event'] != 'collect' and not event.get('reason'):
        raise ValueError('every handling after collection states its reason')
    entry = {**{k: event.get(k, '') for k in FIELDS if k not in ('seq', 'time', 'prev')},
             'seq': len(chain) + 1,
             'time': (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ'),
             'prev': entry_hash(chain[-1]) if chain else GENESIS}
    return entry


def verify(chain, object_sha384=None):
    """Every way an item's record fails: a gap or reorder, a broken link, a missing field,
    a chain that does not start with its collection, or a capture whose hash has changed."""
    problems = []
    for i, e in enumerate(chain):
        n = i + 1
        if e.get('seq') != n:
            problems.append(f'entry {n}: carries sequence {e.get("seq")}, so an entry was removed, added, or moved')
        if e.get('prev') != (entry_hash(chain[i - 1]) if i else GENESIS):
            problems.append(f'entry {n}: does not chain to the entry before it')
        missing = [f for f in FIELDS if f not in e]
        if missing:
            problems.append(f'entry {n}: missing {missing}')
        if not e.get('actor'):
            problems.append(f'entry {n}: names no authenticated identity')
    if not chain or chain[0].get('event') != 'collect':
        problems.append('the record does not start with the capture\'s collection')
    elif object_sha384 is not None and chain[0].get('sha384') != object_sha384:
        problems.append('the capture\'s hash differs from the hash recorded at ingest')
    return problems


def lock_until(class_id, closed, report_date=None):
    """The date a capture's lock is extended to when its incident closes."""
    cls = next(c for c in REG['retention']['classes'] if c['id'] == class_id)
    if not isinstance(cls['kept_years'], int):
        raise ValueError(f'{class_id} is kept for the life of the system, so its lock is extended before each lapse')
    until = closed.replace(year=closed.year + cls['kept_years'])
    if report_date is not None:
        until = max(until, report_date + datetime.timedelta(days=90))
    return until


def bucket_policy():
    """The evidence bucket's policy, one statement per grant, each limited to its prefixes."""
    s = REG['store']
    arn = f"arn:aws:s3:::{s['bucket']}"
    out = []
    for g in s['grants']:
        objects = [f"{arn}/{p}*" for p in g['prefixes']]
        out.append({'Sid': g['principal'], 'Effect': 'Allow',
                    'Principal': {'SGWS': f"urn:sgws:identity::{s['account']}:group/{s['principals'][g['principal']]['group']}"},
                    'Action': sorted(a for a in g['actions'] if a != 's3:ListBucket'),
                    'Resource': objects})
        if 's3:ListBucket' in g['actions']:
            out.append({'Sid': f"{g['principal']}-list", 'Effect': 'Allow',
                        'Principal': {'SGWS': f"urn:sgws:identity::{s['account']}:group/{s['principals'][g['principal']]['group']}"},
                        'Action': ['s3:ListBucket'], 'Resource': [arn],
                        'Condition': {'StringLike': {'s3:prefix': [f'{p}*' for p in g['prefixes']]}}})
    return {'Statement': out}


def read_dir(path):
    return [json.load(open(os.path.join(path, f), encoding='utf-8')) for f in sorted(os.listdir(path)) if f.endswith('.json')]


if __name__ == '__main__':
    if sys.argv[1:2] == ['hash']:
        print(sha384_file(sys.argv[2]))
    elif sys.argv[1:2] == ['verify']:
        problems = verify(read_dir(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
        if problems:
            sys.exit('\n'.join(problems))
        print('the custody record verifies')
    elif sys.argv[1:2] == ['render']:
        text = json.dumps(bucket_policy(), indent=2) + '\n'
        if '--check' in sys.argv:
            if not os.path.exists(POLICY) or open(POLICY, encoding='utf-8').read() != text:
                sys.exit('evidence-bucket-policy.json is out of date: run python infra/response/evidence.py render')
            print('the evidence bucket policy matches evidence-store.yaml')
        else:
            open(POLICY, 'w', encoding='utf-8', newline='\n').write(text)
            print('wrote infra/response/evidence-bucket-policy.json')
    else:
        sys.exit(__doc__)
