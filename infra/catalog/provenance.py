"""Write and verify provenance ledger entries, and render the ledger's bucket policy.
DA-1.3.2, under DMP Section 2 and infra/catalog/ledger.yaml.

An entry is a JSON object with the fields ledger.yaml lists. Its hash is SHA-384 over its
canonical form (sorted keys, no whitespace) without the signature, and the next entry's
prev field carries that hash. The signature is ECDSA P-384 over the same canonical bytes.
In production the HSM signs through the nShield client on the ingest hosts. Here, and in
the tests, OpenSSL signs with a key file, which exercises the same verification.

Usage (from the repository root):
    python infra/catalog/provenance.py verify <entries-dir> <public-key.pem>
    python infra/catalog/provenance.py render [--check]
"""
import base64, datetime, hashlib, json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = yaml.safe_load(open(os.path.join(HERE, 'ledger.yaml'), encoding='utf-8'))
POLICY = os.path.join(HERE, 'ledger', 'bucket-policy.json')
GENESIS = '0' * 96


def canonical(entry):
    body = {k: v for k, v in entry.items() if k != 'signature'}
    return json.dumps(body, sort_keys=True, separators=(',', ':')).encode('utf-8')


def entry_hash(entry):
    return hashlib.sha384(canonical(entry)).hexdigest()


def openssl_signer(key_path):
    """Sign with an ECDSA key file through OpenSSL, standing in for the HSM."""
    def sign(data):
        r = subprocess.run(['openssl', 'dgst', '-sha384', '-sign', key_path], input=data, capture_output=True, check=True)
        return base64.b64encode(r.stdout).decode('ascii')
    return sign


def openssl_verifier(pub_path):
    def verify(data, signature):
        with tempfile.TemporaryDirectory() as tmp:
            sig = os.path.join(tmp, 'sig')
            open(sig, 'wb').write(base64.b64decode(signature))
            r = subprocess.run(['openssl', 'dgst', '-sha384', '-verify', pub_path, '-signature', sig], input=data, capture_output=True)
            return r.returncode == 0
    return verify


def append(chain, event, sign, now=None):
    """Return the next entry for an event, chained to the last entry and signed."""
    missing = [f for f in LEDGER['entry']['fields'] if f not in ('seq', 'time', 'prev') and f not in event]
    if missing:
        raise ValueError(f'an entry needs {missing}')
    entry = {**{k: event[k] for k in LEDGER['entry']['fields'] if k in event},
             'seq': len(chain) + 1,
             'time': (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ'),
             'prev': entry_hash(chain[-1]) if chain else GENESIS}
    entry['signature'] = sign(canonical(entry))
    return entry


def verify(chain, check_signature):
    """Every way the chain fails: a gap or reorder, a broken link, or a bad signature."""
    problems = []
    for i, e in enumerate(chain):
        n = i + 1
        if e.get('seq') != n:
            problems.append(f'entry {n}: carries sequence {e.get("seq")}, so an entry was removed, added, or moved')
        want = entry_hash(chain[i - 1]) if i else GENESIS
        if e.get('prev') != want:
            problems.append(f'entry {n}: does not chain to the entry before it')
        if not e.get('signature') or not check_signature(canonical(e), e['signature']):
            problems.append(f'entry {n}: its signature does not verify')
        missing = [f for f in LEDGER['entry']['fields'] if f not in e]
        if missing:
            problems.append(f'entry {n}: missing {missing}')
    return problems


def read_dir(path):
    return [json.load(open(os.path.join(path, f), encoding='utf-8')) for f in sorted(os.listdir(path)) if f.endswith('.json')]


def bucket_policy():
    """The ledger bucket's policy: add-only for the writers, read-only for the verifiers."""
    s = LEDGER['store']
    arn = f"arn:aws:s3:::{s['bucket']}"
    return {'Statement': [{
        'Sid': f"{g['principal']}",
        'Effect': 'Allow',
        'Principal': {'SGWS': f"urn:sgws:identity::{s['account']}:group/kestrel-{g['principal']}"},
        'Action': sorted(g['actions']),
        'Resource': [f'{arn}/*', arn] if 's3:ListBucket' in g['actions'] else [f'{arn}/*'],
    } for g in s['grants']]}


if __name__ == '__main__':
    if sys.argv[1:2] == ['verify']:
        problems = verify(read_dir(sys.argv[2]), openssl_verifier(sys.argv[3]))
        if problems:
            sys.exit('\n'.join(problems))
        print('the chain verifies')
    elif sys.argv[1:2] == ['render']:
        text = json.dumps(bucket_policy(), indent=2) + '\n'
        if '--check' in sys.argv:
            if not os.path.exists(POLICY) or open(POLICY, encoding='utf-8').read() != text:
                sys.exit('ledger/bucket-policy.json is out of date; run python infra/catalog/provenance.py render')
            print('the ledger bucket policy matches ledger.yaml')
        else:
            open(POLICY, 'w', encoding='utf-8', newline='\n').write(text)
            print('wrote infra/catalog/ledger/bucket-policy.json')
    else:
        sys.exit(__doc__)
