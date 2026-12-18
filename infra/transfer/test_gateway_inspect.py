"""Prove the transfer gateway's inspection releases good transfers and stops bad ones.
NE-2.10.4.

Every sample is built here at run time, so no fixture can drift from the rules in
cds.yaml. Each case names the outcome it must get.
Run from the repository root: python infra/transfer/test_gateway_inspect.py
"""
import hashlib, io, json, os, sys, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gateway_inspect import inspect  # noqa: E402


def baseline(manifest_marking='CUI', tamper=False, extra=False, signature=True, note=''):
    files = {'app/image.tar': b'image layers', 'models/detector.onnx': b'model weights', 'baseline.sigstore.json': b'{"bundle": 1}'}
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        def add(name, data):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        members = [{'path': p, 'sha256': hashlib.sha256(d).hexdigest()} for p, d in files.items()]
        manifest = {'marking': manifest_marking, 'members': members, 'note': note}
        if signature:
            manifest['signature_bundle'] = 'baseline.sigstore.json'
        add('manifest.json', json.dumps(manifest).encode())
        for p, d in files.items():
            add(p, b'changed' if tamper and p.startswith('models/') else d)
        if extra:
            add('hidden/payload.bin', b'not in the manifest')
    return buf.getvalue()


def reference(marking='CUI'):
    return json.dumps({'marking': 'CUI', 'records': [{'name': 'Grid 4', 'marking': marking}]}).encode()


def product(**over):
    doc = {'product_id': 'IL6-R-0001', 'marking': 'CUI', 'team': 'mt1', 'kind': 'analyst-report',
           'body': 'Corrected track for collection window 12.', 'released_by': 'enclave release authority'}
    doc.update(over)
    return json.dumps({k: v for k, v in doc.items() if v is not None}).encode()


CASES = [
    ('a signed, approved baseline goes up', 'low-to-high', baseline(), None, 'release'),
    ('reference data goes up', 'low-to-high', reference(), None, 'release'),
    ('a baseline labeled as JSON', 'low-to-high', baseline(), 'JSON document', 'block'),
    ('a file type no rule allows', 'low-to-high', b'%PDF-1.7 a document', None, 'block'),
    ('a baseline whose model changed after signing', 'low-to-high', baseline(tamper=True), None, 'block'),
    ('a baseline hiding an unlisted member', 'low-to-high', baseline(extra=True), None, 'block'),
    ('a baseline with no signature bundle', 'low-to-high', baseline(signature=False), None, 'block'),
    ('a baseline marked other than CUI', 'low-to-high', baseline(manifest_marking='UNMARKED'), None, 'block'),
    ('a reference record without its marking', 'low-to-high', reference(marking=''), None, 'block'),
    ('a baseline carrying a dirty word', 'low-to-high', baseline(note='see example-codeword-alpha'), None, 'quarantine'),
    ('a released report comes down', 'high-to-low', product(), None, 'release'),
    ('a report with fields its schema lacks', 'high-to-low', product(analyst_notes='internal'), None, 'strip'),
    ('a report carrying a SECRET banner', 'high-to-low', product(body='SECRET//NOFORN corrected track'), None, 'quarantine'),
    ('a report naming a dirty word', 'high-to-low', product(body='Source EXAMPLE-SOURCE-NAME reports'), None, 'quarantine'),
    ('a report marked for no KESTREL use', 'high-to-low', product(marking='FOUO'), None, 'block'),
    ('a report for a team with no endpoint', 'high-to-low', product(team='mt9'), None, 'block'),
    ('a report missing who released it', 'high-to-low', product(released_by=None), None, 'block'),
    ('an archive coming down', 'high-to-low', baseline(), None, 'block'),
]
failed = []
for name, direction, data, declared, want in CASES:
    got = inspect(direction, data, declared)
    ok = got['disposition'] == want
    failed += [] if ok else [name]
    print(f"{'ok' if ok else 'WRONG'}: {name} -> {got['disposition']}" + ('' if ok else f" (wanted {want}: {got['checks']})"))
if failed:
    sys.exit(f'{len(failed)} cases got the wrong outcome')
print(f'{len(CASES)} transfers inspected, each with the outcome its rules require')
