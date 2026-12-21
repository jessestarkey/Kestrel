"""Scan stored records against the label-to-encryption mapping. DA-2.1.3, under DMP
Section 5 and infra/crypto/label-encryption.yaml.

The scan job lists every object in the object tier's buckets and heads each one with the
key its place requires, which is the only way to read an SSE-C object's labels. It
exports one line per object:
  {"bucket", "key", "last_modified", "probe": <key id tried>, "result": "ok" | "refused" |
   "plaintext", "labels": {...} when the head succeeded}
A refused head means the object sits under another key, and a plaintext head means it
sits under none. For a database it exports one line per column:
  {"store", "table", "column", "encryption_type": "RANDOMIZED" | "DETERMINISTIC" | null}
This reads both exports and writes one result per object and column, which the data
security dashboard reads. Each result is one of:
  ok             under the key its place and its labels require, with every required label
  unlabeled      under the right key, but missing a required label, so not yet classified
  wrong-key      under another key, or its labels select another key than its place holds
  plaintext      under no key at all
A wrong-key or plaintext object written on or after enforced_from is an enforcement
failure, and one written before it is the remediation backlog. A column the register
encrypts that the database holds in plaintext is a column finding.

Usage: python infra/crypto/encryption_scan.py OBJECTS.jsonl [COLUMNS.jsonl] [--enforced-from YYYY-MM-DD] [--out FILE]
Exits 1 when any enforcement failure or column finding is present.
"""
import argparse, datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import zone_encryption  # noqa: E402

REG = zone_encryption.REG
LABELS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'catalog', 'labels.yaml'), encoding='utf-8'))
REQUIRED = [k for k, v in LABELS['keys'].items() if v.get('required')]
COLUMNS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'catalog', 'columns.yaml'), encoding='utf-8'))


def place_key(bucket, key):
    """The key a place holds: the bucket's key with the longest prefix the object sits under."""
    here = [k for k in zone_encryption.KEYS if k['bucket'] == bucket and str(key).startswith(k.get('prefix') or '')]
    return max(here, key=lambda k: len(k.get('prefix') or ''))['id'] if here else None


def judge_object(o, enforced_from):
    want = place_key(o['bucket'], o['key'])
    r = {'kind': 'object', 'store': o['bucket'], 'item': o['key'], 'expected_key': want}
    if o.get('result') == 'plaintext':
        r['result'] = 'plaintext'
    elif o.get('result') != 'ok' or o.get('probe') != want:
        r['result'] = 'wrong-key'
    else:
        labels = o.get('labels') or {}
        chosen, _ = zone_encryption.select(o['bucket'], o['key'], labels)
        if [k for k in REQUIRED if not labels.get(k)]:
            r['result'] = 'unlabeled'
        elif chosen != want:
            r['result'] = 'wrong-key'
        else:
            r['result'] = 'ok'
    r['classified'] = r['result'] == 'ok'
    r['encrypted_as_required'] = r['result'] in ('ok', 'unlabeled')
    if r['result'] in ('wrong-key', 'plaintext'):
        written = datetime.date.fromisoformat(str(o['last_modified'])[:10])
        r['finding'] = 'backlog' if enforced_from is None or written < enforced_from else 'enforcement-failure'
    return r


def encrypted_columns():
    out = {}
    for db in COLUMNS['databases']:
        for table, cols in (db.get('tables') or {}).items():
            for col, c in cols.items():
                out[(db['store'], table, col)] = c.get('encrypt')
    return out


def judge_column(c, want):
    need = want.get((c['store'], c['table'], c['column']))
    have = (c.get('encryption_type') or '').lower() or None
    r = {'kind': 'column', 'store': c['store'], 'item': f"{c['table']}.{c['column']}", 'expected': need, 'actual': have}
    r['result'] = 'ok' if (need or None) == have or (need is None and have is None) else 'column-mismatch'
    r['encrypted_as_required'] = r['result'] == 'ok'
    return r


def lines(path):
    return [json.loads(x) for x in open(path, encoding='utf-8') if x.strip()]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('objects')
    ap.add_argument('columns', nargs='?')
    ap.add_argument('--enforced-from')
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    ef = REG['scan'].get('enforced_from') if a.enforced_from is None else a.enforced_from
    try:
        ef = datetime.date.fromisoformat(str(ef))
    except ValueError:
        ef = None  # Not yet enforced, so everything found is backlog.
    results = [judge_object(o, ef) for o in lines(a.objects)]
    if a.columns:
        want = encrypted_columns()
        results += [judge_column(c, want) for c in lines(a.columns)]
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    text = ''.join(json.dumps({'time': now, **r}, sort_keys=True) + '\n' for r in results)
    if a.out:
        open(a.out, 'w', encoding='utf-8', newline='\n').write(text)
    else:
        sys.stdout.write(text)
    bad = [r for r in results if r.get('finding') == 'enforcement-failure' or r['result'] == 'column-mismatch']
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
