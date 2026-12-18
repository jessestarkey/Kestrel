"""The transfer gateway's content inspection, before a cross domain transfer. NE-2.10.4.

The gateway runs this on every file it stages going up and on every product it receives
coming down, after the host's malware scan and before the guard or a feedback endpoint
sees it. It decides one of four outcomes, using the rules and markings in cds.yaml:

  release     every check passed
  strip       a high-to-low product carried fields its schema does not allow, which are
              removed, and the stripped product is released
  quarantine  a possible spill (a higher classification marking) or a dirty word, held for
              an ISSO's review, and for a spill the IRP's spillage response
  block       anything else that fails: an unknown or mislabeled type, a bad structure, a
              missing marking, a digest mismatch, or an oversized file

Its output is the transfer log record the gateway writes, sourcetype kestrel:cds:transfer.

Run: python infra/transfer/gateway_inspect.py <low-to-high|high-to-low> FILE [declared-type]
"""
import hashlib, io, json, os, re, sys, tarfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CDS = yaml.safe_load(open(os.path.join(HERE, 'cds.yaml'), encoding='utf-8'))
WORDS = yaml.safe_load(open(os.path.join(HERE, 'dirty-words.yaml'), encoding='utf-8'))['words']
SPILL = CDS['filters']['gateway']['spillage_markings']
# The fields a high-to-low product may carry. Anything else is stripped before delivery.
PRODUCT_FIELDS = {'product_id', 'marking', 'team', 'kind', 'title', 'body', 'released_by', 'released_at'}
PRODUCT_REQUIRED = {'product_id', 'marking', 'team', 'kind', 'body', 'released_by'}
PRODUCT_KINDS = {'analyst-report', 'model-correction'}
DOWN_MARKINGS = {'CUI', 'UNCLASSIFIED'}
TEAMS = {'mt1', 'mt2'}


def sniff(data):
    """The type a file's own bytes declare, never its name."""
    if len(data) > 262 and data[257:262] == b'ustar':
        return 'POSIX tar archive'
    if data.lstrip()[:1] == b'{':
        return 'JSON document'
    return 'unknown'


def spill_or_dirty(text):
    """A possible spill outranks a dirty word, since it starts the spillage response."""
    for m in SPILL:
        if re.search(r'(?<![A-Za-z])' + re.escape(m) + r'(?![A-Za-z])', text):
            return 'spill', m
    for w in WORDS:
        if re.search(r'(?<![\w-])' + re.escape(w) + r'(?![\w-])', text, re.I):
            return 'dirty', w
    return None, None


def check_up(data, declared):
    """A file going low to high must match a release rule's type, size, structure, and marking."""
    kind = sniff(data)
    rules = [r for r in CDS['release_rules'] if any(t['name'] == kind for t in r['types'])]
    if not rules:
        return 'block', [f'type {kind} matches no release rule']
    rule = rules[0]
    if declared and declared != kind:
        return 'block', [f'declared {declared}, but the file is a {kind}']
    if len(data) > rule['max_size_mb'] * 1024 * 1024:
        return 'block', [f"larger than {rule['id']}'s {rule['max_size_mb']} MB"]
    if kind == 'POSIX tar archive':
        try:
            tar = tarfile.open(fileobj=io.BytesIO(data))
            members = {m.name: m for m in tar.getmembers()}
            manifest = json.load(tar.extractfile(members['manifest.json']))
        except (tarfile.TarError, KeyError, ValueError, TypeError):
            return 'block', ['the archive has no readable manifest.json']
        listed = {e['path']: e['sha256'] for e in manifest.get('members', [])}
        extra = set(members) - set(listed) - {'manifest.json'}
        if extra:
            return 'block', [f'members the manifest does not list: {sorted(extra)}']
        for path, digest in listed.items():
            m = members.get(path)
            if not m or not m.isfile() or hashlib.sha256(tar.extractfile(m).read()).hexdigest() != digest:
                return 'block', [f'{path}: missing or its digest differs from the manifest']
        if not manifest.get('signature_bundle') or manifest['signature_bundle'] not in members:
            return 'block', ["the manifest names no signature bundle inside the archive"]
        marking = manifest.get('marking')
        text = json.dumps(manifest)
    else:
        try:
            doc = json.loads(data)
        except ValueError:
            return 'block', ['not valid JSON']
        records = doc.get('records')
        if not isinstance(records, list) or any(not isinstance(r, dict) or r.get('marking') != rule['marking'] for r in records):
            return 'block', [f"every record must carry the marking {rule['marking']}"]
        marking = doc.get('marking')
        text = data.decode('utf-8', 'replace')
    if marking != rule['marking']:
        return 'block', [f"marked {marking!r}, not {rule['marking']}"]
    found, term = spill_or_dirty(text)
    if found:
        return 'quarantine', [f'{"a higher classification marking" if found == "spill" else "a dirty word"}: {term}']
    return 'release', [f"matches {rule['id']}"]


def check_down(data, declared):
    """A product coming high to low must be a JSON product with an allowed marking and team."""
    kind = sniff(data)
    if kind != 'JSON document' or (declared and declared != kind):
        return 'block', [f'type {kind} is not a JSON product'], None
    if len(data) > 64 * 1024 * 1024:
        return 'block', ['larger than a product may be'], None
    text = data.decode('utf-8', 'replace')
    found, term = spill_or_dirty(text)
    if found:
        return 'quarantine', [f'{"a higher classification marking, a possible spill" if found == "spill" else "a dirty word"}: {term}'], None
    try:
        doc = json.loads(text)
    except ValueError:
        return 'block', ['not valid JSON'], None
    missing = PRODUCT_REQUIRED - set(doc)
    if missing:
        return 'block', [f'missing {sorted(missing)}'], None
    if doc['marking'] not in DOWN_MARKINGS:
        return 'block', [f"marked {doc['marking']!r}, not one KESTREL accepts"], None
    if doc['kind'] not in PRODUCT_KINDS or doc['team'] not in TEAMS:
        return 'block', [f"kind {doc['kind']!r} or team {doc['team']!r} has no feedback endpoint"], None
    extra = set(doc) - PRODUCT_FIELDS
    if extra:
        clean = {k: v for k, v in doc.items() if k in PRODUCT_FIELDS}
        return 'strip', [f'removed {sorted(extra)}'], clean
    return 'release', ['a well-formed product'], doc


def inspect(direction, data, declared=None):
    if direction == 'low-to-high':
        disposition, reasons = check_up(data, declared)
    elif direction == 'high-to-low':
        disposition, reasons, _ = check_down(data, declared)
    else:
        raise ValueError(f'unknown direction {direction}')
    return {'direction': direction, 'flow': 'F12' if direction == 'low-to-high' else 'F13', 'content_type': sniff(data),
            'size': len(data), 'disposition': disposition, 'checks': reasons}


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    record = inspect(sys.argv[1], open(sys.argv[2], 'rb').read(), sys.argv[3] if len(sys.argv) > 3 else None)
    print(json.dumps(record))
    sys.exit(0 if record['disposition'] in ('release', 'strip') else 1)
