"""Choose and apply the zone key a record's labels require. DA-2.1.2, under DMP Section 5
and infra/crypto/label-encryption.yaml.

Every pipeline that writes to a data lake zone or the shared reports bucket calls this,
after the ingest gate admits the object and before it writes. select() picks the key
from the record's labels among the destination bucket's keys and refuses a record that
selects none, or whose object key sits outside its key's prefix. put_headers() gives the
SSE-C headers for the write, and relabel_headers() the headers for the in-place copy a
relabel makes, so a label change takes its new key at once rather than at the next scan.

The key bytes come from the host's TPM-sealed copy at run time and never appear here.

Usage (from the repository root):
    python infra/crypto/zone_encryption.py <bucket> <object-key> <labels.json>
It prints the key id and exits 0, or prints each reason and exits 1.
"""
import base64, hashlib, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'label-encryption.yaml'), encoding='utf-8'))
KEYS = REG['zone_keys']


def select(bucket, key, labels):
    """Return (key id, []) for the zone key a record selects, or (None, reasons)."""
    here = [k for k in KEYS if k['bucket'] == bucket]
    if not here:
        return None, [f'{bucket} is not a zone the object tier covers']
    match = [k for k in here if all(labels.get(a) == v for a, v in (k.get('selects') or {}).items())]
    if not match:
        return None, [f'{bucket}: the labels {sorted(labels.items())} select none of its keys']
    # The most specific match wins, so a team's prefix key beats a bucket-wide one.
    best = max(match, key=lambda k: len(k.get('selects') or {}))
    if not str(key).startswith(best.get('prefix') or ''):
        return None, [f"{key}: its labels select {best['id']}, which protects only {best['prefix']} in {bucket}"]
    return best['id'], []


def _b64(b):
    return base64.b64encode(b).decode('ascii')


def put_headers(key_bytes):
    """The SSE-C headers for a write under a 256-bit key."""
    if len(key_bytes) != 32:
        raise ValueError('a zone key is 256 bits')
    return {'x-amz-server-side-encryption-customer-algorithm': 'AES256',
            'x-amz-server-side-encryption-customer-key': _b64(key_bytes),
            'x-amz-server-side-encryption-customer-key-MD5': _b64(hashlib.md5(key_bytes).digest())}


def fingerprint(key_bytes):
    """The key's MD5, as StorageGRID returns it on a head, which the scan compares."""
    return _b64(hashlib.md5(key_bytes).digest())


def relabel_headers(old_key_bytes, new_key_bytes, labels):
    """The in-place copy a relabel makes: read under the old key, write under the new one,
    and replace the object's metadata with the new labels."""
    h = put_headers(new_key_bytes)
    old = put_headers(old_key_bytes)
    h.update({k.replace('x-amz-server-side', 'x-amz-copy-source-server-side'): v for k, v in old.items()})
    h['x-amz-metadata-directive'] = 'REPLACE'
    h.update({f'x-amz-meta-{k}': str(v) for k, v in labels.items()})
    return h


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    kid, reasons = select(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')))
    if reasons:
        sys.exit('\n'.join(reasons))
    print(kid)
